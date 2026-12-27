#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    extension TrioAdapt {
        /// TA-10c. Exact former cases, with independent plant, meal, planner and learner state for every arm.
        struct RegimeEvaluation {
            enum Plan: String {
                case primary
                case transfer
                case validation
                case coordination
                case stress
                case settings
                case model
            }

            struct Manifest: Encodable {
                let plan: String
                let subject: Int
                let seed: UInt64
                let scenario: String
                let policy: String
                let option: String
                let response: Int
                let filter: Int
                let meal: Int
                let arms: [String]
                let profiles: [RegimeFeedback.Profile]
            }

            struct Result {
                let evidence: Manifest
                let traces: [[Trial.Sample]]
            }

            let subject: Int
            let seed: UInt64
            let scenario: Scenario
            let policy: ReviewPolicy
            let option: String
            let plan: Plan

            init(subject: Int, seed: UInt64, scenario: Scenario, policy: ReviewPolicy, option: String) throws {
                let nominal = option == "nominal"
                let standard = nominal && (policy == .fixed || policy == .standard) && TransferTrial.scenarios.contains(scenario)
                if (3 ... 10).contains(subject) {
                    let step = scenario == .up || scenario == .down
                    if standard, (4101 ... 4104).contains(seed) {
                        plan = .primary
                    } else if nominal, policy == .fixed, (5101 ... 5102).contains(seed),
                              MealEvaluation.stress.contains(scenario)
                    {
                        plan = .stress
                    } else if nominal, (6101 ... 6102).contains(seed), step, policy == .strict || policy == .lenient {
                        plan = .settings
                    } else if (7101 ... 7102).contains(seed), step || scenario == .stable, policy == .fixed,
                              option == "quest" || option == "noRescue"
                    {
                        plan = .model
                    } else {
                        throw Metabolism.Failure.invalidInput
                    }
                } else if standard, (101 ... 108).contains(subject), TransferTrial.seeds.contains(seed) {
                    plan = .transfer
                } else if standard, (201 ... 208).contains(subject), seed == ForecastTrial.seed {
                    plan = .validation
                } else if standard, (301 ... 308).contains(subject), seed == MealTrial.seed {
                    plan = .coordination
                } else {
                    throw Metabolism.Failure.invalidInput
                }
                self.subject = subject
                self.seed = seed
                self.scenario = scenario
                self.policy = policy
                self.option = option
            }

            var earlierMemory: Bool { plan != .settings && plan != .model }

            func run(response: RegimeResponse) throws -> Result {
                switch plan {
                case .transfer:
                    guard let profile = Hovorka.Parameters.all.first(where: { $0.number == subject })
                    else { throw Metabolism.Failure.invalidInput }
                    let trial = TransferTrial(subject: profile, seed: seed, scenario: scenario, policy: policy)
                    return try compare(trial.world(), response)
                case .validation:
                    let trial = try ForecastTrial(number: subject, seed: seed, scenario: scenario, policy: policy)
                    return try compare(trial.world(), response)
                case .coordination:
                    let trial = try MealTrial(number: subject, seed: seed, scenario: scenario, policy: policy)
                    return try compare(trial.world(), response)
                case .model,
                     .primary,
                     .settings,
                     .stress:
                    let trial = Trial(
                        subject: VirtualAdult.all[subject - 1], seed: seed, scenario: scenario, policy: policy,
                        useQuestCF: option == "quest", allowRescue: option != "noRescue"
                    )
                    return try compare(trial.world, response)
                }
            }

            private func compare<P: VirtualPlant>(_ world: VirtualWorld<P>, _ response: RegimeResponse) throws -> Result {
                var arms = ["combined"]
                var traces = [try Coordination.combined.simulate(world)]
                if earlierMemory {
                    arms.append("memory")
                    traces.append(try Coordination.memory.simulate(world))
                }
                for memory in [false, true] {
                    let loop = RegimeLoop(parameters: .selected, method: .joint, response: response, memory: memory)
                    arms.append(memory ? "regimeMemory" : "regime")
                    traces.append(try loop.simulate(world))
                }
                let levels = (7 ... 13).map { RegimeFeedback.Profile(world.profileAt(Double($0) / 10), tenths: $0) }
                let proof = Manifest(
                    plan: plan.rawValue, subject: subject, seed: seed, scenario: scenario.rawValue,
                    policy: policy.rawValue, option: option, response: response.index,
                    filter: RegimeParameters.selected.index, meal: MealForest.selectedIndex, arms: arms, profiles: levels
                )
                return Result(evidence: proof, traces: traces)
            }
        }
    }
#endif
