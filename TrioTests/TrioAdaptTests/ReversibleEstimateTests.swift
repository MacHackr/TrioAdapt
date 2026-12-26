import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Reversible hour-paired changes") struct ReversibleEstimateTests {
    typealias TA = TrioAdapt
    typealias Estimate = TA.ReversibleEstimate

    private func cycle(_ model: inout Estimate, count: Int, ratio: Double, low: Double = 115, ambiguity: Double = 0) {
        for _ in 0 ..< count {
            model.update(ratio: ratio, reference: 1.0, lowest: low, fractionAmbiguous: ambiguity)
        }
    }

    @Test("When opposing phases agree, a stale estimate can be removed without immediately reversing it")  func reversion() {
        for value in [0.75, 1.25] {
            var model = Estimate(.init())
            var slow = Estimate(.init(reversal: 0))
            cycle(&model, count: 48, ratio: 1)
            cycle(&slow, count: 48, ratio: 1)
            cycle(&model, count: 24, ratio: value)
            cycle(&slow, count: 24, ratio: value)
            #expect(abs(model.factor - 1) > 0.19)
            #expect(abs(slow.factor - model.factor) < 1E-8)
            cycle(&model, count: 6, ratio: 1)
            cycle(&slow, count: 6, ratio: 1)
            #expect(model.opposedHours > 0)
            #expect(model.evidence * (value - 1) < 0)
            #expect(model.agreement > 0.99)
            #expect((model.factor - 1) * (value - 1) >= 0)
            #expect(abs(model.factor - 1) < abs(slow.factor - 1))
            #expect(abs(model.factor - 1) < 0.10)
        }
    }

    @Test("Alternating phases match their own history and a single outlier has low support")  func periodic() {
        var model = Estimate(.init())
        for _ in 0 ..< 3 {
            cycle(&model, count: 12, ratio: 1.3)
            cycle(&model, count: 12, ratio: 0.7)
        }
        #expect(abs(model.factor - 1) < 1E-8)
        #expect(abs(model.evidence) < 1E-8)
        #expect(model.agreement == 0)
        cycle(&model, count: 1, ratio: 3)
        #expect(model.agreement <= 0.25)
        #expect(model.factor < 1.06)
    }

    @Test("A doubtful hour weakens upward evidence only")  func attribution() {
        var rising = Estimate(.init(ambiguity: 1))
        var falling = Estimate(.init(ambiguity: 1))
        cycle(&rising, count: 48, ratio: 1)
        cycle(&falling, count: 48, ratio: 1)
        cycle(&rising, count: 24, ratio: 1.5, ambiguity: 1)
        cycle(&falling, count: 24, ratio: 0.7, ambiguity: 1)
        #expect(rising.factor == 1)
        #expect(rising.ambiguousHours == 24)
        #expect(falling.factor < 0.85)
        #expect(falling.ambiguousHours == 0)
    }

    @Test("A fast rise is ambiguous only if there was no recent announcement")  func mealTiming() {
        let p = TA.BenchProfile(TA.VirtualAdult.all[0])
        let effect = TA.DelayModel.Impact(insulin: 1.4 * p.hourly / 12, carbs: 0, scheduled: p.hourly / 12)
        for announced in [true, false] {
            var model = Estimate(.init())
            var previous = 120.0
            for i in 0 ..< 96 {
                let current = previous + ((48 ..< 54).contains(i) ? 6 : 0)
                model.observe(
                    from: previous, to: current, impact: effect, profile: p, event: i == 47 && announced
                )
                previous = current
            }
            #expect((model.ambiguousHours == 0) == announced)
        }
    }

    @Test("A low observation vetoes a rise, interruptions break phase matching and a long gap reinitializes")  func continuity() {
        var model = Estimate(.init())
        cycle(&model, count: 48, ratio: 1)
        cycle(&model, count: 12, ratio: 1.5, low: 87)
        #expect(model.factor == 1)
        cycle(&model, count: 4, ratio: 1.5)
        #expect(model.factor > 1)
        cycle(&model, count: 1, ratio: 1.5, low: 68)
        #expect(model.factor == 1)
        model.interrupt(long: false)
        cycle(&model, count: 11, ratio: 0.6)
        #expect(model.factor == 1)
        #expect(model.evidence == 0)
        model.interrupt(long: true)
        #expect(model.factor == 1)
        #expect(model.uncertainty == 0.15)
    }
}
