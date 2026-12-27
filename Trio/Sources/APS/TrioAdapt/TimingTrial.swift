#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    extension TrioAdapt {
        enum TimingTrial {
            struct Trace: Encodable {
                let plan: String
                let reviews: [ReviewTiming.Evaluation]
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

            static func run(controller: Coordination, subject: Int, seed: UInt64, scenario: Scenario) throws -> Result {
                guard controller == .memory || controller == .combined, TransferTrial.scenarios.contains(scenario)
                else { throw Metabolism.Failure.invalidInput }

                func evaluate<P: VirtualPlant>(_ world: VirtualWorld<P>) throws -> Result {
                    let runs = try ReviewTiming.allCases.map { try $0.simulate(world, controller: controller) }
                    let data = zip(ReviewTiming.allCases, runs).map { mode, outcome in
                        Trace(plan: mode.rawValue, reviews: outcome.reviews)
                    }
                    let evidence = Manifest(
                        subject: subject, seed: seed, scenario: scenario.rawValue, controller: controller.rawValue, traces: data
                    )
                    return Result(samples: runs.map(\.samples), evidence: evidence)
                }

                if (3 ... 10).contains(subject), (4101 ... 4104).contains(seed) {
                    let trial = Trial(subject: VirtualAdult.all[subject - 1], seed: seed, scenario: scenario, policy: .standard)
                    return try evaluate(trial.world)
                }
                if let profile = Hovorka.Parameters.all.first(where: { $0.number == subject }) {
                    let trial = TransferTrial(subject: profile, seed: seed, scenario: scenario, policy: .standard)
                    return try evaluate(trial.world())
                }
                if (201 ... 208).contains(subject) {
                    let trial = try ForecastTrial(number: subject, seed: seed, scenario: scenario, policy: .standard)
                    return try evaluate(trial.world())
                }
                let trial = try MealTrial(number: subject, seed: seed, scenario: scenario, policy: .standard)
                return try evaluate(trial.world())
            }
        }
    }
#endif
