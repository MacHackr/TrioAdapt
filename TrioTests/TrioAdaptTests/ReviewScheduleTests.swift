import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Integrated timing schedules") struct ReviewScheduleTests {
    typealias TA = TrioAdapt
    typealias Replay = TA.Replay

    @Test("The review study uses the daily reference in all four cohorts and isolates unrelated selectors") func selection() throws {
        var replay = Replay(policy: .spaced, method: .combined, dailyTrio: true)
        replay.procedureChoice = .notice
        #expect(replay.studyName == "TA‑09b")
        #expect(replay.family == .coordination && replay.seed == 9201)
        #expect(replay.policy == .standard && !replay.dailyTrio)
        #expect(replay.noticeController == .memory && replay.preferredComparator == .daily)
        #expect(replay.comparators == [.trio, .daily, .bound, .unlocked, .noticeOnly, .late, .spacedControl])
        let labels = replay.comparators.map { replay.title(for: $0) }
        #expect(Set(labels).count == labels.count)
        #expect(replay.families == [.primary, .transfer, .validation, .coordination])
        for family in replay.families {
            replay.family = family
            #expect(replay.family == family && replay.seed == family.seeds.first)
            #expect(replay.referenceChoice.procedure == .first && replay.referenceChoice.policy == .standard)
            #expect(replay.referenceChoice.resourceName == replay.resourceName)
            #expect(replay.reviewChoices == [.standard])
            replay.scenarioChoice = .gap
            #expect(replay.scenario == .up)
        }
        replay.noticeController = .constant
        #expect(throws: Replay.Failure.invalidSample) { try replay.run(.adapt) }
        replay.noticeController = .combined
        #expect(throws: Replay.Failure.invalidSample) { try replay.run(.current) }
        replay.policy = .fixed
        #expect(throws: Replay.Failure.invalidSample) { try replay.run(.adapt) }
        replay.procedureChoice = .gaps
        #expect(replay.family == .validation && replay.policy == .fixed)
        #expect(throws: Replay.Failure.invalidSample) { try replay.run(.bound) }
        replay.procedureChoice = .first
        replay.family = .primary
        replay.scenarioChoice = .bias
        replay.procedureChoice = .notice
        #expect(replay.scenario == .up && replay.policy == .standard)
    }

    @Test("All seven integrated schedules reproduce the audited timing and glucose results of 308 / 9201") func history() async throws {
        var replay = Replay(scenario: .down)
        replay.procedureChoice = .notice
        replay.subject = 308
        var results: [TA.Arm: TA.Readout] = [:]
        for try await event in replay.events() {
            if case let .result(arm, output, archived) = event, !archived {
                #expect(results[arm] == nil)
                results[arm] = output
            }
        }
        #expect(results.count == 7)
        let daily = try #require(results[.daily])
        for (arm, outcome) in results {
            #expect(outcome.appointments != nil)
            let checks = try outcome.inspections(.standard)
            #expect(checks.count == 5 && checks.allSatisfy { $0.timingLabel != nil })
            if arm == .spacedControl {
                #expect(checks.filter(\.scheduled).map(\.hour) == [48, 96])
                #expect(checks.filter(\.missed).map(\.hour) == [120])
                #expect(outcome.edits == [2 * TA.day])
                continue
            }
            let equal = outcome.cgm == daily.cgm && outcome.factors == daily.factors
            #expect(equal)
            #expect(outcome.summary.inRange == 1204 && outcome.summary.below70 == 76 && outcome.summary.below54 == 5)
            #expect(outcome.edits == [2 * TA.day, 5 * TA.day])
            #expect(checks.map(\.event) == [.stable, .up, .blocked, .stable, .down])
            #expect(checks.filter(\.scheduled).count == (arm == .daily ? 5 : arm == .bound ? 2 : 4))
            #expect(checks.filter(\.locked).map(\.hour) == [72])
            if arm == .bound {
                #expect(checks.filter { $0.invitation == .short }.map(\.hour) == [48, 120])
            } else if arm == .adapt {
                #expect(checks.filter { $0.invitation == .advance }.map(\.hour) == [24, 48, 96, 120])
            }
            #expect(throws: Replay.Failure.invalidSample) { try outcome.inspections(.fixed) }
        }
        replay.noticeController = .combined
        let separate = try replay.run(.adapt)
        #expect(separate.summary.inRange == 1188)
        #expect(separate.edits == [3 * TA.day, 5 * TA.day])
        #expect(try separate.inspections(.standard).filter(\.locked).map(\.hour) == [96])
    }

    @Test("A saved reference cannot inject invitations and the display checks every prefix anew") func isolated() throws {
        let cgm = Array(repeating: 110, count: TA.Readout.count)
        let record: [String: Any] = [
            "cgm": cgm, "factors": Array(repeating: 1.0, count: TA.Readout.count), "preFactor": 1.0,
            "edits": [Int](), "rescueCount": 0, "appointments": ["locked": true, "offered": 0]
        ]
        let readout = try JSONDecoder().decode(TA.Readout.self, from: JSONSerialization.data(withJSONObject: record))
        #expect(readout.appointments == nil)
        #expect(try readout.inspections(.standard).filter(\.scheduled).count == 5)
        let known = [Int?](repeating: 110, count: TA.day)
        let plan = try TA.ReviewTiming.bound.plan(number: 1, prefix: [], locked: false)
        let decision = try plan.close(prefix: Array(known.prefix(TA.day - 2)))
        let event = TA.ReviewTiming.Evaluation(decision: decision, potential: "stable", actual: "none")
        let log = TA.ReviewSchedule.timed(.bound, Array(repeating: event, count: 5))
        #expect(try log.verify(day: 1, tape: known[...], locked: false, potential: .stable) == .omitted)
        #expect(throws: Replay.Failure.invalidSample) {
            try log.verify(day: 2, tape: known[...], locked: false, potential: .stable)
        }
        var modified = known
        modified[0] = 39
        #expect(throws: Replay.Failure.invalidSample) {
            try log.verify(day: 1, tape: modified[...], locked: false, potential: .stable)
        }
    }
}
