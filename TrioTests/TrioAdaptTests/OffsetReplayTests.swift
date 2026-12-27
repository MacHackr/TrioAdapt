import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Paired numerical starting profiles in the phone replay") struct OffsetReplayTests {
    typealias TA = TrioAdapt
    typealias Replay = TA.Replay

    @Test("Adjusting a selector never creates a third condition or a different stimulus tape") func selection() throws {
        for procedure in Replay.Procedure.allCases {
            var choice = Replay(scenario: .compression, policy: .spaced, dailyTrio: true)
            choice.procedureChoice = procedure
            choice.family = .offset
            if procedure == .deferral {
                #expect(choice.family == .offset && choice.policy == .standard)
                #expect(choice.scenario == .up && !choice.dailyTrio)
                #expect(choice.availableSeeds == [9301, 9302])
                #expect(!choice.comparators.contains(.oppositeStart))
                #expect(throws: Replay.Failure.invalidSample) { try choice.run(.oppositeStart) }
                continue
            }
            guard procedure.infersChange else {
                #expect(!choice.families.contains(.offset))
                #expect(choice.family != .offset)
                #expect(choice.otherOffset == nil)
                #expect(throws: Replay.Failure.invalidSample) { try choice.run(.oppositeStart) }
                continue
            }
            #expect(choice.studyName == "TA‑11")
            #expect(choice.family.subjects == 401 ... 404)
            #expect(choice.scenario == .up)
            #expect(choice.policy == .fixed && !choice.dailyTrio)
            #expect(choice.availableSeeds == [9301, 9302])
            #expect(choice.availableScenarios == TA.TransferTrial.scenarios)
            #expect(choice.reviewChoices == [.fixed, .standard])
            #expect(choice.referenceChoice.resourceName == "TA11-401-9301")
            #expect(choice.referenceChoice.procedure == .first)
            #expect(choice.referenceChoice.archivedKeys.count == 10)
            #expect(choice.comparators.contains(.oppositeStart))
            #expect(choice.otherOffset == 9302)
            #expect(choice.seedTitle(9301) == "Start −15 %")
            #expect(choice.title(for: .oppositeStart).contains("Start +15 %"))
            #expect(choice.regimeNote(for: .oppositeStart) != nil)
            for (i, start) in [95, 445, 830, 1195].enumerated() {
                choice.subject = i + 401
                #expect(choice.startMinute == start)
                #expect(choice.referenceChoice.startMinute == start)
            }
            let previous = choice
            choice.seed = 9302
            #expect(choice.otherOffset == 9301)
            #expect(choice.title(for: .oppositeStart).contains("Start −15 %"))
            #expect(choice.continuing(.trio, from: previous) == .trio)
            #expect(choice.continuing(.oppositeStart, from: previous) == .oppositeStart)
            choice.family = .transfer
            #expect(choice.continuing(.oppositeStart, from: previous) == choice.preferredComparator)
            #expect(throws: Replay.Failure.invalidSample) { try choice.run(.oppositeStart) }
            choice.family = .offset
            choice.procedureChoice = .notice
            #expect(choice.family == .coordination)
            #expect(choice.continuing(.trio, from: previous) == .daily)
            #expect(!choice.comparators.contains(.oppositeStart))
        }
    }

    @Test("The neutral auxiliary study and other procedures are unavailable even by direct construction") func unavailable() throws {
        var request = Replay(subject: 401, seed: 9301, scenario: .up)
        #expect(throws: Replay.Failure.invalidSample) { try request.run(.adapt) }
        #expect(throws: Replay.Failure.invalidSample) { try request.run(.oppositeStart) }
        request.procedureChoice = .regime
        request.seed = 9300
        #expect(request.otherOffset == nil)
        #expect(throws: Replay.Failure.invalidSample) { try request.run(.adapt) }
        #expect(throws: Replay.Failure.invalidSample) { try request.referenceChoice.run(.trio) }
        request.seed = 9302
        request.policy = .spaced
        #expect(throws: Replay.Failure.invalidSample) { try request.run(.oppositeStart) }
    }

    @Test("The two geometric ratios have separate, bounded denominators") func interpretation() {
        func point(_ bias: Double, _ change: Double, _ sd: Double) -> TA.RegimeHistory.Point {
            let estimate = TA.RegimePosterior.Estimate(
                bias: bias, change: change, spread: sd, down: 0.6, neutral: 0.3, up: 0.1, brief: 0.2, sustained: 0.5
            )
            return TA.RegimeHistory.Point(step: 0, estimate: estimate, observations: 12, phase: .updated, factor: 1)
        }
        let value = point(log(1 / 0.85), log(0.90), 0.1)
        #expect(value.valid)
        #expect(abs(value.startDifference - 0.15 / 0.85) < 1E-12)
        #expect(abs(value.laterDifference + 0.10) < 1E-12)
        #expect(!point(0.2, 0, 0.1).valid)
        #expect(!point(0, -0.37, 0.1).valid)
        #expect(!point(0, 0, 0.55).valid)
        #expect(!point(.infinity, 0, 0).valid)
    }

    @Test("The second curve is a fresh simulation of the opposite condition and is reversible") func counterpart() throws {
        var request = Replay(scenario: .pulseDown, policy: .standard)
        request.procedureChoice = .regimeMemory
        request.family = .offset
        request.subject = 404
        let first = try request.run(.adapt)
        let second = try request.run(.oppositeStart)
        let example = try TA.OffsetTrial(number: 404, seed: 9302, scenario: .pulseDown, policy: .standard)
        let expected = try request.regimeLoop(for: .adapt).simulate(example.world())
        let history = try #require(second.history)
        let rebuilt = try TA.Readout(samples: expected, history: history)
        #expect(second == rebuilt)
        #expect(first != second)
        #expect(request.seed == 9301)
        request.seed = 9302
        #expect(try request.run(.adapt) == second)
        #expect(try request.run(.oppositeStart) == first)
        #expect(request.resourceName == "TA11-404-9302")
    }
}
