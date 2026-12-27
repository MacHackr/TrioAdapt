import Testing
@testable import Trio

@Suite("TrioAdapt · Numerical initial condition checks") struct OffsetEvaluationTests {
    typealias TA = TrioAdapt

    @Test("Eight closed worlds record the same external task and independent consequences")  func distinct() throws {
        let example = try TA.OffsetTrial(
            profile: TA.Hovorka.Parameters.all[0], startMinute: 95,
            condition: .high, scenario: .stable, policy: .fixed
        )
        let option = try #require(TA.RegimeResponse(15))
        let all = try TA.OffsetEvaluation.evaluate(example, response: option)
        let expected = ["adapt", "ablation", "combined", "memory", "regime", "regimeMemory", "regimeZero", "regimeMemoryZero"]
        #expect(all.evidence.arms == expected)
        #expect(all.evidence.subject == 101)
        #expect(all.evidence.condition == 9302)
        #expect(all.evidence.tape == 9300)
        #expect(all.evidence.response == 15)
        #expect(all.evidence.profiles.count == 7)
        try #require(all.traces.count == 8)
        let original = all.traces[0]
        for trace in all.traces {
            let sameTape = trace.map(\.stimulus) == original.map(\.stimulus)
            #expect(sameTape)
            #expect(trace.count == TA.length)
            let noSettings = trace.allSatisfy { $0.review == .none }
            #expect(noSettings)
        }
        let actual = try TA.Coordination.memory.simulate(example.world())
        let unchanged = actual == all.traces[3]
        #expect(unchanged)
        let moves = all.traces[4].map(\.decision.factor)
        #expect(moves != all.traces[6].map(\.decision.factor))
    }
}
