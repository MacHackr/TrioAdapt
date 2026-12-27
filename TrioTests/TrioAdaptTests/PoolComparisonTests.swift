import Testing
@testable import Trio

@Suite("TrioAdapt · Two closed model loops in the phone view") struct PoolComparisonTests {
    typealias TA = TrioAdapt
    typealias Pair = TA.PoolComparison

    @Test("The interactive weights belong to the time of issue, the losses to completed hours")  func timeline() throws {
        let trial = TA.Replay(scenario: .down, policy: .standard)
        var steps: [Int] = []
        let comparison = try Pair(trial) { steps.append($0) }
        #expect(steps == Array(stride(from: TA.hour, through: Pair.work, by: TA.hour)))
        let check = try trial.pooled(.pool)
        #expect(comparison.learner == (try TA.Readout(samples: check.samples)))
        #expect(comparison.equal == (try TA.Readout(samples: trial.pooled(.equal).samples)))
        #expect(comparison.intervals == Set(check.entries.map(\.update.segment)).count)
        #expect(comparison.moments.count == check.entries.count)
        var loss = 0.0, uniform = 0.0
        #expect(comparison.index(atOrBefore: 0) == nil)
        for (i, row) in check.entries.enumerated() {
            let item = comparison.moments[i]
            let score = row.update.score
            loss += score.loss
            uniform += score.unweightedLoss
            #expect(item.id == row.step && item.issue == row.step - TA.hour)
            #expect(item.elapsed == (row.step - TA.warmup) * 5)
            #expect(item.weights == score.ticket.weights)
            #expect(item.loss == loss && item.uniform == uniform && loss <= item.bound + 1E-8)
            #expect(comparison.index(atOrBefore: item.id) == i)
            #expect(comparison.index(atOrBefore: item.id - 1) == (i == 0 ? nil : i - 1))
        }
    }

    @Test("Only supported matches run, and the second model family keeps its own stimulus")  func validity() throws {
        #expect(throws: TA.Replay.Failure.self) { try Pair(TA.Replay(policy: .spaced)) }
        let choice = TA.Replay(subject: 103, seed: 8102, scenario: .pulseDown)
        let pair = try Pair(choice)
        #expect(pair.trial == choice)
        #expect(pair.learner.summary.measured == TA.Readout.count)
        #expect(pair.equal.summary.measured == TA.Readout.count)
        #expect(pair.learner.edits.isEmpty && pair.equal.edits.isEmpty)
        #expect(pair.moments.first?.elapsed ?? 0 < 0)
        #expect(pair.moments.last?.elapsed ?? 0 > 0)
    }

    @Test("Errors, late reports and partial progress never replace another selected case")
    @MainActor func publications() async throws {
        let model = TrioAdaptPoolRun()
        let choice = TA.Replay()
        let pair = try Pair(choice)
        let stale = AsyncThrowingStream<Pair.Event, Error>.makeStream()
        model.start(choice, events: stale.stream)
        model.start(TA.Replay(scenario: .down), events: AsyncThrowingStream { stream in
            stream.yield(.result(pair))
            stream.finish()
        })
        stale.continuation.yield(.result(pair))
        stale.continuation.finish()
        for _ in 0 ..< 1000 where model.running != nil { await Task.yield() }
        #expect(model.running == nil && model.result == nil && model.failed)
        for ticks in [[1, 2], [12, 4], [-1], [Pair.work + 1]] {
            model.start(choice, events: AsyncThrowingStream { stream in
                for tick in ticks { stream.yield(.progress(tick)) }
                stream.finish()
            })
            for _ in 0 ..< 1000 where model.running != nil { await Task.yield() }
            #expect(model.failed && model.result == nil && model.progress == 0)
        }
        model.start(choice, events: AsyncThrowingStream { stream in
            stream.yield(.result(pair))
            stream.finish()
        })
        for _ in 0 ..< 1000 where model.running != nil { await Task.yield() }
        #expect(!model.failed && model.result?.trial == choice)
        model.clear()
        #expect(model.result == nil && model.running == nil && model.progress == 0)
        model.start(TA.Replay(scenario: .gap))
        #expect(model.result == nil && model.failed)
    }
}
