#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    extension TrioAdapt {
        /// TA-07 intervention data, restricted to the six development plants and reserved training seeds.
        /// The simulator can copy a pre-event state. A running controller cannot.
        enum MealForks {
            static let horizon = 5 * hour
            static let seeds: ClosedRange<UInt64> = 9031 ... 9054

            enum Failure: Error {
                case unknownCase
                case invalidAction
                case mismatch
                case inconsistentTime
                case incomplete
            }

            struct Outcome: Encodable {
                let level: Int
                let mealTicks: Int
                var cgm: [Int?] = []
                var plasma: [Double] = []
                var rescue: [Int] = []

                mutating func record(_ sample: Trial.Sample) {
                    cgm.append(sample.sensor)
                    plasma.append(sample.plasma)
                    rescue.append(Int(sample.rescue))
                }
            }

            struct Event: Encodable {
                let step: Int
                let chosen: Int
                let nominalTicks: Int
                let features: [Int]
                let outcomes: [Outcome]
            }

            struct Evidence: Encodable {
                let subject: Int
                let seed: UInt64
                let scenario: String
                let events: [Event]
            }

            struct Result {
                let evidence: Evidence
                let samples: [Trial.Sample]
            }

            /// Scheduling is a separate draw keyed by (subject, seed, tick), independent of the
            /// measured state and of the hidden perturbation. An unannounced meal consumes its slot.
            static func schedule(subject: Int, seed: UInt64) throws -> [MealLevel] {
                guard seeds.contains(seed), ForecastTraining.subjects.contains(subject) else { throw Failure.unknownCase }
                let group = (seed - seeds.lowerBound) % 4
                if group == 0 { return Array(repeating: .nominal, count: length) }
                if group == 1 { return Array(repeating: .first, count: length) }
                let choices: [MealLevel] = group == 2 ? [.nominal, .first, .second, .third] :
                    [.nominal, .nominal, .nominal, .first, .second, .third]
                let key = seed ^ (UInt64(subject) &* 0xD1B5_4A32_D192_ED03)
                return (0 ..< length).map { tick in
                    var word = (key ^ 0xA076_1D64_78BD_642F) &+ (UInt64(tick + 1) &* 0x9E37_79B9_7F4A_7C15)
                    word = (word ^ (word >> 30)) &* 0xBF58_476D_1CE4_E5B9
                    word = (word ^ (word >> 27)) &* 0x94D0_49BB_1331_11EB
                    return choices[Int((word ^ (word >> 31)) % UInt64(choices.count))]
                }
            }

            private struct Route: MealPolicy {
                let levels: [MealLevel]
                var position = 0
                var intervention: MealLevel?
                var memory = MealMemory()
                var features: [Int]?
                var nominalTicks = 0

                mutating func select(_ request: Observation, after previous: BenchDecision?) throws -> MealLevel {
                    guard levels.indices.contains(position) else { throw Failure.inconsistentTime }
                    let action = intervention ?? levels[position]
                    intervention = nil
                    position += 1
                    nominalTicks = Int((request.mealUnits * VirtualPump.increments).rounded())
                    var observed: [Int]?
                    let result = try memory.advance(request, after: previous) { vector in
                        observed = vector
                        return action
                    }
                    features = observed
                    return result
                }
            }

            static func run(subject: Int, seed: UInt64, scenario: Scenario) throws -> Result {
                let levels = try schedule(subject: subject, seed: seed)
                let design = try ForecastTraining(number: subject, seed: seed, scenario: scenario, policy: .fixed)
                switch design.world() {
                case let .original(world): return try measure(world, design: design, levels: levels)
                case let .additional(world): return try measure(world, design: design, levels: levels)
                }
            }

            private static func measure<P>(
                _ world: VirtualWorld<P>, design: ForecastTraining, levels: [MealLevel]
            ) throws -> Result {
                var history = try VirtualWorld<P>.Evolution(
                    world, initial: PredictiveController(experiment: .combined, options: .selected)
                )
                var route = Route(levels: levels)
                var events: [Event] = []
                var samples: [Trial.Sample] = []
                var expected: [Int: Trial.Sample] = [:]
                samples.reserveCapacity(length)
                for t in 0 ..< length {
                    guard t == route.position, t == history.step else { throw Failure.inconsistentTime }
                    if world.tape[t].reported > 0 {
                        let event = try fork(history, route: route, expectations: &expected)
                        events.append(event)
                    }
                    let actual = try history.next(meals: &route)
                    guard (world.tape[t].reported > 0) == (route.features != nil) else { throw Failure.mismatch }
                    if let predicted = expected.removeValue(forKey: t), predicted != actual { throw Failure.mismatch }
                    if let vector = route.features {
                        guard events.last?.features == vector else { throw Failure.mismatch }
                    }
                    samples.append(actual)
                }
                guard expected.isEmpty, !events.isEmpty, samples.count == length else { throw Failure.incomplete }
                return Result(
                    evidence: Evidence(
                        subject: design.number,
                        seed: design.seed,
                        scenario: design.scenario.rawValue,
                        events: events
                    ),
                    samples: samples
                )
            }

            /// Recompute all four continuations through t+60. For overlapping windows the same
            /// scheduled continuation must agree even when independently reached from two prefixes.
            private static func fork<P>(
                _ source: VirtualWorld<P>.Evolution<PredictiveController>, route: Route,
                expectations: inout [Int: Trial.Sample]
            ) throws -> Event {
                let t = source.step
                let actual = route.levels[t]
                let complete = t + horizon < length
                var outcomes: [Outcome] = []
                var initial: Trial.Sample?
                var vector: [Int]?
                var nominal: Int?
                for level in complete ? MealLevel.allCases : [actual] {
                    var history = source
                    var policy = route
                    policy.intervention = level
                    let first = try history.next(meals: &policy)
                    guard let observed = policy.features, observed.count == MealMemory.count,
                          first.step == t, policy.nominalTicks > 0 else { throw Failure.invalidAction }
                    if let initial {
                        guard observed == vector, policy.nominalTicks == nominal, initial.plasma == first.plasma,
                              initial.tissue == first.tissue, initial.sensor == first.sensor,
                              initial.stimulus == first.stimulus, initial.rescue == first.rescue,
                              initial.truth == first.truth, initial.scale == first.scale
                        else { throw Failure.mismatch }
                    } else {
                        initial = first
                        vector = observed
                        nominal = policy.nominalTicks
                    }
                    if level == actual { try expect(first, in: &expectations) }
                    guard complete else { break }
                    let grid = Int((first.receipt.meal * VirtualPump.increments).rounded())
                    guard grid == (policy.nominalTicks * (8 - level.rawValue) + 4) / 8 else {
                        throw Failure.invalidAction
                    }
                    var result = Outcome(level: level.rawValue, mealTicks: grid)
                    for lag in 1 ... horizon {
                        let next = try history.next(meals: &policy)
                        guard next.step == t + lag else { throw Failure.inconsistentTime }
                        if level == actual { try expect(next, in: &expectations) }
                        result.record(next)
                    }
                    outcomes.append(result)
                }
                guard let vector, let nominal, outcomes.count == (complete ? 4 : 0) else { throw Failure.incomplete }
                return Event(step: t, chosen: actual.rawValue, nominalTicks: nominal, features: vector, outcomes: outcomes)
            }

            private static func expect(_ sample: Trial.Sample, in records: inout [Int: Trial.Sample]) throws {
                if let earlier = records[sample.step], earlier != sample { throw Failure.mismatch }
                records[sample.step] = sample
            }
        }
    }
#endif
