import Foundation

extension TrioAdapt {
    /// An isolated timing probe in Trio's existing CGM → pump refresh → APS sequence.
    /// This state machine owns only a mathematical endpoint. It never has a driver reference.
    struct BenchLink: Sendable {
        enum Source: Sendable { case simulator, plugin }
        enum Endpoint: Sendable { case simulator, device }
        enum Phase: Sendable { case off, sensor, refresh, awaitingLoop, running, stopped }
        struct Window: Equatable, Sendable {
            enum Stage: Sendable { case firstSensor, nextSensor, queue, reply, aps }
            let stage: Stage
            let remaining: TimeInterval
            let limiting: BenchTiming.Limit?
        }

        /// One clock sample for the state and the remaining time. No sensor value or probe.
        struct Snapshot: Equatable, Sendable {
            let status: Status
            let window: Window?
        }

        enum Confirmation: Sendable {
            case current
            case uncertain
            case missing
            case invalid
            case future
            case repeated
            case cached
            case tooOld
        }

        enum Fault: Error, Sendable {
            case changed
            case clock
            case sensor
            case expired
            case missingPump
            case pump
            case unavailable
            case interrupted
            case model
        }

        /// Deliberately excludes glucose, dosing, model estimates, settings and device IDs.
        struct Status: Equatable, Sendable {
            fileprivate(set) var phase: Phase = .off
            fileprivate(set) var fault: Fault?
            fileprivate(set) var expiredWindow: Window?
            fileprivate(set) var sensor: Source?
            fileprivate(set) var pump: Endpoint?
            fileprivate(set) var ticks = 0
            fileprivate(set) var waiting = 0
            fileprivate(set) var ignored = 0
            fileprivate(set) var confirmation: Confirmation?
            fileprivate(set) var syncOffset: TimeInterval?
            fileprivate(set) var timing = BenchTiming()
            var latency: TimeInterval? { timing.latest?.intervals.elapsed }
            fileprivate(set) var lastTick: Date?

            var active: Bool { phase != .off && phase != .stopped }
        }

        /// Tokens bind asynchronous work to a single, deliberately started session.
        struct Intake: Equatable, Sendable {
            fileprivate let epoch: UUID
            let source: Source
        }

        struct Probe: Equatable, Sendable {
            fileprivate let epoch: UUID
            fileprivate let tick: Int
        }

        private struct Frame: Sendable {
            let time: Date
            let value: Int
            let received: Date
            var claimed: Date?
            var confirmed: Date?
        }

        private static let profile = BenchProfile(VirtualAdult.all[0])
        private static let interval = 300.0
        private static let allowedJitter = 45.0
        private static let maxAge = 120.0
        private static let syncTimeout = 60.0
        private(set) var status = Status()
        private var epoch = UUID()
        private var start: Date?
        private var lastClock: Date?
        private var anchor: Date?
        private var lastSensor: Date?
        private var lastSync: Date?
        private var frame: Frame?
        private var pending: Probe?
        private var shadow = PredictiveController(learning: true)
        private var endpoint = VirtualPump()

        mutating func begin(at now: Date) {
            clear()
            status = Status(phase: .sensor)
            guard now.timeIntervalSince1970.isFinite else { return stop(.clock) }
            start = now
            lastClock = now
        }

        mutating func stop(_ fault: Fault? = nil) {
            guard status.active || fault == nil else { return }
            clear()
            if let fault {
                status.fault = fault
                status.phase = .stopped
            } else {
                status = Status()
            }
        }

        private mutating func clear() {
            epoch = UUID()
            start = nil
            lastClock = nil
            anchor = nil
            lastSensor = nil
            lastSync = nil
            frame = nil
            pending = nil
            shadow = PredictiveController(learning: true)
            endpoint = VirtualPump()
        }

        private func window(at now: Date, start: Date) -> Window {
            if let frame {
                // Both windows remain in force through the APS tick, even after confirmation.
                let balance = BenchTiming.Balance(
                    sensor: Self.maxAge - now.timeIntervalSince(frame.time),
                    callback: Self.syncTimeout - now.timeIntervalSince(frame.received)
                )
                let stage: Window.Stage = frame.confirmed != nil ? .aps : (frame.claimed != nil ? .reply : .queue)
                return Window(stage: stage, remaining: balance.remaining, limiting: balance.limiting)
            }
            // Jitter is relative to the first sample, never the latest one. For example, a
            // sample 45 s early followed by one 45 s late can be 390 s apart on a valid grid.
            let expected = anchor?.addingTimeInterval(Self.interval * Double(status.ticks))
                ?? start.addingTimeInterval(Self.interval)
            return Window(
                stage: anchor == nil ? .firstSensor : .nextSensor,
                remaining: (Self.allowedJitter + Self.maxAge) - now.timeIntervalSince(expected), limiting: nil
            )
        }

        /// The timer can invalidate a pending session even if no more callbacks arrive.
        @discardableResult mutating func expire(at now: Date) -> Window? {
            guard status.active, let start else { return nil }
            guard now.timeIntervalSince1970.isFinite, now >= (lastClock ?? start) else {
                stop(.clock)
                return nil
            }
            lastClock = now
            let current = window(at: now, start: start)
            guard current.remaining >= 0 else {
                status.expiredWindow = current
                stop(.expired)
                return nil
            }
            return current
        }

        mutating func snapshot(at now: Date) -> Snapshot {
            let current = expire(at: now)
            return Snapshot(status: status, window: current)
        }

