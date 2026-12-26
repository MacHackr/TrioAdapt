import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Isolated simulation continuations") struct EvolutionTests {
    typealias TA = TrioAdapt

    private struct Recorder: TA.MealPolicy {
        let level: TA.MealLevel
        var context: [(TA.Observation, TA.BenchDecision?)] = []

        mutating func select(_ request: TA.Observation, after previous: TA.BenchDecision?) -> TA.MealLevel {
            context.append((request, previous))
            return level
        }
    }

    private struct Echo: TA.VirtualController {
        func decide(_ input: TA.Observation) -> TA.BenchDecision {
            TA.BenchDecision(factor: 1 + input.mealUnits, state: .tracking)
        }
    }

    @Test("The coordinator can only remove part of a simulated input and cannot create one")  func grid() {
        for tick in 0 ... 300 {
            let nominal = Double(tick) / 20
            let values = TA.MealLevel.allCases.map { $0.simulatedInput(nominal) }
            #expect(values[0] == nominal)
            #expect(values.sorted(by: >) == values)
            #expect(values.allSatisfy { $0 >= 0 && $0 <= nominal && TA.VirtualPump.rounded($0) == $0 })
            #expect(values[1] == Double((7 * tick + 4) / 8) / 20)
            #expect(values[2] == Double((6 * tick + 4) / 8) / 20)
            #expect(values[3] == Double((5 * tick + 4) / 8) / 20)
        }
    }

    @Test("The controller receives the final meal while the coordinator receives only past decisions")  func information() throws {
        let world = TA.Trial(subject: TA.VirtualAdult.all[0], seed: 9031, scenario: .stable, policy: .fixed).world
        var recorder = Recorder(level: .second)
        let samples = try world.run(Echo(), meals: &recorder, steps: TA.day)
        #expect(recorder.context.count == TA.day)
        #expect(recorder.context[0].1 == nil)
        #expect(recorder.context[0].0.previous == nil)
        for t in samples.indices {
            let sample = samples[t]
            let (request, previous) = recorder.context[t]
            #expect(request.sensor == sample.sensor)
            #expect(request.rescueGrams == sample.rescue)
            #expect(request.announcedGrams == sample.stimulus.reported)
            #expect(sample.receipt.meal == TA.MealLevel.second.simulatedInput(request.mealUnits))
            #expect(sample.decision.factor == 1 + sample.receipt.meal)
            if t > 0 {
                #expect(request.previous == samples[t - 1].receipt)
                #expect(previous == samples[t - 1].decision)
            }
        }
        #expect(samples.filter { $0.receipt.meal > 0 }.count == 3)
    }

    @Test("An independent continuation cannot mutate the nominal trajectory")  func copiedWorlds() throws {
        let trial = TA.Trial(subject: TA.VirtualAdult.all[0], seed: 9032, scenario: .up, policy: .standard)
        let world = trial.world
        try compareBranches(world)
        let transfer = TA.TransferTrial(subject: TA.Hovorka.Parameters.all[0], seed: 8101, scenario: .down, policy: .standard)
        try compareBranches(transfer.world())
    }

    private func compareBranches<P>(_ world: TA.VirtualWorld<P>) throws {
        let start = try #require(world.tape.indices.first { $0 > TA.warmup && world.tape[$0].reported > 0 })
        let length = start + 5 * TA.hour + 1
        let controller = TA.PredictiveController(experiment: .combined, options: .selected)
        let ordinary = try world.run(controller, steps: length)
        var policy = TA.ProfileMeals()
        var history = try TA.VirtualWorld<P>.Evolution(world, initial: controller, steps: length)
        for _ in 0 ..< start { _ = try history.next(meals: &policy) }
        var branch = history
        var alternate = Recorder(level: .third)
        let first = try branch.next(meals: &alternate)
        #expect(first.sensor == ordinary[start].sensor)
        #expect(first.plasma == ordinary[start].plasma)
        #expect(first.receipt.meal < ordinary[start].receipt.meal)
        var final = first
        while branch.step < length { final = try branch.next(meals: &policy) }
        #expect(final.plasma != ordinary[length - 1].plasma)
        #expect(history.step == start)
        while history.step < length {
            let expected = ordinary[history.step]
            let actual = try history.next(meals: &policy)
            #expect(actual == expected)
        }
        #expect(throws: TA.Metabolism.Failure.self) { try history.next(meals: &policy) }
    }
}
