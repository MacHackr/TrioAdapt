import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Time-aligned counterfactual")
struct MatchedEstimateTests {
    typealias TA = TrioAdapt
    let profile = TA.BenchProfile(TA.VirtualAdult.all[0])

    private func window(_ ratio: Double, carbs: Double, load: Double = 1) -> TA.BalanceWindow {
        let baseline = profile.hourly * load / 12
        let level = 123 + 8 * min(2, load - 1)
        var evidence = TA.BalanceWindow()
        for _ in 0 ..< TA.hour {
            let flux = TA.DelayModel.Impact(insulin: ratio * baseline, carbs: carbs, scheduled: baseline)
            evidence.append(from: level, to: level, impact: flux, profile: profile)
        }
        return evidence
    }

    @Test("An exactly covered meal does not create fictitious demand from a mismatched absorption curve")
    func aligned() {
        var estimator = TA.NeedEstimator(method: .matched)
        for i in 0 ..< 72 {
            estimator.update(window(1, carbs: i % 4 == 0 ? 8 : 0, load: i % 5 == 0 ? 4 : 1), sensitivity: 40)
            #expect(abs(estimator.factor - 1) < 1E-9)
        }
    }

    @Test("Opposing changes and recovery from a displacement are possible")
    func change() {
        for target in [0.75, 1.25] {
            var estimator = TA.NeedEstimator(method: .matched)
            for _ in 0 ..< 24 { estimator.update(window(target, carbs: 0), sensitivity: 40) }
            #expect(abs(estimator.factor - target) < 0.05)
            for _ in 0 ..< 36 { estimator.update(window(1, carbs: 0), sensitivity: 40) }
            #expect(abs(estimator.factor - 1) < 0.03)
        }
    }
}
