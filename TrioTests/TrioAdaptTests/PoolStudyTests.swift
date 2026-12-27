import Testing
@testable import Trio

@Suite("TrioAdapt · Isolated model pool") struct PoolStudyTests {
    typealias TA = TrioAdapt

    @Test("The interactive pairing supports precisely both nominal comparison matrices") func cases() throws {
        var count = 0
        for family in TA.Replay.Family.allCases {
            for key in TA.Cohort.keys(family) {
                let allowed = family == .primary || family == .transfer
                #expect(key.trial.supportsPool == allowed)
                if allowed { count += 1 }
            }
        }
        #expect(count == 480)
        for task in [
            TA.Replay(subject: 1, seed: 101), TA.Replay(subject: 3, seed: 13101),
            TA.Replay(scenario: .gap), TA.Replay(policy: .spaced), TA.Replay(method: .combined)
        ] {
            #expect(!task.supportsPool)
            #expect(throws: TA.Replay.Failure.self) { try task.pooled(.pool) }
        }
    }

    @Test("Collecting scores cannot change one virtual action, its receipt or its glucose") func audit() throws {
        let trial = TA.Trial(subject: TA.VirtualAdult.all[0], seed: 101, scenario: .down, policy: .standard)
        for method in TA.ForecastPool.Method.allCases {
            let study = try TA.PoolStudy.run(trial.world, method: method)
            let direct = try trial.run(TA.PoolController(method))
            #expect(study.samples == direct)
            #expect(study.entries.count < 192)
            var last: TA.PoolStudy.Entry?
            for item in study.entries {
                let step = item.step
                let score = item.update.score
                #expect(step >= 14 && step < TA.length)
                #expect(study.samples[step].decision.factor == item.update.signal.factor)
                #expect(score.loss <= score.bound + 1E-10)
                if let last, last.update.segment == item.update.segment {
                    #expect(step == last.step + TA.hour)
                    #expect(score.ticket == last.update.next)
                } else {
                    #expect(score.ticket.hour == 0 && score.ticket.weights == TA.ForecastPool.uniform)
                }
                last = item
            }
        }
    }
}
