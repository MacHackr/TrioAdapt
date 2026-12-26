import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Distinguishing a repeating cycle from a change")
struct DailyEstimateTests {
    typealias TA = TrioAdapt
    let profile = TA.BenchProfile(TA.VirtualAdult.all[0])

    private func block(_ ratio: Double) -> TA.BalanceWindow {
        let baseline = profile.hourly / 12
        var evidence = TA.BalanceWindow()
        for _ in 0 ..< TA.hour {
            let flux = TA.DelayModel.Impact(insulin: ratio * baseline, carbs: 0, scheduled: baseline)
            evidence.append(from: 123, to: 123, impact: flux, profile: profile)
        }
        return evidence
    }

    @Test("Repeated positive and negative half-days cancel at the same clock phase")
    func repeats() {
        var estimator = TA.DailyEstimate()
        for hour in 0 ..< 96 {
            let factor = estimator.update(block(hour % 24 < 12 ? 0.75 : 1.25), sensitivity: 40, parameters: .daily)
            if hour >= 31 {
                #expect(abs(estimator.contrast) < 1E-10)
                #expect(abs(factor - 1) < 1E-10)
            }
        }
    }

    @Test("A persistent shift changes the phase contrast, missingness erases it")
    func interrupt() {
        var estimator = TA.DailyEstimate()
        for hour in 0 ..< 32 {
            _ = estimator.update(block(hour < 24 ? 1 : 1.25), sensitivity: 40, parameters: .daily)
        }
        #expect(estimator.contrast > 0.2)
        estimator.interrupt()
        #expect(estimator.contrast == 0)
        let renewed = estimator.update(block(1.25), sensitivity: 40, parameters: .daily)
        #expect(renewed == 1)
    }
}
