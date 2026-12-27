import Foundation

extension TrioAdapt {
    /// TA-22. No command, profile or live observation can enter this interface.
    struct BandStudy: Sendable {
        struct Report: Equatable, Sendable, Codable {
            let forecast: ForecastBands.Audit
            let choices: BandController.Choices
        }

        struct Result: Sendable {
            let samples: [Trial.Sample]
            let report: Report
            #if TRIO_ALGORITHM_PACKAGE
                let proposals: [Int]
            #endif
        }

        private final class Recorder: VirtualController {
            private(set) var controller: BandController

            init(_ method: ForecastBands.Method) {
                controller = BandController(method)
            }

            func decide(_ input: Observation) throws -> BenchDecision {
                if controller.choices.total.isMultiple(of: hour) { try Task.checkCancellation() }
                return try controller.decide(input)
            }
        }

        static func run<P: VirtualPlant>(
            _ world: VirtualWorld<P>, method: ForecastBands.Method, progress: ((Int) -> Void)? = nil
        ) throws -> Result {
            let recorder = Recorder(method)
            let samples = try world.run(recorder, progress: progress)
            try Task.checkCancellation()
            let audit = recorder.controller.audit
            let choices = recorder.controller.choices
            guard samples.count == length, choices.total == length, audit.total == length,
                  audit.valid + audit.rejected + audit.warming == length, choices.noSignal == length - audit.valid,
                  audit.cells.map(\.issued).reduce(0, +) == 2 * audit.valid,
                  audit.cells.allSatisfy({ $0.scored + $0.dropped + $0.pending == $0.issued })
            else {
                throw ForecastBands.Failure.accounting
            }
            let report = Report(forecast: audit, choices: choices)
            #if TRIO_ALGORITHM_PACKAGE
                return Result(samples: samples, report: report, proposals: recorder.controller.proposals)
            #else
                return Result(samples: samples, report: report)
            #endif
        }
    }
}

extension TrioAdapt.Replay {
    var supportsBands: Bool {
        supportsPool || (
            isStress && procedure == .first && !dailyTrio && policy == .fixed &&
                family.subjects.contains(subject) && availableSeeds.contains(seed) && availableScenarios.contains(scenario)
        )
    }

    func banded(
        _ method: TrioAdapt.ForecastBands.Method, progress: ((Int) -> Void)? = nil
    ) throws -> TrioAdapt.BandStudy.Result {
        guard supportsBands else { throw Failure.invalidSample }
        return try TrioAdapt.$replaying.withValue(true) {
            if let transfer {
                return try TrioAdapt.BandStudy.run(transfer.world(), method: method, progress: progress)
            }
            guard family == .primary, let adult = TrioAdapt.VirtualAdult.all.first(where: { $0.number == subject })
            else { throw Failure.invalidSubject }
            let trial = TrioAdapt.Trial(subject: adult, seed: seed, scenario: scenario, policy: policy)
            return try TrioAdapt.BandStudy.run(trial.world, method: method, progress: progress)
        }
    }
}
