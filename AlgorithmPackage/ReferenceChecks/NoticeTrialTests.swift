import Testing
@testable import Trio

@Suite("TrioAdapt · Closed review schedules") struct NoticeTrialTests {
    typealias TA = TrioAdapt

    @Test("The TA-09 command excludes development cases, uncontrolled variants and mismatched seeds") func boundaries() throws {
        for (number, seed, scenario, mode) in [
            (1, 9067, TA.Scenario.up, TA.Coordination.memory), (901, 9068, .down, .combined),
            (3, 4101, .reverse, .memory), (3, 4100, .up, .combined), (10, 4105, .stable, .combined),
            (101, 8103, .down, .combined), (301, 9101, .down, .memory), (201, 9201, .down, .memory),
            (303, 9201, .up, .current), (203, 9101, .down, .constant)
        ] {
            #expect(throws: TA.Metabolism.Failure.self) {
                try TA.NoticeTrial.run(controller: mode, subject: number, seed: UInt64(seed), scenario: scenario)
            }
        }
    }

    @Test("With too few calibration groups, both fitted directions require all unlocked appointments") func noCutoff() throws {
        #expect(TA.NoticeModel.selected.up.threshold == nil)
        #expect(TA.NoticeModel.selected.down.threshold == nil)
        for readings in [[Int?](repeating: 100, count: 216), [Int?](repeating: nil, count: 216)] {
            let open = try TA.NoticeInput(readings, locked: false)
            let closed = try TA.NoticeInput(readings, locked: true)
            #expect(try TA.NoticeModel.selected.invite(open))
            #expect(try !TA.NoticeModel.selected.invite(closed))
        }
    }

    @Test("Each schedule starts fresh, a pure lockout cannot change physiology and the late variant adds nothing")  func pilot() throws {
        let trial = try TA.ForecastTraining(number: 901, seed: 9069, scenario: .down, policy: .standard)
        guard case let .additional(world) = trial.world() else {
            Issue.record("The development profile should be a synthetic transfer world")
            return
        }
        let result = try TA.NoticeTrial.evaluate(world, controller: .memory, subject: 901, seed: 9069, scenario: .down)
        let daily = try TA.Coordination.memory.simulate(world)
        #expect(result.evidence.traces.map(\.plan) == ["daily", "unlocked", "spaced", "notice", "late"])
        #expect(result.samples.count == 5)
        let identical = daily == result.samples[0] && result.samples[1] == result.samples[3] && result.samples[3] == result
            .samples[4]
        #expect(identical)
        let sameState = zip(daily, result.samples[1]).allSatisfy {
            $0.step == $1.step && $0.sensor == $1.sensor && $0.plasma == $1.plasma &&
                $0.decision == $1.decision && $0.receipt == $1.receipt && $0.scale == $1.scale
        }
        #expect(sameState)
        let requested = result.evidence.traces.map { $0.reviews.filter(\.scheduled).count }
        #expect(requested[0] == 5 && requested[2] == 2)
        #expect(requested[1] == requested[3] && requested[3] == requested[4])
        #expect(!result.evidence.traces[4].reviews.contains { $0.invitation == .short })
    }
}