        func intake(from source: Source) -> Intake? {
            status.active ? Intake(epoch: epoch, source: source) : nil
        }

        /// A 1-minute CGM may send extra samples. Only one sample per logical 5-minute
        /// interval is admitted. Jitter is bounded relative to the first sample, so it cannot drift.
        @discardableResult mutating func receive(
            _ token: Intake, value: Int?, measured: Date, now: Date, readiness: BenchReadiness = .ready
        ) -> Bool {
            guard status.active, token.epoch == epoch else { return false }
            expire(at: now)
            guard status.active, let start else { return false }
            guard readiness == .ready else { return rejectSample(.sensor) }
            guard status.sensor == nil || status.sensor == token.source else { return rejectSample(.changed) }
            guard measured.timeIntervalSince1970.isFinite, measured <= now else { return rejectSample(.clock) }
            if measured < start || measured <= (lastSensor ?? .distantPast) {
                status.ignored += 1
                return false
            }
            guard let value, now.timeIntervalSince(measured) <= Self.maxAge, (39 ... 400).contains(value) else {
                return rejectSample(.sensor)
            }
            if let anchor {
                let elapsed = measured.timeIntervalSince(anchor)
                // A frame occupies its slot from admission, even before the APS callback.
                let expected = Double(status.ticks + (frame == nil ? 0 : 1)) * Self.interval
                if elapsed < expected - Self.allowedJitter {
                    status.ignored += 1
                    return false
                }
                guard elapsed <= expected + Self.allowedJitter else { return rejectSample(.expired) }
            }
            guard frame == nil else { return rejectSample(.interrupted) }
            if anchor == nil { anchor = measured }
            frame = Frame(time: measured, value: value, received: now)
            lastSensor = measured
            status.sensor = token.source
            status.confirmation = nil
            status.syncOffset = nil
            status.phase = .refresh
            return true
        }

        private mutating func rejectSample(_ fault: Fault) -> Bool {
            stop(fault)
            return false
        }

        /// Mint only for the accepted frame. A queued notification cannot claim a later frame.
        var invitation: Probe? {
            guard status.phase == .refresh, frame != nil, pending == nil else { return nil }
            return Probe(epoch: epoch, tick: status.ticks)
        }

        mutating func request(at now: Date) -> Probe? {
            expire(at: now)
            guard let probe = invitation else { return nil }
            pending = probe
            frame?.claimed = now
            return probe
        }

        func awaiting(_ probe: Probe) -> Bool {
            pending == probe && status.phase == .refresh
        }

        /// A successful callback alone does not establish freshness. The driver's sync
        /// time must be new, recent and associated with this reading.
        mutating func confirm(
            _ probe: Probe, endpoint: Endpoint, synchronized: Date?, reliable: Bool, now: Date
        ) {
            guard awaiting(probe) else { return }
            expire(at: now)
            guard status.active, let frame else { return }
            guard status.pump == nil || status.pump == endpoint else { return stop(.changed) }
            if let synchronized, abs(synchronized.timeIntervalSince(frame.time)) <= 3600 {
                status.syncOffset = synchronized.timeIntervalSince(frame.time)
            }
            if !reliable {
                status.confirmation = .uncertain
            } else if let synchronized {
                if !synchronized.timeIntervalSince1970.isFinite {
                    status.confirmation = .invalid
                } else if synchronized > now {
                    status.confirmation = .future
                } else if synchronized <= (lastSync ?? .distantPast) {
                    status.confirmation = .repeated
                } else if now.timeIntervalSince(synchronized) > Self.maxAge {
                    status.confirmation = .tooOld
                } else if synchronized < frame.time {
                    status.confirmation = .cached
                } else {
                    status.confirmation = .current
                }
            } else {
                status.confirmation = .missing
            }
            guard status.confirmation == .current, let synchronized else { return stop(.pump) }
            status.pump = endpoint
            self.frame?.confirmed = now
            lastSync = synchronized
            pending = nil
            status.phase = .awaitingLoop
        }

        /// Called at the APS entry point. Stimulus is exogenous, feedback is virtual.
        /// This path has no return value and cannot export any numerical decision.
        mutating func advance(_ probe: Probe, at now: Date) {
            guard probe.epoch == epoch, probe.tick == status.ticks, status.phase == .awaitingLoop else { return }
            expire(at: now)
            guard status.phase == .awaitingLoop, let frame, let anchor else { return }
            guard now.timeIntervalSince(frame.time) <= Self.maxAge else { return stop(.expired) }
            guard let claimed = frame.claimed, let confirmed = frame.confirmed,
                  let timing = BenchTiming.Intervals(
                      measured: frame.time, admitted: frame.received, claimed: claimed, confirmed: confirmed, advanced: now,
                      maximumAge: Self.maxAge, responseTimeout: Self.syncTimeout
                  ) else { return stop(.clock) }
            let logicalTime = anchor.addingTimeInterval(Self.interval * Double(status.ticks))
            let input = Observation(
                time: logicalTime, sensor: frame.value, announcedGrams: 0, rescueGrams: 0,
                mealUnits: 0, profile: Self.profile, active: endpoint.active, previous: endpoint.receipt
            )
            do {
                let result = try shadow.decide(input)
                _ = try endpoint.accept(result, profile: Self.profile, meal: 0)
                status.ticks += 1
                if result.state == .waiting { status.waiting += 1 }
                status.timing.record(timing)
                status.lastTick = now
                status.phase = .running
                self.frame = nil
            } catch {
                stop(.model)
            }
        }
    }
}
