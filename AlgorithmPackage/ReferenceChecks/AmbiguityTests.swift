import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Observational ambiguity under identical virtual feedback") struct AmbiguityTests {
    typealias TA = TrioAdapt
    typealias Study = TA.AmbiguityTrial

    @Test("The declared contrasts are disjoint from tuning and ordinary reference comparisons")  func matrix() throws {
        let groups = try [TA.Scenario.stable, .up, .down].map { try Study.alternatives($0) }
        #expect(groups.map(\.count) == [6, 2, 1])
        #expect(groups[1][1].1 == TA.day)
        #expect(groups[2][0].1 == TA.day)
        #expect(throws: Study.Failure.input) { try Study.run(arm: "trio", subject: 3, seed: 4101, source: .up) }
        #expect(throws: Study.Failure.input) { try Study.run(arm: "adapt", subject: 3, seed: 4101, source: .bias) }
        #expect(throws: TA.Metabolism.Failure.self) { try Study.run(arm: "adapt", subject: 1, seed: 4101, source: .up) }
        #expect(throws: TA.Metabolism.Failure.self) { try Study.run(arm: "adapt", subject: 103, seed: 8103, source: .up) }
    }

    @Test("Both amplitude and one-step change are inclusive and signed symmetrically")  func bounds() {
        func reading(_ value: Double) -> Study.Point {
            Study.Point(
                step: 0, firstPlasma: 100, secondPlasma: 100, firstInterstitial: 100, secondInterstitial: 100 - value,
                noise: 0, difference: value, observed: 100, natural: Int((100 - value).rounded())
            )
        }
        for sign in [-1.0, 1.0] {
            #expect(!reading(sign * 30).exceeds(sign * 27))
            #expect(reading(sign * 30.001).exceeds(sign * 28))
            #expect(reading(sign * 4).exceeds(sign * 0.99))
            #expect(!reading(sign * 3).exceeds(0))
        }
    }

    @Test("Identical model histories right-censor with no fabricated difference")  func identity() throws {
        let trial = TA.Trial(subject: TA.VirtualAdult.all[2], seed: 4101, scenario: .stable, policy: .fixed)
        let result = try Study.construct(trial.world, TA.PredictiveController(learning: true), [(.stable, 0)])
        let pair = try #require(result.pairs.first)
        #expect(pair.evidenceTicks == 864)
        #expect(pair.points.count == 864)
        #expect(pair.points.allSatisfy {
            $0.difference == 0 && $0.observed == $0.natural && $0.firstPlasma == $0.secondPlasma
        })
    }

    @Test("A false claim of a common initial segment is rejected")  func onset() throws {
        let trial = TA.Trial(subject: TA.VirtualAdult.all[2], seed: 4101, scenario: .stable, policy: .fixed)
        #expect(throws: Study.Failure.inconsistentState) {
            try Study.construct(trial.world, TA.PredictiveController(learning: true), [(.up, TA.day)])
        }
    }

    @Test("Actual closed loops agree while true model states differ after the return")  func returned() throws {
        let answer = try Study.run(arm: "combined", subject: 208, seed: 9101, source: .down)
        let pair = try #require(answer.pairs.first)
        #expect(pair.start == TA.warmup + TA.day)
        #expect(pair.points.first?.difference == 0)
        #expect(pair.points.contains { $0.firstPlasma != $0.secondPlasma && $0.natural != $0.observed })
        var previous = 0.0
        for p in pair.points {
            #expect(p.exceeds(previous) == (p.step == pair.evidenceTicks))
            #expect(p.observed == Int(min(400, max(39, (p.secondInterstitial + (p.noise + p.difference)).rounded()))))
            previous = p.difference
        }
    }
}
