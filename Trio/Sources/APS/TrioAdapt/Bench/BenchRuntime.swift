import Foundation

extension TrioAdapt {
    /// Synchronous rendezvous between the existing delegates, the APS queue and SwiftUI.
    /// The lock covers state-machine operations only. No driver, user callback or I/O under the lock.
    final class BenchRuntime: @unchecked Sendable {
        static let shared = BenchRuntime()
        private let lock = NSLock()
        private var session = BenchLink()
        private var origin: Timebase?

        /// A forward jump can otherwise resemble normal progress on the 5-minute grid.
        /// Wall time identifies a sample. Continuous time independently checks elapsed time.
        struct Timebase: Sendable {
            let wall: Date
            let steady: ContinuousClock.Instant

            func consistent(wall now: Date, steady tick: ContinuousClock.Instant) -> Bool {
                let elapsed = steady.duration(to: tick).components
                let seconds = Double(elapsed.seconds) + Double(elapsed.attoseconds) / 1E18
                return tick >= steady && now >= wall && abs(now.timeIntervalSince(wall) - seconds) <= 2
            }
        }

        private func update<T>(_ action: (inout BenchLink, Date) -> T) -> T {
            lock.withLock {
                let tick = ContinuousClock.now
                let now = Date()
                if session.status.active, origin?.consistent(wall: now, steady: tick) != true {
                    session.stop(.clock)
                }
                let result = action(&session, now)
                if !session.status.active { origin = nil }
                return result
            }
        }

        var snapshot: BenchLink.Snapshot {
            update { session, now in session.snapshot(at: now) }
        }

        var status: BenchLink.Status { snapshot.status }

        func begin() {
            lock.withLock {
                let tick = ContinuousClock.now
                let now = Date()
                origin = Timebase(wall: now, steady: tick)
                session.begin(at: now)
            }
        }

        func stop(_ reason: BenchLink.Fault? = nil) {
            lock.withLock {
                session.stop(reason)
                origin = nil
            }
        }

        func intake(from source: BenchLink.Source) -> BenchLink.Intake? {
            update { session, now in
                session.expire(at: now)
                return session.intake(from: source)
            }
        }

        /// A queued reading error is evidence about its original session only.
        /// Do not compare and stop in two calls. A restart can race with the queue.
        func rejectReading(_ token: BenchLink.Intake?) {
            guard let token else { return }
            lock.withLock {
                guard session.intake(from: token.source) == token else { return }
                session.stop(.sensor)
                origin = nil
            }
        }

        /// An old storage completion must not start a query or stop a later connection.
        func sample(
            _ token: BenchLink.Intake, value: Int?, measured: Date, readiness: BenchReadiness = .ready
        ) -> BenchLink.Probe? {
            update { session, now in
                guard session.receive(token, value: value, measured: measured, now: now, readiness: readiness) else { return nil }
                return session.invitation
            }
        }

        /// The device queue must claim this exact invitation at most once.
        func request(_ probe: BenchLink.Probe) -> Bool {
            update { session, now in
                guard session.invitation == probe else { return false }
                return session.request(at: now) == probe
            }
        }

        func awaiting(_ probe: BenchLink.Probe) -> Bool {
            update { session, now in
                session.expire(at: now)
                return session.awaiting(probe)
            }
        }

        /// A failed preflight must not terminate a newer session.
        func reject(_ probe: BenchLink.Probe, reason: BenchLink.Fault) {
            update { session, now in
                session.expire(at: now)
                if session.awaiting(probe) { session.stop(reason) }
            }
        }

        /// A single fresh reply can request a loop. A duplicate cannot reissue that request.
        @discardableResult func confirm(
            _ probe: BenchLink.Probe, endpoint: BenchLink.Endpoint, synchronized: Date?, reliable: Bool
        ) -> Bool {
            update { session, now in
                guard session.awaiting(probe) else { return false }
                session.confirm(probe, endpoint: endpoint, synchronized: synchronized, reliable: reliable, now: now)
                return session.status.phase == .awaitingLoop
            }
        }

        func advance(_ probe: BenchLink.Probe) {
            update { $0.advance(probe, at: $1) }
        }
    }
}
