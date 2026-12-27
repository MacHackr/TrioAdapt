import Testing
@testable import Trio

@Suite("TrioAdapt · Isolated delayed search") struct BandStudyTests {
    typealias TA = TrioAdapt

    @Test("The two nominal series and all sixteen TA-01 stress experiments are selectable") func coverage() throws {
        var count = 0
        for family in TA.Replay.Family.allCases {
            for key in TA.Cohort.keys(family) {
                let allowed = family == .primary || family == .transfer
                #expect(key.trial.supportsBands == allowed)
                if allowed { count += 1 }
            }
        }
        let stress = TA.Scenario.allCases.filter { !TA.TransferTrial.scenarios.contains($0) }
        #expect(stress.count == 16)
        for id in 3 ... 10 {
            for seed in [UInt64(5101), UInt64(5102)] {
                for event in stress {
                    let task = TA.Replay(subject: id, seed: seed, scenario: event, policy: .fixed)
                    #expect(task.supportsBands)
                    count += 1
                }
            }
        }
        #expect(count == 736)
        for task in [
            TA.Replay(subject: 1, seed: 101), TA.Replay(subject: 3, seed: 14101), TA.Replay(scenario: .gap),
            TA.Replay(subject: 3, seed: 5101, scenario: .gap, policy: .standard),
            TA.Replay(policy: .spaced), TA.Replay(method: .combined)
        ] {
            #expect(!task.supportsBands)
            #expect(throws: TA.Replay.Failure.self) { try task.banded(.onlineBand) }
        }
    }

    @Test("A recorder changes no receipt, observation or episode") func recorder() throws {
        let trial = TA.Trial(subject: TA.VirtualAdult.all[0], seed: 101, scenario: .down, policy: .standard)
        for method in TA.ForecastBands.Method.allCases {
            let study = try TA.BandStudy.run(trial.world, method: method)
            let direct = try trial.run(TA.BandController(method))
            #expect(study.samples == direct)
            #expect(study.report.choices.total == TA.length)
            #expect(study.report.choices.searched > 0)
            let cells = study.report.forecast.cells
            #expect(cells.count == 4 && cells.allSatisfy { $0.scored > 0 })
            if method == .staticBand {
                #expect(cells.allSatisfy { $0.lowerLoss == $0.fixedLowerLoss && $0.upperLoss == $0.fixedUpperLoss })
            }
        }
    }
}
