import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Delayed self-calibration") struct ForecastCalibrationTests {
    typealias TA = TrioAdapt
    typealias Learner = TA.ForecastCalibration
    private let tuning = TA.PredictiveParameters.selected
    private let settings = TA.CalibrationSettings()
    private let constant = Learner.Features(1, 0, 0, 0, 0, 0, 0, 0)

    private func signal(
        _ level: Double, source: Double = 0, exposure: Double = 0, event: Bool = false
    ) -> Learner.Moment {
        Learner.Moment(
            level: level, extrapolation: level, disturbance: 0, factor: 1,
            features: constant, source: source, exposure: exposure, event: event
        )
    }

    @Test("The first label is not available before its complete horizon")  func delayed() {
        var model = Learner(settings: settings, tuning: tuning)
        let baseline = tuning.resting
        for _ in 0 ..< 6 { _ = model.update(signal(baseline)) }
        #expect(model.audit.allSatisfy { $0.observations == 0 })
        let first = model.update(signal(baseline - 24))
        #expect(model.audit.map(\.observations) == [1, 0, 0, 0, 0, 0, 0])
        #expect(model.audit[0].adjustedAbsolute == 24)
        #expect(model.audit[0].adjustedOver20 == 1)
        #expect(first.at(6).bias < 0)
        #expect(first.at(3).bias == first.at(6).bias * 0.5)
        #expect(first.at(0) == Learner.Correction())
        #expect(first.at(43) == Learner.Correction())
        for _ in 7 ... 42 { _ = model.update(signal(baseline)) }
        #expect(model.audit.map(\.observations) == [7, 6, 5, 4, 3, 2, 1])
    }

    @Test("Late actions cancel from the error label when the model is exact")  func causalAssignment() {
        var model = Learner(settings: settings, tuning: tuning)
        let r = exp(-5 / tuning.reversionMinutes)
        var level = 158.0
        var slope = 2.4
        let ratio = 1.16
        for i in 0 ..< 600 {
            // Nonperiodic realized inputs are deliberately unknown to earlier issues.
            let source = Double(i * 83 % 101) / 27
            let exposure = Double((i * 43 + 4) % 97) / 22
            if i > 0 {
                level = tuning.resting + (level - tuning.resting) * r + source - exposure / ratio + slope
                slope *= tuning.persistence
            }
            _ = model.update(.init(
                level: level, extrapolation: level, disturbance: slope, factor: ratio,
                features: constant, source: source, exposure: exposure, event: false
            ))
        }
        for item in model.audit {
            #expect(item.observations > 90)
            #expect(item.baselineAbsolute < 1E-8)
            #expect(item.adjustedAbsolute < 1E-8)
        }
    }

    @Test("A meal or interruption invalidates labels crossing the event, not labels due at the event")  func interruption() {
        var model = Learner(settings: settings, tuning: tuning)
        for i in 0 ... 12 { _ = model.update(signal(120, event: i == 6)) }
        #expect(model.audit.map(\.observations) == [2, 0, 0, 0, 0, 0, 0])
        model.interrupt(clearFits: false)
        for i in 0 ... 6 { _ = model.update(signal(120, event: i == 2)) }
        #expect(model.audit.map(\.observations) == [2, 0, 0, 0, 0, 0, 0])
        model.interrupt(clearFits: true)
        #expect(model.audit.allSatisfy { $0 == Learner.Audit() })
        let clean = model.update(signal(120))
        #expect(clean.shifts.allSatisfy { $0 == Learner.Correction() })
    }

    @Test("The regression separates two contexts and is bounded under isolated outliers")  func contexts() {
        var fit = Learner.Fit(settings)
        let low = Learner.Features(1, -1, 0.25, 0, 1, 0, 0, 0)
        let high = Learner.Features(1, 1, 0.25, 0, 1, 0, 0, 0)
        for i in 0 ..< 180 {
            let sign = i.isMultiple(of: 2)
            let x = sign ? low : high
            let proposal = fit.proposal(x, settings: settings)
            fit.learn(x, error: sign ? -30 : 30, issued: proposal.bias, settings: settings)
        }
        #expect(fit.proposal(low, settings: settings).bias < -13)
        #expect(fit.proposal(high, settings: settings).bias > 13)
        #expect(fit.audit.adjustedAbsolute < fit.audit.baselineAbsolute)
        #expect(fit.audit.adjustedOver20 < fit.audit.baselineOver20)
        let before = fit.proposal(low, settings: settings)
        fit.learn(low, error: 900, issued: before.bias, settings: settings)
        let after = fit.proposal(low, settings: settings)
        #expect(abs(after.bias - before.bias) < 1)
        #expect((0 ... 50).contains(after.tail))
    }

    @Test("The one-sided margin uses a rolling upper quantile of overprediction")  func tail() {
        var fit = Learner.Fit(settings)
        for i in 0 ..< 64 {
            fit.learn(constant, error: i < 10 ? -80 : 1, issued: 0, settings: settings)
        }
        #expect(fit.proposal(constant, settings: settings).tail == 50)
        fit.learn(constant, error: 1, issued: 0, settings: settings)
        #expect(fit.proposal(constant, settings: settings).tail == 0)
    }
}
