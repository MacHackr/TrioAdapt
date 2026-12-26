import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Displayed synthetic review histories") struct ReviewDisplayTests {
    typealias TA = TrioAdapt

    @Test("The phone offers only the planned schedule and seed combinations")  func selection() {
        var replay = TA.Replay(policy: .spaced, method: .combined)
        #expect(replay.comparators == [.trio, .ablation, .original, .daily])
        #expect(replay.policy(for: .daily) == .standard)
        replay.dailyTrio = true
        #expect(replay.policy(for: .trio) == .standard)
        #expect(replay.policy(for: .original) == .spaced)
        replay.scenarioChoice = .gap
        #expect(replay.isStress)
        #expect(replay.seed == 5101)
        #expect(replay.reviewChoices == [.fixed])
        #expect(replay.policy == .fixed)
        replay.seed = 5102
        replay.scenarioChoice = .unannounced
        #expect(replay.seed == 5102)
        replay.scenarioChoice = .stable
        #expect(replay.seed == 4101)
        replay.policy = .spaced
        replay.methodChoice = .calibrated
        #expect(replay.policy == .fixed)
        #expect(!replay.reviewChoices.contains(.spaced))
        replay.family = .validation
        replay.scenarioChoice = .gap
        #expect(replay.scenario == .stable)
        #expect(replay.availableSeeds == [9101])
    }

    @Test("The history reconstructed in Swift matches each separate TA-05 event from the Python audit")  func missed() throws {
        let replay = TA.Replay(subject: 208, seed: 9101, scenario: .down, policy: .spaced, method: .combined)
        let result = try replay.run(.adapt)
        let schedule = try result.inspections(.spaced)
        #expect(schedule.map(\.hour) == [24, 48, 72, 96, 120])
        #expect(schedule.map(\.scheduled) == [false, true, false, true, false])
        #expect(schedule.map(\.event) == [.down, .down, .blocked, .stable, .down])
        #expect(schedule.filter(\.changed).map(\.hour) == [48])
        #expect(schedule.filter(\.missed).map(\.hour) == [24, 120])
        #expect(try schedule == result.inspections(.spaced))
        #expect(throws: TA.Replay.Failure.invalidSample) { try result.inspections(.fixed) }
        #expect(throws: TA.Replay.Failure.invalidSample) { try result.inspections(.standard) }
        let daily = try replay.run(.daily)
        let other = try daily.inspections(.standard)
        #expect(other.filter(\.changed).map(\.hour) == [24, 120])
        #expect(other.filter(\.scheduled).count == 5)
    }
}
