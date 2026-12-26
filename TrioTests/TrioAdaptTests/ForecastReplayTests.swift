import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Second-generation synthetic phone comparison") struct ForecastReplayTests {
    typealias TA = TrioAdapt

    @Test("Switching cohorts keeps the chosen method and respects five-minute clock offsets")  func cohort() throws {
        var replay = TA.Replay(scenario: .compression, method: .combined)
        replay.family = .validation
        #expect(replay == TA.Replay(subject: 201, seed: 9101, scenario: .up, method: .combined))
        #expect(replay.resourceName == "TA04-201-9101")
        #expect(replay.family.seeds == [9101])
        #expect(replay.startMinute == 65)
        for (index, subject) in replay.family.subjects.enumerated() {
            replay.subject = subject
            let trial = try TA.ForecastTrial(number: subject, seed: replay.seed, scenario: .up, policy: .fixed)
            #expect(replay.startMinute == trial.startMinute)
            #expect(replay.startMinute == [65, 255, 400, 565, 730, 940, 1055, 1360][index])
        }
        let day = TA.DisplayDay(4, startMinute: replay.startMinute)
        #expect(day.clock(at: 0) == "22:40")
        #expect(day.clock(at: 80) == "00:00")
        #expect(day.clock(at: 1440) == "22:35")
        #expect(day.clockLabel(at: 1440) == "22:40")
        replay.family = .primary
        #expect(replay.resourceName == "TA01-3-4101")
        #expect(replay.startMinute == 0)
    }

    @Test("The TA-05 archive cannot override the TA-04 primary reference or vice versa")  func selection() throws {
        var replay = TA.Replay(subject: 208, seed: 9101, scenario: .down, policy: .spaced, method: .combined)
        #expect(replay.resourceName == "TA05-208-9101")
        #expect(replay.referenceChoice.resourceName == replay.resourceName)
        #expect(replay.referenceChoice.method == nil)
        #expect(replay.predictiveArms == [.adapt, .ablation, .original, .daily])
        replay.dailyTrio = true
        #expect(replay.referenceChoice.resourceName == "TA04-208-9101")
        #expect(replay.referenceChoice.policy == .standard)
        #expect(replay.policy == .spaced)
        replay.policy = .fixed
        #expect(replay.referenceChoice.policy == .fixed)
        #expect(!replay.predictiveArms.contains(.daily))
        #expect(throws: TA.Replay.Failure.invalidSample) { try replay.run(.daily) }
        #expect(throws: TA.Metabolism.Failure.self) { try TA.Replay(subject: 201, seed: 4101).run(.adapt) }
    }

    @Test("Each component matches its archived TA-04 row, including event timing")  func components() throws {
        var replay = TA.Replay(subject: 201, seed: 9101, scenario: .pulseUp)
        for (option, count, hit, back) in [
            (TA.ForecastMode.reversible, 1722, 22, 10), (.calibrated, 1728, 12, 15), (.combined, 1728, 23, 9)
        ] {
            replay.method = option
            let result = try replay.run(.adapt)
            #expect(result.summary.inRange == count)
            #expect(result.responseMinutes(replay.scenario) == hit * 60)
            #expect(result.returnMinutes(replay.scenario) == back * 60)
        }
        #expect(try replay.run(.original).summary.inRange == 1724)
        #expect(try replay.run(.ablation).summary.inRange == 1687)
    }

    @Test("Reduced cadence runs a separate daily world and keeps adverse outcomes")  func reduced() async throws {
        let replay = TA.Replay(subject: 208, seed: 9101, scenario: .down, policy: .spaced, method: .combined)
        var reports = [TA.Arm: TA.Readout]()
        for try await update in replay.events() {
            if case let .result(arm, value, archived) = update {
                #expect(archived == (arm == .trio))
                reports[arm] = value
            }
        }
        let a = try #require(reports[.adapt])
        let daily = try #require(reports[.daily])
        #expect(a.summary.inRange == 1333)
        #expect(a.summary.below70 == 94)
        #expect(a.summary.below54 == 6)
        #expect(a.rescueCount == 10)
        #expect(a.edits.count == 1)
        #expect(a.edits.allSatisfy { $0 == 576 || $0 == 1152 })
        #expect(daily.summary.inRange == 1359)
        #expect(daily.summary.below70 == 76)
        #expect(daily.rescueCount == 8)
        #expect(daily.edits.count == 2)
        #expect(reports[.ablation]?.summary.inRange == 1209)
        #expect(reports[.original]?.summary.inRange == 1302)
        #expect(a.cgm.prefix(TA.day) == daily.cgm.prefix(TA.day))
    }
}
