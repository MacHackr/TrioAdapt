import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · limits on the response clock") struct FactorClockTests {
    typealias TA = TrioAdapt
    typealias Clock = TA.FactorClock

    @Test("Only global changes are timed. Short and reversing challenges end on schedule")  func scenarios() throws {
        #expect(TA.Scenario.phoneChoices.count == 21)
        for scenario in TA.Scenario.phoneChoices {
            guard scenario.isGlobal else {
                #expect(Clock(scenario) == nil)
                continue
            }
            let clock = try #require(Clock(scenario))
            switch scenario {
            case .pulseDown,
                 .pulseUp: #expect(clock.steps == TA.day)
            case .briefDown,
                 .briefUp: #expect(clock.steps == 72)
            case .reverse: #expect(clock.steps == 3 * TA.day)
            default: #expect(clock.steps == TA.Readout.count)
            }
            let expected: Double
            switch scenario {
            case .mildDown: expected = 0.94
            case .mildUp: expected = 1.06
            case .strongDown: expected = 0.80
            case .strongUp: expected = 1.20
            case .briefDown,
                 .down,
                 .pulseDown,
                 .rampDown: expected = 0.875
            default: expected = 1.125
            }
            #expect(clock.ratio == expected)
            #expect(clock.matches(expected))
            #expect(!clock.matches(expected > 1 ? expected.nextDown : expected.nextUp))
        }
    }

    @Test("The representable values on either side of the critical median are distinguished")  func edges() throws {
        for arm in TA.Arm.allCases {
            if arm == .ablation {
                #expect(Clock.bounds(arm) == nil)
                continue
            }
            let scale = try #require(Clock.bounds(arm))
            for clock in TA.Scenario.phoneChoices.compactMap(Clock.init) {
                let edge = (clock.rising ? scale.upperBound : scale.lowerBound) / clock.ratio
                let low = edge.nextDown.nextDown
                let high = edge.nextUp.nextUp
                #expect(clock.permits(low, in: scale) == clock.rising)
                #expect(clock.permits(high, in: scale) != clock.rising)
                #expect(!clock.permits(Double.nan, in: scale))
                #expect(!clock.permits(0, in: scale))
            }
        }
    }

    private func readout(_ prior: Double, _ value: Double, count: Int = TA.Readout.count) throws -> TA.Readout {
        let data = try JSONSerialization.data(withJSONObject: [
            "cgm": Array(repeating: 120, count: count),
            "factors": Array(repeating: value, count: count),
            "preFactor": prior, "edits": [Int](), "rescueCount": 0
        ])
        return try JSONDecoder().decode(TA.Readout.self, from: data)
    }

    @Test("An absent hit, a fixed sensor, a bounded signal and invalid records stay separate")  func scale() throws {
        let same = try readout(1.10, 1.10)
        #expect(same.factorResult(.up, arm: .trio) == .excluded)
        #expect(same.factorResult(.up, arm: .adapt) == .missed)
        #expect(same.factorResult(.up, arm: .ablation) == .fixed)
        #expect(same.factorResult(.down, arm: .trio) == .missed)
        #expect(same.factorResult(.unannounced, arm: .trio) == .notApplicable)
        let short = try readout(1.10, 1.10, count: 10)
        #expect(short.factorResult(.up, arm: .trio) == .inconsistent)
        let outside = try readout(1.10, 1.35)
        #expect(outside.factorResult(.up, arm: .trio) == .inconsistent)
        #expect(outside.factorResult(.up, arm: .adapt) == .detected(minutes: 360))
    }

    @Test("iPhone examples show the real bound and the original single-trajectory clock")  func examples() throws {
        let trial = TA.GuidedReplay.meals.trial
        for arm in [TA.Arm.adapt, .combined] {
            let history = try trial.run(arm)
            #expect(history.factorResult(trial.scenario, arm: arm) == .excluded)
            #expect(history.responseMinutes(trial.scenario) == nil)
        }
        let other = TA.GuidedReplay.clocks.trial
        let hit = try other.run(.adapt)
        #expect(hit.factorResult(other.scenario, arm: .adapt) == .detected(minutes: 780))
    }
}
