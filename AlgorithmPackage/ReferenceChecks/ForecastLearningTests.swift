import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Isolated forecast mechanisms") struct ForecastLearningTests {
    typealias TA = TrioAdapt
    typealias Policy = TA.PredictiveController
    typealias Training = TA.ForecastTraining

    @Test("Zero forecast weights exactly reproduce both underlying policies")  func identity() throws {
        var zero = TA.ForecastOptions()
        zero.prediction.gain = 0
        zero.prediction.tailWeight = 0
        for id in [2, 903] {
            let plan = try Training(number: id, seed: 9003, scenario: .pulseDown, policy: .fixed)
            let pairs = [
                (Policy(learning: true), Policy(experiment: .calibrated, options: zero)),
                (Policy(experiment: .reversible, options: zero), Policy(experiment: .combined, options: zero))
            ]
            for (reference, candidate) in pairs {
                let a = try plan.run(reference, steps: TA.day + 40)
                let b = try plan.run(candidate, steps: TA.day + 40)
                #expect(a.map(\.decision) == b.map(\.decision))
                #expect(a.map(\.plasma) == b.map(\.plasma))
                #expect(a.map(\.receipt) == b.map(\.receipt))
            }
        }
    }

    @Test("No policy can use future switches or a hidden change direction during warm-up")  func blinded() throws {
        let a = try Training(number: 901, seed: 9003, scenario: .up, policy: .fixed)
        let b = try Training(number: 901, seed: 9003, scenario: .down, policy: .standard)
        for mode in TA.ForecastMode.allCases {
            let controller = Policy(experiment: mode, options: .init())
            let x = try a.run(controller, steps: TA.warmup + 1)
            let y = try b.run(controller, steps: TA.warmup + 1)
            #expect(x.map(\.decision) == y.map(\.decision))
            #expect(x.map(\.receipt) == y.map(\.receipt))
            #expect(x.map(\.sensor) == y.map(\.sensor))
        }
    }

    @Test("A profile change clears the fitted coefficients and outstanding errors, keeping the chosen mode")  func reset() throws {
        let subject = TA.VirtualAdult.all[0]
        var policy = Policy(experiment: .combined, options: .init())
        var pump = TA.VirtualPump()
        for i in 0 ..< 144 {
            let clock = TA.VirtualClock.baseline.addingTimeInterval(Double(i * 300))
            let profile = TA.BenchProfile(subject, scale: i < 96 ? 1 : 0.9)
            let signal = TA.Observation(
                time: clock, sensor: 125 + i % 8, announcedGrams: 0, rescueGrams: 0,
                mealUnits: 0, profile: profile, active: pump.active, previous: pump.receipt
            )
            let response = try policy.decide(signal)
            _ = try pump.accept(response, profile: profile, meal: 0)
            if i == 95 { #expect(policy.forecastAudit.allSatisfy { $0.observations > 0 }) }
            if i == 96 {
                #expect(policy.forecastAudit.count == 7)
                #expect(policy.forecastAudit.allSatisfy { $0.observations == 0 })
                #expect(response.factor == 1)
            }
        }
        #expect(policy.forecastAudit.count == 7)
        #expect(policy.forecastAudit.allSatisfy { $0.observations > 0 })
    }
}
