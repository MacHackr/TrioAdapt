import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Reproducible guided replays") struct GuidedReplayTests {
    typealias TA = TrioAdapt
    typealias Guide = TA.GuidedReplay

    @Test("An example sets every control and its comparator in a single transaction") func transitions() {
        var setup = TA.ReplaySetup()
        #expect(setup.guide == nil && setup.comparator == .trio)
        #expect(Set(Guide.allCases.map(\.name)).count == Guide.allCases.count)
        for previous in Guide.allCases {
            for guide in Guide.allCases {
                setup.open(previous)
                setup.open(guide)
                let trial = setup.trial
                #expect(trial == guide.trial && setup.guide == guide && !guide.prompt.isEmpty)
                #expect(setup.comparator == guide.comparator && trial.comparators.contains(guide.comparator))
                #expect(trial.families.contains(trial.family) && trial.family.subjects.contains(trial.subject))
                #expect(trial.availableScenarios.contains(trial.scenario) && trial.availableSeeds.contains(trial.seed))
                #expect(trial.reviewChoices.contains(trial.policy))
                setup.trial = trial
                #expect(setup.guide == guide)
                setup.dismiss()
                #expect(setup.guide == nil && setup.trial == trial && setup.comparator == guide.comparator)
            }
        }
        setup.open(.baseline)
        setup.trial.family = .primary
        #expect(setup.guide == nil && setup.comparator == .combined)
        setup.open(.simultaneous)
        setup.trial.scenario = .down
        #expect(setup.guide == nil && setup.comparator == .ablation)
        setup.open(.thresholds)
        setup.comparator = .trio
        #expect(setup.guide == nil && setup.trial == Guide.thresholds.trial)
        setup.open(.meals)
        setup.trial.procedureChoice = .notice
        #expect(setup.guide == nil && setup.comparator == .daily)
    }

    @Test("TA-13 compares the factor with an independent glucose clock, including relapse") func clocks() throws {
        for guide in [Guide.clocks, .temporary] {
            let trial = guide.trial
            let twin = try #require(trial.undisturbed)
            let result = try TA.PairedGlucose(selection: trial, changed: trial.run(.adapt), stable: twin.run(.adapt))
            let clock = result.clock(.standard)
            #expect(clock.relapse)
            if guide == .clocks {
                #expect(result.responseMinutes == 900 && result.returnMinutes == nil)
                #expect(clock.firstPass == 265 && clock.permanent == 1187)
            } else {
                #expect(result.begin == TA.day && result.returnMinutes == 2750)
                #expect(clock.firstPass == 147 && clock.permanent == 1218)
            }
        }
    }

    @Test("TA-15 example passes both six-day checks, but misses the second day") func joint() throws {
        let guide = Guide.simultaneous
        let result = try guide.trial.joint(with: guide.comparator, archived: false)
        #expect(result.meets && result.rise.failuresByDay.isEmpty && result.fall.failuresByDay == [2])
        #expect(result.rise.reviewed.referenceEdits == 2 && result.fall.reviewed.referenceEdits == 1)
        #expect(result.rise.reviewed.edits == 0 && result.fall.reviewed.edits == 0)
    }

    @Test("Contrasting glucose thresholds and simulated rescue counts reproduce TA-04 and TA-07") func lows() throws {
        for guide in [Guide.thresholds, .meals] {
            let trial = guide.trial
            let current = try trial.run(.adapt).summary
            let prior = try trial.run(guide.comparator).summary
            if guide == .thresholds {
                #expect(current.changes == 2 && prior.changes == 3)
                #expect(current.below70 == 76 && prior.below70 == 133)
                #expect(current.below54 == 6 && prior.below54 == 3)
            } else {
                #expect(current.below70 == 86 && prior.below70 == 175)
                #expect(current.below54 == 0 && prior.below54 == 37)
                #expect(current.rescues == 10 && prior.rescues == 26)
            }
        }
    }

    @Test("Two stationary needs expose a false factor shift and a mistaken change estimate") func stationary() throws {
        let meals = Guide.confounding
        let learned = try meals.trial.run(.adapt)
        let fixed = try meals.trial.run(meals.comparator)
        #expect(learned.falseShift && !fixed.falseShift)
        let start = Guide.baseline
        let low = try start.trial.run(.adapt)
        let high = try start.trial.run(start.comparator)
        let last = try #require(low.history?.points.last)
        #expect(abs(last.laterDifference - expm1(0.2912928094538824)) < 1E-8)
        #expect(low.summary.inRange == 1664 && high.summary.inRange == 1721)
        #expect(!low.falseShift)
    }
}
