import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Predictive controller, virtual endpoint only")
struct PredictiveControllerTests {
    typealias TA = TrioAdapt
    let origin = Date(timeIntervalSince1970: 1_767_222_000)
    let subject = TA.VirtualAdult.all[0]

    func observation(
        _ i: Int, _ value: Int?, scale: Double = 1, active: TA.TemporaryRate? = nil, receipt: Bool = true
    ) -> TA.Observation {
        let p = TA.BenchProfile(subject, scale: scale)
        return TA.Observation(
            time: origin.addingTimeInterval(Double(i) * 300), sensor: value, announcedGrams: 0,
            rescueGrams: 0, mealUnits: 0, profile: p, active: active,
            previous: i > 0 && receipt ? TA.Receipt(hourly: p.hourly, micro: 0, meal: 0) : nil
        )
    }

    @Test("Missing samples suppress increases and cancel a high rate, no repeated bolus")
    func stale() throws {
        var controller = TA.PredictiveController(.bayes)
        for i in 0 ..< 20 { _ = try controller.decide(observation(i, 155 + i % 4)) }
        let high = TA.TemporaryRate(hourly: 3, minutes: 25)
        let first = try controller.decide(observation(20, nil, active: high))
        #expect(first.state == .waiting)
        #expect(first.temporary?.minutes == 0)
        #expect(first.micro == 0)
        let low = TA.TemporaryRate(hourly: 0.1, minutes: 15)
        let second = try controller.decide(observation(21, nil, active: low))
        #expect(second.temporary == nil)
        for i in 22 ..< 48 {
            let action = try controller.decide(observation(i, nil))
            #expect(action.state == .waiting)
            #expect(action.micro == 0)
            if i >= 44 { #expect(action.factor == 1) }
        }
        let restart = try controller.decide(observation(48, 132))
        #expect(restart.state == .waiting)
    }

    @Test("A low trajectory takes precedence over demand, and a duplicate tick cannot learn")
    func low() throws {
        var controller = TA.PredictiveController(.balance)
        for (i, sensor) in [120, 110, 97, 82, 75].enumerated() {
            let action = try controller.decide(observation(i, sensor))
            if sensor <= 82 {
                #expect(action.state == .guarded)
                #expect(action.temporary?.hourly == 0)
                #expect(action.micro == 0)
            }
        }
        #expect(try controller.decide(observation(4, 200)).state == .waiting)
        #expect(try controller.decide(observation(5, 95, receipt: false)).state == .waiting)
    }

    @Test("No hidden dependence on future perturbations or on a previous run")
    func repeatable() throws {
        let trial = TA.Trial(subject: subject, seed: 126, scenario: .up, policy: .fixed)
        let other = TA.Trial(subject: subject, seed: 126, scenario: .down, policy: .standard)
        let controller = TA.PredictiveController(.bayes)
        let a = try trial.run(controller, steps: TA.warmup + 1)
        let b = try other.run(controller, steps: TA.warmup + 1)
        #expect(a.map(\.decision) == b.map(\.decision))
        #expect(a.map(\.receipt) == b.map(\.receipt))
        #expect(a.contains { abs($0.decision.factor - 1) > 0.01 })
    }
}
