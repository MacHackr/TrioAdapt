#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    extension TrioAdapt {
        /// Closed, nominal TA-12 jobs. There is deliberately no command to rank or apply these on a phone.
        struct ScheduleStudy {
            enum Mode: String {
                case direct
                case classes
            }

            struct Manifest: Encodable {
                let subject: Int
                let seed: UInt64
                let scenario: String
                let arm: String
                let direct: Bool
                let response: Int
                let filter: Int
                let meal: Int
                let profiles: [RegimeFeedback.Profile]
                let paths: [ScheduleSearch.Path]
            }

            struct Result {
                let evidence: Manifest
                let traces: [[Trial.Sample]]
            }

            let subject: Int
            let seed: UInt64
            let scenario: Scenario
            let arm: ScheduleSearch.Arm
            let mode: Mode

            func run(response: RegimeResponse, offset: OffsetTrial? = nil) throws -> Result {
                guard TransferTrial.scenarios.contains(scenario) else { throw Metabolism.Failure.invalidInput }
                if let offset {
                    guard (401 ... 404).contains(subject), subject == offset.subject.number,
                          seed == offset.condition.rawValue, offset.condition != .neutral,
                          offset.scenario == scenario, offset.policy == .standard else { throw Metabolism.Failure.invalidInput }
                    return try simulate(offset.world(), response)
                }
                let task = try RegimeEvaluation(
                    subject: subject, seed: seed, scenario: scenario, policy: .standard, option: "nominal"
                )
                switch task.plan {
                case .transfer:
                    guard let model = Hovorka.Parameters.all.first(where: { $0.number == subject })
                    else { throw Metabolism.Failure.invalidInput }
                    let trial = TransferTrial(subject: model, seed: seed, scenario: scenario, policy: .standard)
                    return try simulate(trial.world(), response)
                case .validation:
                    let trial = try ForecastTrial(number: subject, seed: seed, scenario: scenario, policy: .standard)
                    return try simulate(trial.world(), response)
                case .coordination:
                    guard arm != .adapt, arm != .ablation else { throw Metabolism.Failure.invalidInput }
                    let trial = try MealTrial(number: subject, seed: seed, scenario: scenario, policy: .standard)
                    return try simulate(trial.world(), response)
                case .primary:
                    let trial = Trial(subject: VirtualAdult.all[subject - 1], seed: seed, scenario: scenario, policy: .standard)
                    return try simulate(trial.world, response)
                case .model,
                     .settings,
                     .stress:
                    throw Metabolism.Failure.invalidInput
                }
            }

            private func simulate<P: VirtualPlant>(_ world: VirtualWorld<P>, _ response: RegimeResponse) throws -> Result {
                let records = try ScheduleSearch.evaluate(world, arm, response: response, exhaustive: mode == .direct)
                let levels = (7 ... 13).map { RegimeFeedback.Profile(world.profileAt(Double($0) / 10), tenths: $0) }
                let evidence = Manifest(
                    subject: subject, seed: seed, scenario: scenario.rawValue, arm: arm.rawValue,
                    direct: mode == .direct, response: response.index, filter: RegimeParameters.selected.index,
                    meal: MealForest.selectedIndex, profiles: levels, paths: records.paths
                )
                return Result(evidence: evidence, traces: records.traces)
            }
        }
    }
#endif
