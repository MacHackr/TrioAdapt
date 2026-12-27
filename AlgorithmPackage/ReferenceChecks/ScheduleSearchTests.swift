import Testing
@testable import Trio

@Suite("TrioAdapt · Retrospective scheduling bounds") struct ScheduleSearchTests {
    typealias TA = TrioAdapt
    typealias Search = TrioAdapt.ScheduleSearch

    @Test("The most fragmented possible rule still covers all 32 masks once") func classes() throws {
        var seen = Set<Int>()
        var count = 0
        for e in Search.masks where (e & (e << 1)) == 0 {
            let path = try Search.Path(offered: e, possible: 31 & ~(e << 1), executed: e)
            #expect(seen.isDisjoint(with: path.members))
            seen.formUnion(path.members)
            count += 1
        }
        #expect(count == 13)
        #expect(seen == Set(Search.masks))
        #expect(throws: TA.Metabolism.Failure.invalidInput) { try Search.Path(offered: 1, possible: 3, executed: 1) }
        #expect(throws: TA.Metabolism.Failure.invalidInput) { try Search.Path(offered: 32, possible: 1, executed: 0) }
    }

    @Test("Fixed, daily and alternate-day trajectories match the previous closed-loop implementation")  func endpoints() throws {
        let response = try #require(TA.RegimeResponse(1))
        let person = TA.VirtualAdult.all[2]
        let example = TA.Trial(subject: person, seed: 4101, scenario: .down, policy: .standard)
        for (mask, rule) in [(0, TA.ReviewPolicy.fixed), (31, .standard), (10, .spaced)] {
            let reference = TA.Trial(subject: person, seed: 4101, scenario: .down, policy: rule)
            let direct = try TA.Coordination.combined.simulate(reference.world)
            let selected = try Search.Arm.combined.trial(example.world, response: response, mask: mask)
            let agrees = selected == direct
            #expect(agrees)
            let path = try Search.Path(mask, selected)
            #expect(path.members.contains(mask))
            #expect(path.executed.nonzeroBitCount <= 3)
        }
        #expect(throws: TA.Metabolism.Failure.invalidInput) {
            try Search.Arm.adapt.trial(example.world, response: response, mask: -1)
        }
    }

    @Test("The mask cannot substitute for a different review rule") func rejected() throws {
        let response = try #require(TA.RegimeResponse(1))
        let trial = TA.Trial(subject: TA.VirtualAdult.all[2], seed: 4101, scenario: .up, policy: .fixed)
        #expect(throws: TA.Metabolism.Failure.invalidInput) {
            try Search.evaluate(trial.world, .regimeMemory, response: response, exhaustive: false)
        }
    }
}
