import Foundation

extension TrioAdapt {
    /// TA-22. Local search in a synthetic closed loop only. Neither this rule nor
    /// its forecasts are used by BenchLink or a real sensor or pump adapter.
    struct BandController: VirtualController, Sendable {
        typealias Bands = ForecastBands

        struct Choices: Codable, Equatable, Sendable {
            var noSignal = 0, protected = 0, noProposal = 0, shortHistory = 0, unordered = 0
            var smaller = 0, unchanged = 0, larger = 0
            // Nonexclusive restrictions on increases among eligible searches.
            var low = 0, pending = 0, edges = 0
            var searched: Int { smaller + unchanged + larger }
            var total: Int { noSignal + protected + noProposal + shortHistory + unordered + searched }

            mutating func add(_ result: Outcome) {
                switch result {
                case .noSignal: noSignal += 1
                case .protected: protected += 1
                case .noProposal: noProposal += 1
                case .shortHistory: shortHistory += 1
                case .unordered: unordered += 1
                case let .searched(delta, blocked):
                    if delta < 0 { smaller += 1 }
                    if delta > 0 { larger += 1 }
                    if delta == 0 { unchanged += 1 }
                    if blocked.low { low += 1 }
                    if blocked.pending { pending += 1 }
                    if blocked.edges { edges += 1 }
                }
            }
        }

        struct Limits: Equatable, Sendable {
            let low, pending, edges: Bool
            var any: Bool { low || pending || edges }
        }

        enum Outcome: Equatable, Sendable {
            case noSignal
            case protected
            case noProposal
            case shortHistory
            case unordered
            case searched(Int, Limits)
        }

        struct Result: Equatable, Sendable {
            let decision: BenchDecision
            let outcome: Outcome
        }

        private var controller = PredictiveController(learning: true)
        private var bands: Bands
        private var history: DelayModel?
        private var prior: BenchProfile?
        private var time: Date?
        private var grams = 0.0
        private(set) var choices = Choices()
        #if TRIO_ALGORITHM_PACKAGE
            // Kept only in the study package for a separate, stepwise cross-check.
            private(set) var proposals: [Int] = []
        #endif

        init(_ method: Bands.Method) {
            bands = Bands(method)
        }

        var audit: Bands.Audit { bands.audit }

        mutating func decide(_ input: Observation) throws -> BenchDecision {
            let p = input.profile
            guard input.time.timeIntervalSinceReferenceDate.isFinite,
                  [p.hourly, p.sensitivity, p.gramsPerUnit, p.scale].allSatisfy({ $0.isFinite && $0 > 0 }),
                  [input.announcedGrams, input.rescueGrams, input.mealUnits].allSatisfy({ $0.isFinite && $0 >= 0 }),
                  (input.announcedGrams + input.rescueGrams).isFinite else { throw Bands.Failure.invalid }
            if let time {
                guard input.time.timeIntervalSince(time) == 300, let receipt = input.previous,
                      [receipt.hourly, receipt.micro, receipt.meal, receipt.total].allSatisfy({ $0.isFinite && $0 >= 0 })
                else { throw Bands.Failure.invalid }
                _ = history?.advance(units: receipt.total, grams: grams)
            } else {
                guard input.previous == nil else { throw Bands.Failure.invalid }
                history = DelayModel(hourly: p.hourly)
            }
            guard let history, history.pendingInsulin.isFinite else { throw Bands.Failure.invalid }
            grams = input.announcedGrams + input.rescueGrams
            let observation = try bands.ingest(input.sensor, event: grams > 0, restart: prior != nil && prior != p)
            time = input.time
            prior = p
            let base = try controller.decide(input)
            let pending = history.pendingInsulin + input.mealUnits - (p.hourly / 12 * DelayModel.carry)
            let result = try Self.select(base: base, input: input, forecasts: observation, pending: pending)
            choices.add(result.outcome)
            #if TRIO_ALGORITHM_PACKAGE
                if let action = base.temporary {
                    proposals.append(action.minutes == 0 ? -1 : Int((action.hourly * VirtualPump.increments).rounded()))
                } else {
                    proposals.append(-2)
                }
            #endif
            return result.decision
        }

        /// One extra virtual rate unit over six ticks, with the original planner's reversion.
        static let impulse: (near: Double, far: Double) = {
            var model = DelayModel(hourly: 0)
            let reversion = 1 - exp(-5 / PredictiveParameters.selected.reversionMinutes)
            var effect = 0.0, first = 0.0
            for k in 0 ..< 30 {
                let flux = model.advance(units: k < 6 ? 1.0 / 12 : 0, grams: 0)
                effect = (1 - reversion) * effect + flux.insulin
                if k == 11 { first = effect }
            }
            return (first, effect)
        }()

        static func cost(_ q: Bands.Triplet, _ d: Double) -> Double {
            let low = max(0, 84 - (q.lower - d))
            let high = max(0, q.upper - d - 172)
            let center = q.middle - d - 125
            return 2 * d * d + 3 * low * low + high * high + center * center / 8
        }

        private static func restricted(_ q: Bands.Triplet, _ d: Double) -> Bool {
            q.lower - d < 90 || q.middle - d < 114
        }

        static func select(
            base: BenchDecision, input: Observation, forecasts: Bands.Pair?, pending: Double
        ) throws -> Result {
            guard let q = forecasts, let y = input.sensor else { return Result(decision: base, outcome: .noSignal) }
            guard base.state == .tracking || base.state == .adapting else { return Result(decision: base, outcome: .protected) }
            guard let action = base.temporary, action.minutes == 30, action.hourly > 0, base.micro == 0
            else { return Result(decision: base, outcome: .noProposal) }
            guard q.ready else { return Result(decision: base, outcome: .shortHistory) }
            guard q.ordered else { return Result(decision: base, outcome: .unordered) }
            let p = input.profile
            let tuning = PredictiveParameters.selected
            let effective = 1 + tuning.influence * (base.factor - 1)
            let response = p.sensitivity * tuning.gain / effective
            let scale = VirtualPump.increments
            // The profile is already on the grid, so triple its exact integer index.
            let ceiling = min(3 * p.hourly, VirtualPump.maxRate)
            guard response.isFinite, response > 0, pending.isFinite, ceiling.isFinite, ceiling > 0,
                  action.hourly <= ceiling + 1E-10, VirtualPump.rounded(action.hourly) == action.hourly,
                  VirtualPump.rounded(p.hourly) == p.hourly else { throw Bands.Failure.invalid }
            let last = Int((ceiling * scale).rounded())
            let index = Int((action.hourly * scale).rounded())
            let near = impulse.near * response
            let far = impulse.far * response
            let limits = Limits(
                low: y < 115, pending: pending > 6,
                edges: restricted(q.near, near / scale) || restricted(q.far, far / scale)
            )
            var best = cost(q.near, 0) + cost(q.far, 0)
            var chosen = index
            for i in 0 ... last where i != index {
                if i > index, limits.any { continue }
                let delta = Double(i - index) / scale
                let a = delta * near, b = delta * far
                if abs(a) > 6 || abs(b) > 6 { continue }
                if i > index, restricted(q.near, a) || restricted(q.far, b) { continue }
                let value = cost(q.near, a) + cost(q.far, b)
                if value < best {
                    best = value
                    chosen = i
                }
            }
            guard best.isFinite else { throw Bands.Failure.invalid }
            var decision = base
            if chosen != index {
                decision.temporary = TemporaryRate(hourly: Double(chosen) / scale, minutes: action.minutes)
            }
            return Result(decision: decision, outcome: .searched(chosen - index, limits))
        }
    }
}
