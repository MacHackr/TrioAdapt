import Testing
@testable import Trio

@Suite("TrioAdapt · Delayed forecast display") struct BandComparisonTests {
    typealias TA = TrioAdapt
    typealias Pair = TA.BandComparison

    @Test("Issued triplets are scored only on their own subsequent stream") func replay() throws {
        let trial = TA.Replay(scenario: .pulseDown, policy: .standard)
        var steps: [Int] = []
        let comparison = try Pair(trial) { steps.append($0) }
        #expect(steps == Array(stride(from: TA.hour, through: Pair.work, by: TA.hour)))
        let check = try trial.banded(.onlineBand)
        #expect(comparison.learner == (try TA.Readout(samples: check.samples)))
        #expect(comparison.fixed == (try TA.Readout(samples: trial.banded(.staticBand).samples)))
        #expect(comparison.learnedReport == check.report)
        for lag in Pair.Horizon.allCases {
            let series = comparison.moments(lag)
            #expect(series.first?.issue == 2)
            #expect(series.last?.elapsed ?? 0 > 0)
            for event in [true, false] {
                let cell = try #require(comparison.cell(lag, event: event))
                let selected = series.filter { $0.event == event }
                #expect(selected.count == cell.scored && !selected.isEmpty)
                #expect(selected.filter(\.below).count == cell.below)
                #expect(selected.filter(\.above).count == cell.above)
            }
            #expect(series.allSatisfy {
                $0.id - $0.issue == lag.rawValue && check.samples[$0.id].sensor == $0.observed &&
                    check.samples[$0.id].scale == check.samples[$0.issue].scale
            })
        }
    }

    @Test("Every plotted pair excludes interrupted forecasts and reacquisition") func gaps() throws {
        let task = TA.Replay(subject: 3, seed: 5101, scenario: .gap, policy: .fixed)
        let pair = try Pair(task)
        let cells = pair.learnedReport.forecast.cells
        #expect(cells.map(\.dropped).reduce(0, +) > 0)
        #expect(pair.learner.summary.measured == 6 * 20 * TA.hour)
        #expect(pair.fixed.summary.measured == pair.learner.summary.measured)
        let underlying = try task.banded(.onlineBand)
        for lag in Pair.Horizon.allCases {
            let series = pair.moments(lag)
            #expect(!series.isEmpty)
            #expect(series.allSatisfy { point in
                underlying.samples[(point.issue - 2) ... point.id].allSatisfy { $0.sensor != nil }
            })
        }
    }

    @Test("Compatibility with the second model and rejection of out-of-plan combinations") func cases() throws {
        for trial in [TA.Replay(policy: .spaced), TA.Replay(subject: 201, seed: 9101)] {
            #expect(throws: TA.Replay.Failure.self) { try Pair(trial) }
        }
        let choice = TA.Replay(subject: 101, seed: 8101, scenario: .up)
        let result = try Pair(choice)
        #expect(result.learner.summary.measured == TA.Readout.count && !result.moments(.far).isEmpty)
        #expect(result.fixedReport.forecast.cells.allSatisfy { $0.crossed == 0 && $0.maxAbsolute == 150 })
    }

    @Test("No completed display from expired tasks, mismatched cases or incomplete results")
    @MainActor func cancellation() async throws {
        let choice = TA.Replay()
        let model = TrioAdaptBandRun()
        let pair = try Pair(choice)
        let old = AsyncThrowingStream<Pair.Event, Error>.makeStream()
        model.start(choice, events: old.stream)
        model.clear()
        old.continuation.yield(.result(pair))
        old.continuation.finish()
        await Task.yield()
        #expect(model.running == nil && model.result == nil && !model.failed)
        for trial in [choice, TA.Replay(scenario: .down)] {
            model.start(trial, events: AsyncThrowingStream { stream in
                stream.yield(.result(pair))
                stream.finish()
            })
            for _ in 0 ..< 1000 where model.running != nil { await Task.yield() }
            #expect(model.failed == (trial != choice))
            #expect((model.result != nil) == (trial == choice))
        }
        model.start(choice, events: AsyncThrowingStream { $0.finish() })
        for _ in 0 ..< 1000 where model.running != nil { await Task.yield() }
        #expect(model.failed && model.result == nil)
    }
}
