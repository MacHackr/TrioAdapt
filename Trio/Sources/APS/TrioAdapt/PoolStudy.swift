import Foundation

extension TrioAdapt {
    /// A closed virtual experiment. This recorder is synchronous, local to one run and cannot
    /// be shared across tasks or injected back into a predictor.
    struct PoolStudy: Sendable {
        struct Entry: Equatable, Sendable {
            let step: Int
            let update: PoolObserver.Update
        }

        struct Result: Sendable {
            let samples: [Trial.Sample]
            let entries: [Entry]
        }

        private final class Recorder: VirtualController {
            private var controller: PoolController
            private var step = 0
            private(set) var entries: [Entry] = []

            init(_ method: ForecastPool.Method) {
                controller = PoolController(method)
            }

            func decide(_ input: Observation) throws -> BenchDecision {
                if step.isMultiple(of: hour) { try Task.checkCancellation() }
                let decision = try controller.decide(input)
                if let update = controller.last {
                    entries.append(Entry(step: step, update: update))
                }
                step += 1
                return decision
            }
        }

        static func run<P: VirtualPlant>(
            _ world: VirtualWorld<P>, method: ForecastPool.Method, progress: ((Int) -> Void)? = nil
        ) throws -> Result {
            let recorder = Recorder(method)
            let samples = try world.run(recorder, progress: progress)
            try Task.checkCancellation()
            guard samples.count == length, !recorder.entries.isEmpty,
                  recorder.entries.allSatisfy({ entry in
                      let decision = samples[entry.step].decision
                      let applied = entry.update.signal
                      return decision.factor == applied.factor && decision.uncertainty == applied.uncertainty
                  }) else { throw ForecastPool.Failure.invalid }
            return Result(samples: samples, entries: recorder.entries)
        }
    }
}

extension TrioAdapt.Replay {
    var supportsPool: Bool {
        (family == .primary || family == .transfer) && procedure == .first && !dailyTrio &&
            family.subjects.contains(subject) && family.seeds.contains(seed) &&
            TrioAdapt.TransferTrial.scenarios.contains(scenario) && (policy == .fixed || policy == .standard)
    }

    func pooled(
        _ method: TrioAdapt.ForecastPool.Method, progress: ((Int) -> Void)? = nil
    ) throws -> TrioAdapt.PoolStudy.Result {
        guard supportsPool else { throw Failure.invalidSample }
        return try TrioAdapt.$replaying.withValue(true) {
            if let transfer {
                return try TrioAdapt.PoolStudy.run(transfer.world(), method: method, progress: progress)
            }
            guard family == .primary, let adult = TrioAdapt.VirtualAdult.all.first(where: { $0.number == subject })
            else { throw Failure.invalidSubject }
            let trial = TrioAdapt.Trial(subject: adult, seed: seed, scenario: scenario, policy: policy)
            return try TrioAdapt.PoolStudy.run(trial.world, method: method, progress: progress)
        }
    }
}
