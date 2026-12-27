import Foundation

extension TrioAdapt {
    /// Five observers, one stream. Keep the two delay lines alive across sensor gaps when
    /// the receipts are still known. No model or probability crosses a learning reset.
    struct PoolObserver: Sendable {
        typealias Pool = ForecastPool
        typealias Ticket = Pool.Ticket

        struct Update: Equatable, Sendable {
            let segment: Int
            let score: Pool.Score
            let next: Ticket
            let signal: RegimeSignal
            let basal, meal, activity, change, sensitivity: Double
        }

        private let method: Pool.Method
        private var pool: Pool
        private var members = fresh()
        private var active: Ticket?
        private var series = BalanceWindow()
        private var filter = SensorTrack()
        private var actual: DelayModel?
        private var nominal: DelayModel?
        private var time: Date?
        private var profile: BenchProfile?
        private var announced = 0.0
        private(set) var segment = 0
        private(set) var signal = RegimeSignal()
        private(set) var last: Update?
        var progress: Int { series.count }

        init(_ method: Pool.Method) {
            self.method = method
            pool = Pool(method)
        }

        private static func fresh() -> [NeedEstimator] {
            [.frozen, .balance, .bayes, .matched, .daily].map {
                NeedEstimator(method: $0, parameters: .selected)
            }
        }

        private mutating func clearLearning() {
            if active != nil {
                segment += 1
                members = Self.fresh()
                pool = Pool(method)
                signal = RegimeSignal()
                active = nil
                series = BalanceWindow()
            }
        }

        private mutating func restart() {
            clearLearning()
            filter = SensorTrack()
            actual = nil
            nominal = nil
            time = nil
            profile = nil
            announced = 0
        }

        private mutating func finish(_ sensitivity: Double, _ ticket: Ticket) throws {
            let block = series
            let label = try Pool.Label(
                basal: block.basal, meal: block.meal, activity: block.insulin,
                change: block.observed, sensitivity: sensitivity
            )
            let result = try pool.record(ticket, against: label)
            for i in members.indices { members[i].update(block, sensitivity: sensitivity) }
            let next = try pool.issue(factors: members.map(\.factor))
            var variance = 0.0
            for i in members.indices {
                let error = members[i].factor - next.factor
                let spread = members[i].uncertainty
                variance += next.weights[i] * (spread * spread + error * error)
            }
            guard variance.isFinite, variance >= 0 else { throw Pool.Failure.invalid }
            let constrained = min(block.lowest < 94 ? 0 : 0.055, max(-0.08, next.factor - signal.factor))
            let factor = min(block.lowest < 78 ? 1 : 1.45, max(0.65, signal.factor + constrained))
            signal = RegimeSignal(factor: factor, uncertainty: min(0.24, max(0.075, sqrt(variance))))
            active = next
            series = BalanceWindow()
            last = Update(
                segment: segment, score: result, next: next, signal: signal,
                basal: block.basal, meal: block.meal, activity: block.insulin, change: block.observed, sensitivity: sensitivity
            )
        }

        mutating func ingest(_ input: Observation) throws {
            last = nil
            let p = input.profile
            guard input.time.timeIntervalSinceReferenceDate.isFinite,
                  [p.hourly, p.sensitivity, p.gramsPerUnit, p.scale].allSatisfy({ $0.isFinite && $0 > 0 }),
                  [input.announcedGrams, input.rescueGrams].allSatisfy({ $0.isFinite && $0 >= 0 }),
                  (input.announcedGrams + input.rescueGrams).isFinite
            else { throw Pool.Failure.invalid }
            if let time, input.time.timeIntervalSince(time) != 300 {
                guard input.time > time else { throw Pool.Failure.invalid }
                restart()
            }
            var impact: DelayModel.Impact?
            if let prior = profile {
                guard let receipt = input.previous, [receipt.hourly, receipt.micro, receipt.meal, receipt.total]
                    .allSatisfy({ $0.isFinite && $0 >= 0 })
                else {
                    restart()
                    return
                }
                impact = actual?.advance(units: receipt.total, grams: announced)
                let expected = prior.hourly / 12 + announced / prior.gramsPerUnit
                impact?.scheduled = nominal?.advance(units: expected, grams: 0).insulin
                if prior != p {
                    clearLearning()
                    filter = SensorTrack()
                }
            } else {
                actual = DelayModel(hourly: p.hourly)
                nominal = actual
            }
            time = input.time
            profile = p
            announced = input.announcedGrams + input.rescueGrams
            let previous = filter.level
            guard filter.update(input.sensor) else {
                clearLearning()
                return
            }
            guard let ticket = active else {
                active = try pool.issue(factors: members.map(\.factor))
                return
            }
            guard let impact, impact.scheduled != nil else { throw Pool.Failure.invalid }
            series.append(from: previous, to: filter.level, impact: impact, profile: p)
            if series.count == hour { try finish(p.sensitivity, ticket) }
        }
    }

    /// The original TA-01 planner receives only a lagged summary. The virtual trial keeps
    /// the audit trail downstream. There is no physical command interface here.
    struct PoolController: VirtualController, Sendable {
        private var observer: PoolObserver
        private var planner = PredictiveController(learning: true)
        var last: PoolObserver.Update? { observer.last }

        init(_ method: ForecastPool.Method) {
            observer = PoolObserver(method)
        }

        mutating func decide(_ input: Observation) throws -> BenchDecision {
            try observer.ingest(input)
            return try planner.decide(input, inferred: observer.signal)
        }
    }
}
