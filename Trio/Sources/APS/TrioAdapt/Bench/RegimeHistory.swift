import Foundation

extension TrioAdapt {
    /// An ephemeral explanation of a numerical run. No physical input, stored setting, or device operation.
    struct RegimeHistory: Equatable, Sendable {
        enum Phase: Sendable, Equatable {
            case updated
            case missing
            case restarted
            case edited
            case collecting
        }

        struct Point: Equatable, Sendable {
            let step: Int
            let estimate: RegimePosterior.Estimate
            let observations: Int
            let phase: Phase
            let factor: Double

            /// Convert a mean log ratio to its geometric, relative difference for display.
            /// Both quantities describe the original virtual world, not a change to its controls.
            var startDifference: Double { expm1(estimate.bias) }
            var laterDifference: Double { expm1(estimate.change) }

            var valid: Bool {
                let x = estimate
                let weights = [x.down, x.neutral, x.up, x.brief, x.sustained]
                let tolerance = 1E-10
                return weights.allSatisfy { $0.isFinite && $0 >= 0 && $0 <= 1 + tolerance }
                    && abs(x.down + x.neutral + x.up - 1) < tolerance
                    && abs(x.neutral + x.brief + x.sustained - 1) < tolerance
                    && abs(x.bias) <= 0.18 + tolerance && abs(x.change) <= 0.36 + tolerance
                    && x.spread.isFinite && x.spread >= 0 && x.spread <= 0.54 + tolerance
                    && (0 ... TrioAdapt.hour).contains(observations)
                    && (phase != .updated || observations >= 8)
                    && (0.65 ... 1.45).contains(factor)
            }
        }

        let points: [Point]

        /// Use only a block already closed at this observation. Do not interpolate from the next hour.
        func point(at step: Int) -> Point? {
            guard (0 ..< Readout.count).contains(step), points.indices.contains(step / hour) else { return nil }
            let point = points[step / hour]
            guard point.step == step - step % hour else { return nil }
            return point
        }

        func validate(factors: [Double], edits: [Int]) throws {
            guard points.count == Readout.count / hour, factors.count == Readout.count else {
                throw Replay.Failure.incomplete
            }
            for (index, point) in points.enumerated() {
                guard point.step == index * hour, point.valid, edits.contains(point.step) == (point.phase == .edited),
                      factors[point.step ..< (point.step + hour)].allSatisfy({ $0 == point.factor })
                else { throw Replay.Failure.invalidSample }
            }
        }

        /// One recorder belongs to a single synchronous world. No shared or persistent mutable state.
        private final class Observer: VirtualController {
            private var controller: RegimeController
            private var previous: BenchProfile?
            private var step = 0
            private(set) var closed: [Point] = []

            init(_ controller: RegimeController) {
                self.controller = controller
                closed.reserveCapacity(Readout.count / hour)
            }

            func decide(_ input: Observation) throws -> BenchDecision {
                let result = try controller.decide(input)
                defer {
                    previous = input.profile
                    step += 1
                }
                guard step >= warmup, step.isMultiple(of: hour) else { return result }
                let tracker = controller.tracker
                guard let block = tracker.lastBlock else { throw Replay.Failure.incomplete }
                let phase: Phase
                if previous != input.profile {
                    phase = .edited
                } else if tracker.missing >= 6 {
                    phase = .restarted
                } else if !block.eligible {
                    phase = .missing
                } else if tracker.supported < 3 {
                    phase = .collecting
                } else {
                    phase = .updated
                }
                closed.append(Point(
                    step: step - warmup, estimate: tracker.estimate, observations: block.observations,
                    phase: phase, factor: result.factor
                ))
                return result
            }
        }

        static func simulate<P: VirtualPlant>(
            _ loop: RegimeLoop, world: VirtualWorld<P>, progress: ((Int) -> Void)? = nil
        ) throws -> (samples: [Trial.Sample], history: Self) {
            let observer = try Observer(loop.controller())
            let samples: [Trial.Sample]
            if loop.memory {
                var policy = try MealCoordinator(.memory, forest: MealForest.compiled.get(), index: MealForest.selectedIndex)
                samples = try world.run(observer, meals: &policy, progress: progress)
            } else {
                samples = try world.run(observer, progress: progress)
            }
            return (samples, Self(points: observer.closed))
        }
    }
}
