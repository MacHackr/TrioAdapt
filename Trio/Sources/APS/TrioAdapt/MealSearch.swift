#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    extension TrioAdapt {
        /// Closed development set. Each candidate gets a fresh aggregate state for every world.
        enum MealSearch {
            static let seeds: ClosedRange<UInt64> = 9061 ... 9066

            struct Candidate {
                let name: String
                let index: Int
                let method: MealCoordinator.Method?

                init(_ name: String, index: Int) throws {
                    switch (name, index) {
                    case ("combined", -1):
                        method = nil
                    case ("constant", -2):
                        method = .constant
                    case ("current", MealForest.indices):
                        method = .current
                    case ("memory", MealForest.indices):
                        method = .memory
                    default:
                        throw Metabolism.Failure.invalidInput
                    }
                    self.name = name
                    self.index = index
                }

                func perform(_ trial: ForecastTraining, forest: MealForest) throws -> [Trial.Sample] {
                    guard seeds.contains(trial.seed) else { throw Metabolism.Failure.invalidInput }
                    let controller = PredictiveController(experiment: .combined, options: .selected)
                    guard let method else { return try trial.run(controller) }
                    var policy = try MealCoordinator(method, forest: forest, index: max(0, index))
                    switch trial.world() {
                    case let .original(world): return try world.run(controller, meals: &policy)
                    case let .additional(world): return try world.run(controller, meals: &policy)
                    }
                }
            }

            struct Record: Encodable {
                let summary: ForecastSearch.Row
                let counts: [Int]
                let assessed: [Int]

                init(_ samples: [Trial.Sample], trial: ForecastTraining) throws {
                    summary = try ForecastSearch.score(samples, trial: trial)
                    var all = [Int](repeating: 0, count: 4)
                    var latter = all
                    for sample in samples where sample.stimulus.reported > 0 {
                        let level = sample.mealLevel.rawValue
                        all[level] += 1
                        if sample.step >= warmup { latter[level] += 1 }
                    }
                    counts = all
                    assessed = latter
                }
            }

            struct Result: Encodable {
                let name: String
                let index: Int
                let rows: [Record]
            }

            static func matrix() throws -> [ForecastTraining] {
                var trials: [ForecastTraining] = []
                for number in ForecastTraining.subjects {
                    for seed in seeds {
                        for scenario in ForecastTraining.scenarios {
                            for policy in [ReviewPolicy.fixed, .standard] {
                                trials.append(try ForecastTraining(
                                    number: number, seed: seed, scenario: scenario, policy: policy
                                ))
                            }
                        }
                    }
                }
                return trials
            }

            static func run(_ choice: Candidate) throws -> Result {
                let forest = try MealForest(MealForest.archive)
                let rows = try matrix().map { trial in
                    let samples = try choice.perform(trial, forest: forest)
                    return try Record(samples, trial: trial)
                }
                return Result(name: choice.name, index: choice.index, rows: rows)
            }

            /// Optional channels are separated from the original CSV schema so archived runs remain comparable.
            static func evidence(_ samples: [Trial.Sample]) -> [[Int]] {
                samples.filter { $0.stimulus.reported > 0 }.map { sample in
                    let ticks = Int((sample.profileMeal * VirtualPump.increments).rounded())
                    return [sample.step, ticks, sample.mealLevel.rawValue]
                }
            }
        }
    }
#endif
