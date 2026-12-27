import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Elapsed evidence and interrupted histories") struct EvidenceClockTests {
    typealias TA = TrioAdapt
    typealias Mode = TA.ObservationContinuity
    typealias Estimate = TA.ReversibleEstimate

    private func signal(_ model: inout Estimate, _ count: Int, ratio: Double = 1) {
        let p = TA.BenchProfile(TA.VirtualAdult.all[0])
        let effect = TA.DelayModel.Impact(insulin: ratio * p.hourly / 12, carbs: 0, scheduled: p.hourly / 12)
        for _ in 0 ..< count {
            model.observe(from: 123, to: 123, impact: effect, profile: p, event: false)
        }
    }

    private func absence(_ model: inout Estimate, _ count: Int) {
        for t in 1 ... count { model.interrupt(long: t >= 24, missing: true) }
        model.interrupt(long: false, warming: true)
        model.interrupt(long: false, warming: true)
        model.finishRecovery()
    }

    private func prepared(_ continuity: Mode) -> Estimate {
        var model = Estimate(TA.ForecastOptions.selected.change, continuity: continuity)
        signal(&model, 2 * TA.day)
        return model
    }

    @Test("An eligible partial hour uses actual mass and ignores all four unsupported intervals")  func boundaries() {
        for mode in Mode.allCases {
            var model = prepared(mode)
            absence(&model, 1)
            signal(&model, 8, ratio: 1.3)
            switch mode {
            case .partial:
                #expect(model.lastEvent == .estimated)
                #expect(model.factor > 1)
                #expect(model.clock.elapsed == 0)
            case .whole:
                #expect(model.lastEvent == .discarded)
                #expect(model.factor == 1)
                #expect(model.clock.elapsed == 0)
            case .join,
                 .restart:
                #expect(model.lastEvent == .none)
                #expect(model.clock.elapsed == 8)
                signal(&model, 4)
                #expect(model.lastEvent == (mode == .join ? .estimated : .integrated))
            }
        }
        var missingEnd = prepared(.partial)
        signal(&missingEnd, 11, ratio: 1.5)
        missingEnd.interrupt(long: false, missing: true)
        #expect(missingEnd.lastEvent == .discarded)
        #expect(missingEnd.factor == 1)
        var insufficient = prepared(.partial)
        absence(&insufficient, 2)
        signal(&insufficient, 7)
        #expect(insufficient.lastEvent == .discarded)
    }

    @Test("Calendar pairing compares the same phase, preserving an explicit empty hour")  func phases() {
        var model = prepared(.whole)
        for _ in 0 ..< 2 {
            signal(&model, 12, ratio: 1.3)
            signal(&model, 12, ratio: 0.8)
            signal(&model, 12, ratio: 1.1)
            signal(&model, 21 * 12)
        }
        absence(&model, 1)
        signal(&model, 8)
        signal(&model, 12, ratio: 0.8)
        signal(&model, 12, ratio: 1.1)
        #expect(model.lastEvent == .estimated)
        #expect(abs(model.evidence) < 1E-12)
        #expect(model.agreement == 0)
        absence(&model, 1)
        signal(&model, 8)
        absence(&model, 1)
        signal(&model, 8)
        signal(&model, 12, ratio: 1.5)
        #expect(model.lastEvent == .integrated)
    }

    @Test("No retained deviation survives six hours without an eligible hour")  func expiration() {
        for mode in [Mode.join, .whole, .partial] {
            var model = prepared(mode)
            signal(&model, TA.day, ratio: 1.3)
            #expect(model.factor > 1.15)
            for _ in 0 ..< 11 {
                absence(&model, 1)
                signal(&model, 2)
            }
            #expect(model.clock.unsupported == 66)
            #expect(model.factor > 1.15)
            absence(&model, 1)
            signal(&model, 2)
            #expect(model.lastEvent == .expired)
            #expect(model.clock.policy == mode)
            #expect(!model.clock.started)
            #expect(model.factor == 1)
            signal(&model, 12)
            #expect(model.lastEvent == .integrated)
        }
    }

    @Test("The 24th missing value clears the prior, while nonmissing quality failures break continuity")  func reset() {
        for mode in Mode.allCases {
            var model = prepared(mode)
            signal(&model, TA.day, ratio: 0.75)
            let before = model.factor
            #expect(before < 0.95)
            for _ in 0 ..< 23 { model.interrupt(long: false, missing: true) }
            #expect(model.factor == before)
            model.interrupt(long: true, missing: true)
            #expect(model.lastEvent == .reset)
            #expect(model.factor == 1)
            #expect(model.clock.policy == mode)
            var suspicious = prepared(mode)
            suspicious.interrupt(long: false, missing: true)
            suspicious.interrupt(long: false)
            signal(&suspicious, 12)
            #expect(suspicious.lastEvent == .integrated)
        }
    }

    @Test("No missing readings means all actions, reviews, estimates and plant states agree")  func uninterrupted() throws {
        let trial = TA.Trial(subject: TA.VirtualAdult.all[0], seed: 777, scenario: .reverse, policy: .standard)
        let expected = try trial.run(TA.PredictiveController(experiment: .combined, options: .selected))
        for mode in [Mode.join, .whole, .partial] {
            let alternative = TA.PredictiveController(experiment: .combined, options: .selected, continuity: mode)
            let equal = try trial.run(alternative) == expected
            #expect(equal)
        }
    }
}
