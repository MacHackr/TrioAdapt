import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Model selection and chart semantics") struct PresentationTests {
    typealias TA = TrioAdapt

    @Test("The phone offers unique labels and switches model-specific settings atomically")  func selection() {
        let options = TA.Scenario.phoneChoices
        #expect(Set(options) == Set(TA.Scenario.allCases))
        #expect(Set(options.map(\.title)).count == options.count)
        #expect(options.filter(\.isGlobal).count == 13)
        #expect(options.filter(\.isTemporary).count == 4)
        var replay = TA.Replay(subject: 8, seed: 4103, scenario: .compression, policy: .standard)
        replay.family = .transfer
        #expect(replay == TA.Replay(subject: 101, seed: 8101, scenario: .up, policy: .standard))
        #expect(replay.resourceName == "TA03-101-8101")
        #expect(replay.family.scenarios.count == 5)
        #expect(!replay.family.scenarios.contains(.gap))
        replay.subject = 108
        replay.seed = 8102
        replay.scenario = .pulseDown
        replay.family = .transfer
        #expect(replay.startHour == 9)
        replay.family = .primary
        #expect(replay.subject == 3)
        #expect(replay.seed == 4101)
        #expect(replay.scenario == .pulseDown)
        #expect(replay.policy == .standard)
        #expect(replay.startHour == 0)
    }

    @Test("The transferred case has the same synthetic totals and timing in phone and study code")  func crossCheck() throws {
        let replay = TA.Replay(subject: 106, seed: 8102, scenario: .pulseDown)
        let a = try replay.run(.adapt)
        #expect(replay.startHour == 3)
        #expect(a.summary.inRange == 1720)
        #expect(a.summary.below70 == 3)
        #expect(a.summary.below54 == 0)
        #expect(a.summary.rescues == 0)
        #expect(a.responseMinutes(.pulseDown) == 900)
        #expect(a.returnMinutes(.pulseDown) == 780)
        let allDays = (0 ..< 6).map { TA.DisplayDay($0, startHour: replay.startHour).zones(a) }
        #expect(allDays.map(\.inRange).reduce(0, +) == a.summary.inRange)
        #expect(allDays.map(\.low).reduce(0, +) == a.summary.below70)
        #expect(allDays.map(\.veryLow).reduce(0, +) == a.summary.below54)
        #expect(throws: TA.Metabolism.Failure.self) { try TA.Replay(subject: 106, seed: 4101).run(.adapt) }
    }

    @Test("Cursor snapping, clamped days, local midnight and end of follow-up remain in bounds")  func cursor() {
        let first = TA.DisplayDay(Int.min, startHour: 21)
        #expect(first.start == 0)
        #expect(first.snapped(nil) == 720)
        #expect(first.clock(at: 0) == "21:00")
        #expect(first.clock(at: 180) == "00:00")
        #expect(first.clock(at: 1439) == "20:55")
        #expect(first.index(at: Int.min) == 0)
        #expect(first.index(at: 2) == 0)
        #expect(first.index(at: 3) == 1)
        let end = TA.DisplayDay(Int.max, startHour: 0)
        #expect(end.index(at: Int.max) == TA.Readout.count - 1)
        #expect(end.clock(at: Int.max) == "23:55")
    }

    @Test("Glucose lines split at outages, with no manufactured samples or double counting")  func gaps() throws {
        let report = try TA.Replay(subject: 3, seed: 4101, scenario: .gap).run(.ablation)
        let display = TA.DisplayDay(1, startHour: 0)
        let observed = display.points(report, main: true, factor: false)
        let factors = display.points(report, main: false, factor: true)
        let ids = (observed + factors).map(\.id)
        #expect(Set(ids).count == ids.count)
        #expect(Set(observed.map(\.segment)).count == 2)
        #expect(factors.count == 288)
        #expect(observed.count == 240)
        #expect(!observed.contains { (300 ..< 540).contains($0.minute) })
        #expect(display.zones(report).valid == 240)
        #expect(factors.allSatisfy { $0.value == 1 })
    }
}
