import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Prospective appointment choices in the phone replay") struct DeferralReplayTests {
    typealias TA = TrioAdapt
    typealias Replay = TA.Replay

    @Test("The historical repeat offers exactly 1,040 controller cases and one daily Trio reference per world")  func selection() throws {
        var replay = Replay(scenario: .compression, policy: .spaced, dailyTrio: true)
        replay.procedureChoice = .deferral
        #expect(replay.studyName == "TA‑14 · Wiederholung")
        #expect(replay.families == Replay.Family.allCases)
        #expect(replay.scenario == .up && replay.policy == .standard && !replay.dailyTrio)
        #expect(replay.deferralController == .combined && replay.preferredComparator == .bound)
        #expect(replay.comparators == [.trio, .daily, .bound, .firstOpportunity])
        let labels = replay.comparators.map { replay.title(for: $0) }
        #expect(Set(labels).count == labels.count)
        #expect(replay.comparators.allSatisfy { replay.deferralNote(for: $0) != nil })
        var total = 0
        for family in replay.families {
            replay.family = family
            #expect(replay.seed == family.seeds.first)
            #expect(replay.referenceChoice.procedure == .first && replay.referenceChoice.policy == .standard)
            #expect(replay.referenceChoice.resourceName == replay.resourceName)
            #expect(replay.reviewChoices == [.standard])
            #expect(replay.availableScenarios == TA.TransferTrial.scenarios)
            #expect(replay.deferralControllers.contains(.adapt) == (family != .coordination))
            #expect(replay.deferralControllers.contains(replay.deferralController))
            total += family.subjects.count * replay.availableSeeds.count * replay.availableScenarios.count * replay
                .deferralControllers.count
            replay.scenarioChoice = .gap
            #expect(replay.scenario == .up)
        }
        #expect(total == 1040)
        replay.deferralController = .adapt
        replay.family = .coordination
        #expect(replay.deferralController == .combined)
        replay.deferralController = .adapt
        #expect(throws: Replay.Failure.invalidSample) { try replay.run(.adapt) }
        replay.deferralController = .memory
        #expect(throws: Replay.Failure.invalidSample) { try replay.run(.join) }
        replay.policy = .fixed
        #expect(throws: Replay.Failure.invalidSample) { try replay.run(.bound) }
        replay.procedureChoice = .combined
        #expect(replay.family == .validation && replay.policy == .fixed)
        #expect(replay.deferralNote(for: .daily) == nil)
    }

    @Test("Only compiled parameters can enter the selected arm") func closedSelection() throws {
        var replay = Replay()
        replay.procedureChoice = .deferral
        #expect(try replay.deferralRule(for: .daily) == .daily)
        #expect(try replay.deferralRule(for: .bound) == .reachable)
        #expect(try replay.deferralRule(for: .firstOpportunity) == .firstOpportunity)
        #expect(throws: Replay.Failure.invalidSample) { try replay.deferralRule(for: .trio) }
        if let model = TA.DeferralScore.selected {
            #expect(try replay.deferralRule(for: .adapt) == .learned(model))
        } else {
            #expect(throws: Replay.Failure.invalidSample) { try replay.deferralRule(for: .adapt) }
        }
        replay.procedureChoice = .notice
        #expect(throws: Replay.Failure.invalidSample) { try replay.deferralRule(for: .bound) }
    }

    @Test("The display rejects a missing, duplicated or shifted offer even with the original glucose data")  func integrity() throws {
        let trial = TA.Trial(subject: TA.VirtualAdult.all[0], seed: 10992, scenario: .up, policy: .standard)
        for rule in [TA.DeferralRule.daily, .reachable, .firstOpportunity] {
            let loop = TA.DeferralLoop(controller: .combined, rule: rule)
            let run = try loop.simulate(trial.world)
            let schedule = TA.ReviewSchedule.deferral(rule, run.reviews)
            let data = try TA.Readout(samples: run.samples, appointments: schedule)
            let displayed = try data.inspections(.standard)
            #expect(displayed.count == 5 && schedule.deferralEvidence == run.reviews)
            #expect(displayed.map(\.scheduled) == run.reviews.map(\.decision.scheduled))
            #expect(displayed.map(\.changed) == run.reviews.map(\.changed))
            #expect(displayed.map(\.event.rawValue) == run.reviews.map(\.potential))
            #expect(displayed.allSatisfy { !$0.missed || $0.event == .up })
            #expect(displayed.filter(\.missed).count <= 1)
            if rule == .daily { #expect(displayed.allSatisfy { $0.invitation == .calendar }) }
            #expect(throws: Replay.Failure.invalidSample) { try data.inspections(.fixed) }

            var bad = run.reviews
            bad[2] = bad[1]
            let duplicate = try TA.Readout(samples: run.samples, appointments: .deferral(rule, bad))
            #expect(throws: Replay.Failure.invalidSample) { try duplicate.inspections(.standard) }
            let missing = TA.ReviewSchedule.deferral(rule, Array(run.reviews.dropLast()))
            #expect(throws: Replay.Failure.incomplete) { try missing.verifyDeferrals(cgm: data.cgm, edits: data.edits) }
            let late = TA.ReviewSchedule.deferral(rule, Array(run.reviews.reversed()))
            #expect(throws: Replay.Failure.invalidSample) { try late.verifyDeferrals(cgm: data.cgm, edits: data.edits) }
            bad = run.reviews
            bad[1] = TA.DeferralLoop.Evaluation(decision: bad[1].decision, potential: bad[1].potential, actual: "spurious")
            let changed = try TA.Readout(samples: run.samples, appointments: .deferral(rule, bad))
            #expect(throws: Replay.Failure.invalidSample) { try changed.inspections(.standard) }
        }
    }
}
