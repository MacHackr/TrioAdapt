#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    extension TrioAdapt {
        enum MealEvaluation {
            struct Trace: Encodable {
                let arm: String
                let events: [[Int]]
            }

            struct Manifest: Encodable {
                let subject: Int
                let seed: UInt64
                let scenario: String
                let policy: String
                let selected: Int
                let traces: [Trace]
            }

            struct Result {
                let samples: [[Trial.Sample]]
                let evidence: Manifest
            }

            static let stress: [Scenario] = [
                .rampUp, .rampDown, .briefUp, .briefDown, .reverse, .gap, .bias, .compression,
                .peripheral, .hepatic, .slowAbsorption, .unannounced, .mildUp, .mildDown, .strongUp, .strongDown
            ]

            static func run(subject: Int, seed: UInt64, scenario: Scenario, policy: ReviewPolicy) throws -> Result {
                guard policy == .fixed || policy == .standard else { throw Metabolism.Failure.invalidInput }
                func evaluate<P: VirtualPlant>(_ world: VirtualWorld<P>) throws -> Result {
                    let samples = try Coordination.allCases.map { try $0.simulate(world) }
                    let data = zip(Coordination.allCases, samples).map { mode, samples in
                        Trace(arm: mode.rawValue, events: MealSearch.evidence(samples))
                    }
                    let evidence = Manifest(
                        subject: subject, seed: seed, scenario: scenario.rawValue, policy: policy.rawValue,
                        selected: MealForest.selectedIndex, traces: data
                    )
                    return Result(samples: samples, evidence: evidence)
                }
                if (3 ... 10).contains(subject) {
                    let primary = TransferTrial.scenarios.contains(scenario) && (4101 ... 4104).contains(seed)
                    let challenge = stress.contains(scenario) && (5101 ... 5102).contains(seed) && policy == .fixed
                    guard primary || challenge else { throw Metabolism.Failure.invalidInput }
                    let trial = Trial(subject: VirtualAdult.all[subject - 1], seed: seed, scenario: scenario, policy: policy)
                    return try evaluate(trial.world)
                }
                if let profile = Hovorka.Parameters.all.first(where: { $0.number == subject }) {
                    let trial = TransferTrial(subject: profile, seed: seed, scenario: scenario, policy: policy)
                    return try evaluate(trial.world())
                }
                if (201 ... 208).contains(subject) {
                    let trial = try ForecastTrial(number: subject, seed: seed, scenario: scenario, policy: policy)
                    return try evaluate(trial.world())
                }
                let trial = try MealTrial(number: subject, seed: seed, scenario: scenario, policy: policy)
                return try evaluate(trial.world())
            }
        }
    }
#endif
