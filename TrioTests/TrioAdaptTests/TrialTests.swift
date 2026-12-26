import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Trial causality and review model")
struct TrialTests {
    typealias TA = TrioAdapt

    struct Passive: TA.VirtualController {
        mutating func decide(_ input: TA.Observation) throws -> TA.BenchDecision {
            TA.BenchDecision(state: .waiting)
        }
    }

    @Test("Paired perturbations use common stimuli, different seeds are distinct")
    func pairing() {
        let a = TA.stimuli(subject: 1, seed: 35, scenario: .up)
        let b = TA.stimuli(subject: 1, seed: 35, scenario: .down)
        let c = TA.stimuli(subject: 1, seed: 36, scenario: .up)
        #expect(a == b)
        #expect(a != c)
        #expect(a.filter { $0.meal > 0 }.count == 24)
        #expect(TA.Scenario.pulseUp.change(at: TA.day - 1).peripheral == 1.25)
        #expect(TA.Scenario.pulseUp.change(at: TA.day).peripheral == 1)
        #expect(TA.Scenario.pulseDown.change(at: -1).hepatic == 1)
        #expect(TA.Scenario.rampDown.change(at: 3 * TA.day).hepatic == 0.75)
    }

    @Test("Simulated review uses past observed values only, low precedence and a two-day cooldown")
    func review() {
        var reviewer = TA.Reviewer()
        let high = [Int](repeating: 181, count: TA.day)
        var mixed = high
        for i in 0 ..< 3 { mixed[i] = 53 }
        #expect(reviewer.review(.standard, at: 2 * TA.day, readings: high) == .none)
        #expect(reviewer.review(.standard, at: 3 * TA.day, readings: mixed) == .down)
        #expect(reviewer.review(.standard, at: 4 * TA.day, readings: high) == .blocked)
        #expect(reviewer.scale == 0.9)
        #expect(reviewer.review(.standard, at: 5 * TA.day, readings: high) == .up)
        #expect(reviewer.scale == 1)
        #expect(reviewer.review(.standard, at: 6 * TA.day, readings: []) == .inadequate)
        #expect(reviewer.review(.fixed, at: 7 * TA.day, readings: high) == .none)
        #expect(reviewer.review(.standard, at: 8 * TA.day, readings: high) == .none)
    }

    @Test("Thresholds at 70 and 180 are inclusive, a quarter above target does not trigger an edit")
    func exactBoundaries() {
        var reviewer = TA.Reviewer()
        var glucose = [Int](repeating: 70, count: 144) + [Int](repeating: 180, count: 144)
        for i in 0 ..< 72 { glucose[i] = 181 }
        #expect(reviewer.review(.standard, at: 3 * TA.day, readings: glucose) == .stable)
        glucose[72] = 181
        #expect(reviewer.review(.standard, at: 4 * TA.day, readings: glucose) == .up)
    }

    @Test("The two plants diverge only after the perturbation, and only through feedback")
    func causality() throws {
        let person = TA.VirtualAdult.all[0]
        let up = TA.Trial(subject: person, seed: 31, scenario: .up, policy: .fixed)
        let down = TA.Trial(subject: person, seed: 31, scenario: .down, policy: .fixed)
        let a = try up.run(Passive(), steps: TA.warmup + 13)
        let b = try down.run(Passive(), steps: TA.warmup + 13)
        #expect(zip(a, b).prefix(TA.warmup + 1).allSatisfy { $0.sensor == $1.sensor && $0.plasma == $1.plasma })
        #expect(a[TA.warmup + 12].plasma > b[TA.warmup + 12].plasma)
    }
}
