#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    extension TrioAdapt {
        /// TA-12. Retrospective scheduling experiment restricted to independently reset virtual worlds.
        /// Offers can only be omitted. The examiner, profile increments, controller and rescue rule stay fixed.
        enum ScheduleSearch {
            enum Arm: String, CaseIterable {
                case adapt
                case ablation
                case combined
                case memory
                case regime
                case regimeMemory

                func trial<P: VirtualPlant>(
                    _ world: VirtualWorld<P>, response: RegimeResponse, mask: Int
                ) throws -> [Trial.Sample] {
                    guard world.policy == .standard, masks.contains(mask) else { throw Metabolism.Failure.invalidInput }
                    switch self {
                    case .ablation,
                         .adapt:
                        return try perform(world, PredictiveController(learning: self == .adapt), mask, false)
                    case .combined,
                         .memory:
                        return try perform(
                            world, PredictiveController(experiment: .combined, options: .selected), mask, self == .memory
                        )
                    case .regime,
                         .regimeMemory:
                        let loop = RegimeLoop(
                            parameters: .selected, method: .joint, response: response, memory: self == .regimeMemory
                        )
                        return try perform(world, loop.controller(), mask, loop.memory)
                    }
                }
            }

            static let masks = 0 ..< 32

            /// Only a possible change can split the trajectory. The hypothetical reviewer is a separate value.
            struct Path: Encodable, Equatable {
                let offered: Int
                let possible: Int
                let executed: Int

                var members: [Int] {
                    masks.filter { $0 & possible == executed }
                }

                init(offered: Int, possible: Int, executed: Int) throws {
                    guard masks.contains(offered), masks.contains(possible), executed == (offered & possible),
                          (executed << 1) & possible == 0
                    else { throw Metabolism.Failure.invalidInput }
                    self.offered = offered
                    self.possible = possible
                    self.executed = executed
                }

                init(_ mask: Int, _ samples: [Trial.Sample]) throws {
                    guard samples.count == length else { throw Metabolism.Failure.invalidInput }
                    var examiner = Reviewer()
                    var potential = 0
                    var actual = 0
                    for slot in 0 ..< 5 {
                        let time = warmup + day * (slot + 1)
                        let prior = samples[(time - day) ..< time].compactMap(\.sensor)
                        guard prior.count == day else { throw Metabolism.Failure.invalidInput }
                        var proposed = examiner
                        let event = proposed.review(.standard, at: time, readings: prior)
                        let bit = 1 << slot
                        if event == .up || event == .down { potential |= bit }
                        let due = mask & bit != 0
                        if due {
                            examiner = proposed
                            if event == .up || event == .down { actual |= bit }
                        }
                        guard samples[time].review == (due ? event : .none), samples[time].scale == examiner.scale else {
                            throw Metabolism.Failure.invalidInput
                        }
                    }
                    try self.init(offered: mask, possible: potential, executed: actual)
                }
            }

            struct Result {
                let paths: [Path]
                let traces: [[Trial.Sample]]
            }

            static func evaluate<P: VirtualPlant>(
                _ world: VirtualWorld<P>, _ arm: Arm, response: RegimeResponse, exhaustive: Bool
            ) throws -> Result {
                var visited = Set<Int>()
                var paths: [Path] = []
                var traces: [[Trial.Sample]] = []
                for mask in masks where exhaustive || !visited.contains(mask) {
                    let samples = try arm.trial(world, response: response, mask: mask)
                    let path = try Path(mask, samples)
                    if !exhaustive, !visited.isDisjoint(with: path.members) { throw Metabolism.Failure.invalidInput }
                    visited.formUnion(path.members)
                    paths.append(path)
                    traces.append(samples)
                }
                guard visited == Set(masks), exhaustive ? paths.count == 32 : paths.count <= 13 else {
                    throw Metabolism.Failure.invalidInput
                }
                return Result(paths: paths, traces: traces)
            }

            private static func perform<P: VirtualPlant, C: VirtualController>(
                _ world: VirtualWorld<P>, _ controller: C, _ mask: Int, _ memory: Bool
            ) throws -> [Trial.Sample] {
                if memory {
                    let meals = try MealCoordinator(.memory, forest: MealForest.compiled.get(), index: MealForest.selectedIndex)
                    return try run(world, controller, mask, meals)
                }
                return try run(world, controller, mask, ProfileMeals())
            }

            private static func run<P: VirtualPlant, C: VirtualController, M: MealPolicy>(
                _ world: VirtualWorld<P>, _ controller: C, _ mask: Int, _ policy: M
            ) throws -> [Trial.Sample] {
                var simulation = try VirtualWorld<P>.Evolution(world, initial: controller)
                var meals = policy
                var samples: [Trial.Sample] = []
                samples.reserveCapacity(length)
                while simulation.step < length {
                    let t = simulation.step
                    let allowed = world.policy.available(at: t) && (mask & (1 << ((t - warmup) / day - 1))) != 0
                    samples.append(try simulation.next(meals: &meals, allowReview: allowed))
                }
                return samples
            }
        }
    }
#endif
