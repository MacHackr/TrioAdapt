#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    extension TrioAdapt {
        /// Full synthetic comparison of the same starting physiology under separately supplied profiles.
        enum OffsetEvaluation {
            enum Arm: String, CaseIterable {
                case adapt
                case ablation
                case combined
                case memory
                case regime
                case regimeMemory
                case regimeZero
                case regimeMemoryZero

                func simulate(_ world: VirtualWorld<Hovorka>, response: RegimeResponse) throws -> [Trial.Sample] {
                    switch self {
                    case .ablation,
                         .adapt:
                        return try world.run(PredictiveController(learning: self == .adapt))
                    case .combined:
                        return try Coordination.combined.simulate(world)
                    case .memory:
                        return try Coordination.memory.simulate(world)
                    case .regime,
                         .regimeMemory,
                         .regimeMemoryZero,
                         .regimeZero:
                        let zero = self == .regimeZero || self == .regimeMemoryZero
                        return try RegimeLoop(
                            parameters: .selected, method: zero ? .zero : .joint, response: response,
                            memory: self == .regimeMemory || self == .regimeMemoryZero
                        ).simulate(world)
                    }
                }
            }

            struct Manifest: Encodable {
                let subject: Int
                let condition: UInt64
                let tape: UInt64
                let minutes: Int
                let scenario: String
                let policy: String
                let arms: [String]
                let steady: Double
                let multiplier: Double
                let response, filter, meal: Int
                let profiles: [RegimeFeedback.Profile]
            }

            struct Result {
                let evidence: Manifest
                let traces: [[Trial.Sample]]
            }

            static func evaluate(_ trial: OffsetTrial, response: RegimeResponse) throws -> Result {
                let world = trial.world()
                let traces = try Arm.allCases.map { try $0.simulate(world, response: response) }
                let levels = (7 ... 13).map { RegimeFeedback.Profile(world.profileAt(Double($0) / 10), tenths: $0) }
                let metadata = Manifest(
                    subject: trial.subject.number, condition: trial.condition.rawValue,
                    tape: OffsetTrial.Condition.neutral.rawValue, minutes: trial.startMinute,
                    scenario: trial.scenario.rawValue, policy: trial.policy.rawValue, arms: Arm.allCases.map(\.rawValue),
                    steady: world.initialPlant.stationaryHourlyInput, multiplier: trial.condition.multiplier,
                    response: response.index, filter: RegimeParameters.selected.index, meal: MealForest.selectedIndex,
                    profiles: levels
                )
                return Result(evidence: metadata, traces: traces)
            }
        }
    }
#endif
