import Testing
@testable import Trio

@Suite("TrioAdapt · Retrospective cost of one skipped review") struct DeferralEffectTests {
    typealias TA = TrioAdapt
    typealias Effect = TA.DeferralEffect

    // Preregistered program-check case 001/10992, never a training or reserved observation.
    private func trace(_ rule: TA.DeferralRule, controller: TA.DeferralController = .combined) throws -> TA.Readout {
        var trial = TA.Trial(subject: TA.VirtualAdult.all[0], seed: 10992, scenario: .up, policy: .standard)
        trial.initialScale = 0.85
        let actual = try TA.DeferralLoop(controller: controller, rule: rule).simulate(trial.world)
        return try TA.Readout(samples: actual.samples, appointments: .deferral(rule, actual.reviews))
    }

    private func learned(_ threshold: Int) throws -> TA.DeferralRule {
        try .learned(TA.DeferralScore(weights: [Int](repeating: 0, count: TA.DeferralScore.count), threshold: threshold))
    }

    @Test("The first possible change disappears but six-day target time in the archived pilot drops by 265 minutes")  func missedChange(
    ) throws {
        let control = try trace(.reachable)
        let skipped = try trace(learned(0))
        let result = try Effect(learned: skipped, reachable: control)
        #expect(result.opportunity == 1 && result.outcome == .skippedChange)
        #expect(result.score == 0 && result.threshold == 0)
        #expect(result.offered == -1 && result.executed == -1)
        #expect(result.rescues == 0)
        #expect(result.overall.inRangeMinutes == -265)
        #expect(result.overall.lowMinutes == 0 && result.overall.veryLowMinutes == 0)
        #expect(result.nextDay?.inRangeMinutes == -15)
        #expect(throws: TA.Replay.Failure.invalidSample) { try Effect(learned: control, reachable: skipped) }
        let wrong = try trace(.reachable, controller: .adapt)
        #expect(throws: TA.Replay.Failure.invalidSample) { try Effect(learned: skipped, reachable: wrong) }
    }

    @Test("No threshold crossing differs from no eligible opportunity")  func noImpact() throws {
        for controller in [TA.DeferralController.adapt, .combined] {
            let comparison = try trace(.reachable, controller: controller)
            let observed = try trace(learned(1), controller: controller)
            let report = try Effect(learned: observed, reachable: comparison)
            #expect(report.executed == 0 && report.offered == 0)
            #expect(report.overall.inRangeMinutes == 0 && report.overall.lowMinutes == 0)
            if controller == .adapt {
                #expect(report.outcome == .ineligible && report.opportunity == nil)
                #expect(report.score == nil && report.nextDay == nil)
            } else {
                #expect(report.outcome == .kept && report.opportunity == 1)
                #expect(report.score == 0 && report.nextDay?.inRangeMinutes == 0)
            }
        }
    }

    @Test("All time differences count five-minute slots with inclusive 70 and 180 boundaries")  func thresholds() {
        let first = [54, 53, 69, 70, 180, 181]
        let other = [70, 70, 71, 72, 179, 180]
        let delta = Effect.Difference(first[...], other[...])
        #expect(delta.inRangeMinutes == -20 && delta.lowMinutes == 15 && delta.veryLowMinutes == 5)
    }
}
