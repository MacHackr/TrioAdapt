import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Integrated virtual procedures") struct ExperimentTests {
    typealias TA = TrioAdapt
    typealias Replay = TA.Replay

    @Test("Switching procedures keeps the selected cohort, clock and protocol compatible") func controls() throws {
        var replay = Replay(policy: .spaced, method: .combined, dailyTrio: true)
        replay.procedureChoice = .memory
        #expect(replay.studyName == "TA‑07")
        #expect(replay.family == .coordination)
        #expect(replay.subject == 301 && replay.seed == 9201)
        #expect(replay.startMinute == 35)
        #expect(replay.policy == .fixed && !replay.dailyTrio)
        #expect(replay.preferredComparator == .combined)
        #expect(replay.comparators == [.trio, .combined, .constant, .current])
        #expect(replay.referenceChoice.resourceName == "TA07-301-9201")
        #expect(replay.family.revision.count == 40)
        #expect(throws: Replay.Failure.invalidSample) { try replay.run(.join) }
        replay.subject = 308
        #expect(replay.startMinute == 1315)
        replay.policy = .standard
        replay.procedureChoice = .gaps
        #expect(replay.family == .validation && replay.seed == 9101)
        #expect(replay.policy == .standard)
        replay.family = .coordination
        #expect(replay.family == .validation)
        replay.family = .transfer
        #expect(replay.policy == .fixed)
        #expect(replay.preferredComparator == .restart)
        #expect(replay.comparators == [.trio, .restart, .whole, .join])
        #expect(throws: Replay.Failure.invalidSample) { try replay.run(.constant) }
        replay.family = .primary
        replay.scenarioChoice = .gap
        #expect(replay.scenario == .up)
        #expect(replay.availableScenarios == TA.TransferTrial.scenarios)
        replay.procedureChoice = .first
        replay.scenarioChoice = .bias
        #expect(replay.seed == 5101)
        replay.procedureChoice = .gaps
        #expect(replay.seed == 4101 && replay.scenario == .up)
        for pattern in TA.GapSchedule.allCases {
            replay.gapPattern = pattern
            #expect(replay.referenceChoice == replay)
            #expect(throws: Replay.Failure.invalidSample) { try replay.referenceChoice.readPack(Data()) }
        }
        let labels = TA.GapSchedule.allCases.map(\.title)
        #expect(Set(labels).count == 13)
    }

    @Test("The rendered 308 / 9201 histories match the four independent TA-07 release runs") func meal() async throws {
        var replay = Replay(scenario: .down, policy: .standard)
        replay.procedureChoice = .memory
        replay.subject = 308
        var results: [TA.Arm: TA.Readout.Summary] = [:]
        for try await event in replay.events() {
            if case let .result(arm, output, archived) = event, !archived {
                #expect(results[arm] == nil)
                results[arm] = output.summary
                #expect(try output.inspections(.standard).filter(\.changed).count == 2)
            }
        }
        #expect(results.count == 4)
        let expected: [(TA.Arm, Int, Int, Int, Int)] = [
            (.adapt, 1204, 76, 5, 10), (.combined, 1188, 85, 7, 10),
            (.constant, 1192, 72, 5, 10), (.current, 1164, 92, 7, 12)
        ]
        for (arm, target, low, very, rescues) in expected {
            let item = try #require(results[arm])
            #expect(item.measured == 1728)
            #expect(item.inRange == target)
            #expect(item.below70 == low)
            #expect(item.below54 == very)
            #expect(item.rescues == rescues)
            #expect(item.changes == 2)
        }
    }

    @Test("Every arm uses the exact same 36 holes and all four response times match TA-08") func gaps() async throws {
        var replay = Replay()
        replay.procedureChoice = .gaps
        var seen: [TA.Arm] = []
        let expected: [TA.Arm: (Int, Int?)] = [
            .adapt: (1690, 1440), .restart: (1671, nil), .join: (1689, 1400), .whole: (1688, 1620)
        ]
        for try await event in replay.events() {
            if case let .result(arm, report, archived) = event {
                seen.append(arm)
                #expect(!archived)
                let (count, time) = try #require(expected[arm])
                let missing = report.cgm.indices.filter { report.cgm[$0] == nil }
                let match = missing == (0 ..< 1728).filter { (25 ... 27).contains($0 % 144) }
                #expect(match)
                #expect(report.summary.measured == 1692)
                #expect(report.summary.inRange == count)
                #expect(report.responseMinutes(.up) == time)
            }
        }
        #expect(seen == replay.predictiveArms)
    }

    @Test("A previous procedure cannot supply a control to a new one") @MainActor func reset() async throws {
        let model = TrioAdaptComparison()
        var replay = Replay()
        replay.procedureChoice = .memory
        model.prepare(replay)
        let deadline = ContinuousClock.now.advanced(by: .seconds(90))
        while model.working != nil, ContinuousClock.now < deadline {
            try await Task.sleep(for: .milliseconds(50))
        }
        #expect(model.prepared)
        #expect(model.result(.current) != nil)
        #expect(model.result(.combined) != nil)
        #expect(model.fixed == nil)
        replay.procedureChoice = .gaps
        model.prepare(replay)
        #expect(model.result(.current) == nil)
        #expect(model.result(.combined) == nil)
        #expect(model.reference == nil)
        model.stop()
    }
}
