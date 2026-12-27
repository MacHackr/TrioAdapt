import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Closed meal coordination selection") struct MealSearchTests {
    typealias TA = TrioAdapt
    typealias Search = TrioAdapt.MealSearch
    typealias Choice = TrioAdapt.MealSearch.Candidate

    @Test("The fitting cases and held-out profiles are not available in the ranking") func matrix() throws {
        let cases = try Search.matrix()
        #expect(cases.count == 1008)
        #expect(Set(cases.map(\.number)) == Set([1, 2, 901, 902, 903, 904]))
        #expect(Set(cases.map(\.seed)) == Set(UInt64(9061) ... 9066))
        #expect(Set(cases.map(\.scenario)).count == 14)
        #expect(Set(cases.map(\.policy)) == Set([.fixed, .standard]))
        let keys = cases.map { "\($0.number)-\($0.seed)-\($0.scenario.rawValue)-\($0.policy.rawValue)" }
        #expect(Set(keys).count == cases.count)
        let memory = try Choice("memory", index: 8)
        let forest = try TA.MealForest(TA.MealForest.archive)
        let fitting = try TA.ForecastTraining(number: 1, seed: 9032, scenario: .up, policy: .fixed)
        #expect(throws: TA.Metabolism.Failure.self) { try memory.perform(fitting, forest: forest) }
        #expect(throws: TA.Metabolism.Failure.self) {
            try TA.ForecastTraining(number: 301, seed: 9061, scenario: .up, policy: .fixed)
        }
    }

    @Test("Mode and index must identify exactly one predeclared candidate") func candidates() throws {
        for (name, index) in [("memory", -1), ("current", 9), ("combined", 0), ("constant", -1), ("latest", 1)] {
            #expect(throws: TA.Metabolism.Failure.self) { try Choice(name, index: index) }
        }
        for i in TA.MealForest.indices {
            let recent = try Choice("current", index: i)
            let memory = try Choice("memory", index: i)
            #expect(recent.method == .current)
            #expect(memory.method == .memory)
        }
    }

    @Test("One review policy, both model families, independently reset histories")  func paired() throws {
        let forest = try TA.MealForest(TA.MealForest.archive)
        for n in [2, 903] {
            let trial = try TA.ForecastTraining(number: n, seed: 9061, scenario: .gap, policy: .standard)
            let control = try trial.run(TA.PredictiveController(experiment: .combined, options: .selected))
            let baseline = try Search.Record(control, trial: trial)
            let reports = control.filter { $0.stimulus.reported > 0 }
            let scored = reports.filter { $0.step >= TA.warmup }.count
            for (name, index) in [("combined", -1), ("constant", -2), ("current", 2), ("memory", 2)] {
                let candidate = try Choice(name, index: index)
                let samples = try candidate.perform(trial, forest: forest)
                let metrics = try Search.Record(samples, trial: trial)
                let evidence = Search.evidence(samples)
                #expect(metrics.summary.tape == baseline.summary.tape)
                #expect(metrics.counts.reduce(0,+) == reports.count)
                #expect(metrics.assessed.reduce(0,+) == scored)
                #expect(evidence.count == reports.count)
                #expect(evidence.map { $0[0] } == reports.map(\.step))
                let consistent = samples.allSatisfy {
                    $0.receipt.meal == $0.mealLevel.simulatedInput($0.profileMeal) && $0.receipt.meal <= $0.profileMeal
                }
                #expect(consistent)
                if name == "combined" {
                    let identical = samples == control
                    #expect(identical)
                    #expect(metrics.assessed == [scored, 0, 0, 0])
                } else if name == "constant" {
                    #expect(metrics.assessed == [0, scored, 0, 0])
                } else {
                    let repeated = try candidate.perform(trial, forest: forest)
                    let identical = samples == repeated
                    #expect(identical)
                }
            }
        }
    }
}
