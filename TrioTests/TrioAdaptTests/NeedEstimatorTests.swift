import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Identification independent of the patient model")
struct NeedEstimatorTests {
    typealias TA = TrioAdapt
    let profile = TA.BenchProfile(TA.VirtualAdult.all[0])

    @Test("The delay model conserves each input, even over long lags")
    func delayMass() {
        var delay = TA.DelayModel(hourly: profile.hourly)
        let baseline = delay.pendingInsulin
        var insulin = 0.0
        var carbs = 0.0
        for step in 0 ..< 400 {
            let flux = delay.advance(units: profile.hourly / 12 + (step == 10 ? 3 : 0), grams: step == 20 ? 45 : 0)
            insulin += flux.insulin - profile.hourly / 12
            carbs += flux.carbs
        }
        #expect(abs(insulin + delay.pendingInsulin - baseline - 3) < 1E-9)
        #expect(abs(carbs + delay.pendingCarbs - 45) < 1E-9)
    }

    /// Under constant glucose, an increase in confirmed effective delivery at the
    /// same carb input is evidence for an increase in demand.
    func evidence(_ ratio: Double, level: Double = 135) -> TA.BalanceWindow {
        var result = TA.BalanceWindow()
        for _ in 0 ..< TA.hour {
            result.append(
                from: level, to: level, impact: .init(insulin: ratio * profile.hourly / 12, carbs: 0), profile: profile
            )
        }
        return result
    }

    @Test("Both estimators follow a sustained change, then release it")
    func sustainedAndReversed() {
        for method in [TA.NeedEstimator.Method.bayes, .balance] {
            for ratio in [0.75, 1.25] {
                var estimator = TA.NeedEstimator(method: method)
                for _ in 0 ..< 24 {
                    estimator.update(evidence(ratio), sensitivity: profile.sensitivity)
                }
                #expect(abs(estimator.factor - ratio) < 0.075)
                for _ in 0 ..< 36 {
                    estimator.update(evidence(1), sensitivity: profile.sensitivity)
                }
                #expect(abs(estimator.factor - 1) < 0.06)
            }
        }
    }

    @Test("Incomplete windows, nonfinite evidence and low glucose cannot raise the factor")
    func rejection() {
        var estimator = TA.NeedEstimator(method: .bayes)
        estimator.update(.init(), sensitivity: profile.sensitivity)
        estimator.update(evidence(.nan), sensitivity: profile.sensitivity)
        #expect(estimator.updates == 0)
        for _ in 0 ..< 12 {
            estimator.update(evidence(1.5, level: 76), sensitivity: profile.sensitivity)
        }
        #expect(estimator.factor <= 1)
        estimator.invalidate(longGap: true)
        #expect(estimator.factor == 1)
        #expect(estimator.updates == 0)
    }

    @Test("Single-window rate of change is limited, frozen arm stays neutral")
    func transient() {
        var estimator = TA.NeedEstimator(method: .bayes)
        estimator.update(evidence(1.6), sensitivity: profile.sensitivity)
        #expect(estimator.factor <= 1.055)
        var frozen = TA.NeedEstimator(method: .frozen)
        for _ in 0 ..< 24 { frozen.update(evidence(0.7), sensitivity: 40) }
        #expect(frozen.factor == 1)
    }

    @Test("Sensor reacquires after missing data and rejects implausible jumps and stalls")
    func signal() {
        var tracker = TA.SensorTrack()
        #expect(tracker.update(110) == false)
        #expect(tracker.update(112) == false)
        #expect(tracker.update(113) == true)
        #expect(tracker.update(nil) == false)
        #expect(tracker.update(115) == false)
        #expect(tracker.update(116) == false)
        #expect(tracker.update(114) == true)
        #expect(tracker.update(220) == false)
        for _ in 0 ..< 12 { _ = tracker.update(220) }
        #expect(tracker.update(220) == false)
        #expect(tracker.update(Int.max) == false)
    }
}
