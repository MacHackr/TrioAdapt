#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    extension TrioAdapt {
        /// TA-09 compares five independent review policies in otherwise identical, closed synthetic worlds.
        enum NoticeTrial {
            struct Trace: Encodable {
                let plan: String
                let reviews: [NoticePlan.Evaluation]
            }

            struct Manifest: Encodable {
                let subject: Int
                let seed: UInt64
                let scenario: String
                let controller: String
                let traces: [Trace]
            }

            struct Result {
                let samples: [[Trial.Sample]]
                let evidence: Manifest
            }

            static func evaluate<P: VirtualPlant>(
                _ world: VirtualWorld<P>, controller: Coordination, subject: Int, seed: UInt64, scenario: Scenario
            ) throws -> Result {
                let runs = try NoticePlan.allCases.map { try $0.simulate(world, controller: controller, model: .selected) }
                let traces = zip(NoticePlan.allCases, runs).map { plan, run in
                    Trace(plan: plan.rawValue, reviews: run.reviews)
                }
                let evidence = Manifest(
                    subject: subject, seed: seed, scenario: scenario.rawValue, controller: controller.rawValue, traces: traces
                )
                return Result(samples: runs.map(\.samples), evidence: evidence)
            }

            static func run(controller: Coordination, subject: Int, seed: UInt64, scenario: Scenario) throws -> Result {
                guard controller == .memory || controller == .combined, TransferTrial.scenarios.contains(scenario)
                else { throw Metabolism.Failure.invalidInput }
                if (3 ... 10).contains(subject), (4101 ... 4104).contains(seed) {
                    let trial = Trial(subject: VirtualAdult.all[subject - 1], seed: seed, scenario: scenario, policy: .standard)
                    return try evaluate(trial.world, controller: controller, subject: subject, seed: seed, scenario: scenario)
                }
                let world: VirtualWorld<Hovorka>
                if let profile = Hovorka.Parameters.all.first(where: { $0.number == subject }) {
                    world = try TransferTrial(subject: profile, seed: seed, scenario: scenario, policy: .standard).world()
                } else if (201 ... 208).contains(subject) {
                    world = try ForecastTrial(number: subject, seed: seed, scenario: scenario, policy: .standard).world()
                } else {
                    world = try MealTrial(number: subject, seed: seed, scenario: scenario, policy: .standard).world()
                }
                return try evaluate(world, controller: controller, subject: subject, seed: seed, scenario: scenario)
            }
        }
    }
#endif
