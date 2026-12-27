import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Locked meal evaluation") struct MealEvaluationTests {
    typealias TA = TrioAdapt
    typealias Trial = TA.MealTrial
    typealias Test = TA.MealEvaluation

    @Test("The third Hovorka draw is separate, has the prespecified phase and admits only the fixed study design")  func matrix() throws {
        #expect(TA.MealForest.selectedIndex == 5)
        #expect(TA.ForecastOptions.selectedIndex == 477)
        let profiles = TA.Hovorka.Parameters.mealHoldout
        let reserved = Set(profiles.map(\.number))
        #expect(reserved == Set(301 ... 308))
        #expect(reserved.isDisjoint(with: TA.ForecastTraining.subjects))
        #expect(reserved.isDisjoint(with: TA.Hovorka.Parameters.all.map(\.number)))
        #expect(reserved.isDisjoint(with: TA.Hovorka.Parameters.forecastHoldout.map(\.number)))
        #expect(Set(Test.stress).count == 16)
        #expect(Set(Test.stress).isDisjoint(with: TA.TransferTrial.scenarios))
        let offsets = [35, 205, 385, 585, 760, 935, 1120, 1315]
        for (i, parameters) in profiles.enumerated() {
            let trial = try Trial(number: parameters.number, seed: 9201, scenario: .up, policy: .fixed)
            #expect(trial.startMinute == offsets[i])
            #expect(trial.subject == parameters)
            let world = trial.world()
            #expect(world.startTime.timeIntervalSince(TA.VirtualClock.baseline) == Double(offsets[i] * 60))
            #expect(world.tape.count == TA.length)
            #expect(world.tape.filter { $0.reported > 0 }.count == 24)
            #expect(world.tape.allSatisfy { !$0.missing })
        }
        for (subject, seed, scenario, policy) in [
            (301, 9101, TA.Scenario.down, TA.ReviewPolicy.fixed), (201, 9201, .stable, .standard),
            (301, 9201, .reverse, .fixed), (302, 9201, .up, .spaced), (901, 9061, .up, .fixed),
            (10, 4101, .reverse, .fixed), (3, 5101, .gap, .standard), (1, 4101, .up, .fixed)
        ] {
            #expect(throws: TA.Metabolism.Failure.self) {
                try Test.run(subject: subject, seed: UInt64(seed), scenario: scenario, policy: policy)
            }
        }
    }

    @Test("All four histories start afresh and the intervention signal cannot affect earlier samples")  func trajectories() throws {
        let trial = try Trial(number: 306, seed: 9201, scenario: .pulseDown, policy: .standard)
        let world = trial.world()
        let result = try Test.run(subject: 306, seed: 9201, scenario: .pulseDown, policy: .standard)
        #expect(result.evidence.traces.map(\.arm) == ["combined", "constant", "current", "memory"])
        #expect(result.evidence.selected == 5)
        #expect(result.samples.count == 4)
        let baseline = try world.run(TA.PredictiveController(experiment: .combined, options: .selected))
        let unchanged = result.samples[0] == baseline
        #expect(unchanged)
        for (i, samples) in result.samples.enumerated() {
            let events = result.evidence.traces[i].events
            #expect(events.count == 24)
            let supported = samples.allSatisfy {
                $0.receipt.meal == $0.mealLevel.simulatedInput($0.profileMeal) && $0.receipt.meal <= $0.profileMeal
            }
            #expect(supported)
            let first = events.first { $0[2] != 0 }?.first ?? TA.length
            let identical = samples[..<first] == baseline[..<first]
            #expect(identical)
            if i < 2 { #expect(events.allSatisfy { $0[2] == i }) }
        }
        let replay = try TA.Coordination.memory.simulate(world)
        let repeated = replay == result.samples[3]
        #expect(repeated)
    }
}
