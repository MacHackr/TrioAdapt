#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    extension TrioAdapt {
        /// TA-06a. A constructive observability check confined to sealed, synthetic study cases.
        /// No hidden-state input or augmented measurement is available in the phone target.
        enum AmbiguityTrial {
            enum Failure: Error { case input, unequalObservations, inconsistentState, unequalActions }

            struct Point: Codable {
                let step: Int
                let firstPlasma, secondPlasma, firstInterstitial, secondInterstitial: Double
                let noise, difference: Double
                let observed, natural: Int

                func exceeds(_ last: Double) -> Bool {
                    abs(difference) > 30 || abs(difference - last) > 3
                }
            }

            struct Pair: Codable {
                let alternative: String
                let start, evidenceTicks: Int
                let points: [Point]
            }

            struct Run {
                let samples: [Trial.Sample]
                let pairs: [Pair]
            }

            static let window = 72 * hour

            static func alternatives(_ first: Scenario) throws -> [(Scenario, Int)] {
                switch first {
                case .stable: return [.up, .down, .rampUp, .rampDown, .briefUp, .briefDown].map { ($0, 0) }
                case .up: return [(.down, 0), (.pulseUp, day)]
                case .down: return [(.pulseDown, day)]
                default: throw Failure.input
                }
            }

            private final class History {
                var observations: [Observation] = []
            }

            /// Record after the decision. Neither controller has access to the other controller.
            private struct Record: VirtualController {
                var controller: PredictiveController
                let history: History

                mutating func decide(_ input: Observation) throws -> BenchDecision {
                    let result = try controller.decide(input)
                    history.observations.append(input)
                    return result
                }
            }

            static func same(_ a: Observation, _ b: Observation) -> Bool {
                a.time == b.time && a.sensor == b.sensor && a.announcedGrams == b.announcedGrams &&
                    a.rescueGrams == b.rescueGrams && a.mealUnits == b.mealUnits && a.profile == b.profile &&
                    a.active == b.active && a.previous == b.previous
            }

            static func run(arm: String, subject: Int, seed: UInt64, source: Scenario) throws -> Run {
                let controller: PredictiveController
                switch arm {
                case "adapt": controller = PredictiveController(learning: true)
                case "combined": controller = PredictiveController(experiment: .combined, options: .selected)
                default: throw Failure.input
                }
                let targets = try alternatives(source)
                if (3 ... 10).contains(subject), (4101 ... 4104).contains(seed),
                   let adult = VirtualAdult.all.first(where: { $0.number == subject })
                {
                    let trial = Trial(subject: adult, seed: seed, scenario: source, policy: .fixed)
                    return try construct(trial.world, controller, targets)
                }
                if let profile = Hovorka.Parameters.all.first(where: { $0.number == subject }) {
                    let trial = TransferTrial(subject: profile, seed: seed, scenario: source, policy: .fixed)
                    return try construct(trial.world(), controller, targets)
                }
                let trial = try ForecastTrial(number: subject, seed: seed, scenario: source, policy: .fixed)
                return try construct(trial.world(), controller, targets)
            }

            static func construct<P: VirtualPlant>(
                _ world: VirtualWorld<P>, _ controller: PredictiveController, _ targets: [(Scenario, Int)]
            ) throws -> Run {
                guard world.policy == .fixed, !targets.isEmpty else { throw Failure.input }
                let first = History()
                let samples = try world.run(Record(controller: controller, history: first))
                let pairs = try targets.map { second, onset in
                    let start = warmup + onset
                    guard (warmup ... length - window).contains(start) else { throw Failure.input }
                    var injected = world.tape
                    let evidence = try couple(world, samples, second, start, &injected)
                    let end = start + evidence.evidenceTicks
                    // Crucially, a second closed-loop run receives no replayed decisions or receipts.
                    let other = VirtualWorld(
                        initialPlant: world.initialPlant, tape: injected, startTime: world.startTime,
                        policy: world.policy, allowRescue: world.allowRescue, profileAt: world.profileAt,
                        perturbationAt: { second.change(at: $0) }
                    )
                    let check = History()
                    let replay = try other.run(Record(controller: controller, history: check), steps: end)
                    guard check.observations.count == end, first.observations.count == length else {
                        throw Failure.unequalObservations
                    }
                    for step in 0 ..< end {
                        guard same(first.observations[step], check.observations[step]) else {
                            throw Failure.unequalObservations
                        }
                        let a = samples[step], b = replay[step]
                        guard a.decision == b.decision, a.receipt == b.receipt, a.review == b.review, a.rescue == b.rescue
                        else { throw Failure.unequalActions }
                        let expected = step < start ? a.plasma : evidence.points[step - start].secondPlasma
                        guard b.plasma == expected else { throw Failure.inconsistentState }
                    }
                    return evidence
                }
                return Run(samples: samples, pairs: pairs)
            }

            /// Reconstruct the extra measurement error using only the two current states.
            /// Include the first excluded point so an independent reader can check the stop.
            private static func couple<P: VirtualPlant>(
                _ world: VirtualWorld<P>, _ samples: [Trial.Sample], _ second: Scenario,
                _ start: Int, _ tape: inout [Stimulus]
            ) throws -> Pair {
                var a = world.initialPlant, b = a
                var last = 0.0
                var points: [Point] = []
                for i in 0 ..< start + window {
                    let row = samples[i]
                    let noise = row.stimulus.noise
                    guard row.step == i, let sensor = row.sensor, a.plasma == row.plasma,
                          sensor == quantize(a.interstitial + noise) else { throw Failure.inconsistentState }
                    if i < start {
                        guard a.interstitial == b.interstitial, a.plasma == b.plasma else { throw Failure.inconsistentState }
                    } else {
                        let shift = a.interstitial - b.interstitial
                        tape[i].noise += shift
                        guard quantize(b.interstitial + tape[i].noise) == sensor else { throw Failure.unequalObservations }
                        let point = Point(
                            step: i - start, firstPlasma: a.plasma, secondPlasma: b.plasma, firstInterstitial: a.interstitial,
                            secondInterstitial: b.interstitial, noise: noise, difference: shift, observed: sensor,
                            natural: quantize(b.interstitial + noise)
                        )
                        points.append(point)
                        if point.exceeds(last) {
                            return Pair(alternative: second.rawValue, start: start, evidenceTicks: i - start, points: points)
                        }
                        last = shift
                    }
                    let action = row.receipt.total / 5
                    for j in 0 ..< 5 {
                        let meal = j == 0 ? row.stimulus.meal + row.rescue : 0
                        try a.advance(unitsPerMinute: action, newMeal: meal, perturbation: row.truth)
                        try b.advance(unitsPerMinute: action, newMeal: meal, perturbation: second.change(at: i - warmup))
                    }
                }
                return Pair(alternative: second.rawValue, start: start, evidenceTicks: window, points: points)
            }

            private static func quantize(_ value: Double) -> Int {
                Int(min(400, max(39, value.rounded())))
            }
        }
    }
#endif
