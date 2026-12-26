import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Reserved synthetic evaluation group")
struct ForecastTrialTests {
    typealias TA = TrioAdapt
    typealias Trial = TA.ForecastTrial

    @Test("The protected eight profiles cannot be swapped with development or transfer inputs")
    func inputs() throws {
        for invalid in [1, 2, 10, 101, 108, 200, 209, 901, 904] {
            #expect(throws: TA.Metabolism.Failure.self) {
                try Trial(number: invalid, seed: 9101, scenario: .up, policy: .fixed)
            }
        }
        for (seed, scenario, policy) in [
            (UInt64(9102), TA.Scenario.down, TA.ReviewPolicy.fixed),
            (9101, .gap, .standard), (9101, .up, .strict), (8101, .up, .spaced)
        ] {
            #expect(throws: TA.Metabolism.Failure.self) {
                try Trial(number: 201, seed: seed, scenario: scenario, policy: policy)
            }
        }
        #expect(TA.ForecastOptions.selectedIndex == 477)
        #expect(TA.PredictiveParameters.selectedIndex == 329)
    }

    @Test("Clock and paired inputs are unchanged across review schedules")
    func matrix() throws {
        let minutes = [65, 255, 400, 565, 730, 940, 1055, 1360]
        var trials = 0
        for number in 201 ... 208 {
            for scenario in TA.TransferTrial.scenarios {
                let raw = TA.stimuli(subject: number, seed: 9101, scenario: scenario)
                let offset = minutes[number-201]
                let shifted = TA.TransferTrial.rotateMeals(raw, by: offset / 5)
                for schedule in [TA.ReviewPolicy.fixed, .standard, .spaced] {
                    let trial = try Trial(number: number, seed: 9101, scenario: scenario, policy: schedule)
                    let world = trial.world()
                    #expect(trial.startMinute == offset)
                    #expect(world.startTime.timeIntervalSince(TA.VirtualClock.baseline) == Double(offset * 60))
                    #expect(world.tape == shifted)
                    #expect(world.policy == schedule)
                    #expect(world.perturbationAt(-1).peripheral == 1)
                    #expect(world.perturbationAt(0).peripheral == scenario.change(at: 0).peripheral)
                    trials += 1
                }
            }
        }
        #expect(trials == 120)
    }

    @Test("Independent runs share an exact history before an external change")
    func causalPrefix() throws {
        func simulate(_ scenario: TA.Scenario) throws -> [TA.Trial.Sample] {
            let trial = try Trial(number: 207, seed: 9101, scenario: scenario, policy: .fixed)
            return try trial.world().run(TA.PredictiveController(experiment: .combined, options: .selected),
                                         steps: TA.warmup + 13)
        }
        let up = try simulate(.up)
        let down = try simulate(.down)
        let common = zip(up, down).prefix(TA.warmup + 1)
        #expect(common.allSatisfy {
            $0.sensor == $1.sensor && $0.plasma == $1.plasma &&
                $0.receipt == $1.receipt && $0.decision == $1.decision
        })
        #expect(up[TA.warmup + 12].plasma != down[TA.warmup + 12].plasma)
    }
}
