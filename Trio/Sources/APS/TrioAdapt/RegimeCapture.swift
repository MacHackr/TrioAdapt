#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    extension TrioAdapt {
        /// The passive recorder is created once per run. It cannot change the controller's inputs,
        /// inspect the virtual plant, or select a future meal.
        enum RegimeCapture {
            struct Record: Codable, Equatable {
                let step, count, minimum: Int
                let features: [Int]
            }

            struct Evidence: Codable, Equatable {
                let design: RegimeDevelopment.Design
                let hourly, gramsPerUnit, sensitivity: Double
                let blocks: [Record]
            }

            final class Observer<C: VirtualController>: VirtualController {
                private var state: C
                private var window = RegimeWindow()
                private var step = 0
                private(set) var rows: [Record] = []

                init(_ initial: C) {
                    state = initial
                }

                func decide(_ input: Observation) throws -> BenchDecision {
                    switch window.ingest(input) {
                    case .open:
                        guard step == 0 || !step.isMultiple(of: hour) else { throw Metabolism.Failure.invalidState }
                    case let .closed(block):
                        guard step > 0, step.isMultiple(of: hour) else { throw Metabolism.Failure.invalidState }
                        rows.append(Record(
                            step: step, count: block.observations,
                            minimum: block.minimum ?? -1, features: block.features
                        ))
                    case .interrupted: throw Metabolism.Failure.invalidInput
                    }
                    step += 1
                    return try state.decide(input)
                }
            }

            static func run(subject: Int, seed: UInt64) throws -> (Evidence, [Trial.Sample]) {
                let trial = try RegimeDevelopment(subject: subject, seed: seed)
                switch trial.world() {
                case let .original(world): return try capture(trial, world)
                case let .additional(world): return try capture(trial, world)
                }
            }

            private static func capture<P: VirtualPlant>(
                _ trial: RegimeDevelopment, _ world: VirtualWorld<P>
            ) throws -> (Evidence, [Trial.Sample]) {
                let prior: PredictiveController
                switch trial.history {
                case .ablation: prior = PredictiveController(learning: false)
                case .adapt: prior = PredictiveController(learning: true)
                case .combined,
                     .memory: prior = PredictiveController(experiment: .combined, options: .selected)
                }
                let observer = Observer(prior)
                let output: [Trial.Sample]
                if trial.history == .memory {
                    var policy = try MealCoordinator(
                        .memory, forest: MealForest.compiled.get(), index: MealForest.selectedIndex
                    )
                    output = try world.run(observer, meals: &policy)
                } else {
                    output = try world.run(observer)
                }
                let p = world.profileAt(1)
                guard observer.rows.count == (length - 1) / hour, output.count == length,
                      output.allSatisfy({ $0.scale == p.scale && $0.review == .none })
                else { throw Metabolism.Failure.invalidState }
                let document = Evidence(
                    design: trial.design, hourly: p.hourly, gramsPerUnit: p.gramsPerUnit,
                    sensitivity: p.sensitivity, blocks: observer.rows
                )
                return (document, output)
            }
        }
    }
#endif
