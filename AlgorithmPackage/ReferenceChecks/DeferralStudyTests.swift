import Testing
@testable import Trio

@Suite("TrioAdapt · Registered TA-14 matrix") struct DeferralStudyTests {
    typealias TA = TrioAdapt
    typealias Study = TA.DeferralStudy
    typealias Failure = TA.Metabolism.Failure

    @Test("The development generator accepts no arbitrary subjects, seeds, scenarios or reviews") func closed() throws {
        #expect(throws: Failure.self) { try Study(stage: .fit, subject: 3, seed: 11000) }
        #expect(throws: Failure.self) { try Study(stage: .fit, subject: 1, seed: 10999) }
        #expect(throws: Failure.self) { try Study(stage: .fit, subject: 901, seed: 11128) }
        #expect(throws: Failure.self) { try Study(stage: .select, subject: 2, seed: 11192) }
        #expect(throws: Failure.self) { try Study(stage: .select, subject: 2, seed: 11128, scenario: .up) }
        #expect(throws: Failure.self) { try Study(stage: .test, subject: 2, seed: 11288) }
        #expect(throws: Failure.self) { try Study(stage: .replication, subject: 301, seed: 9201) }
        #expect(throws: Failure.self) { try Study(stage: .replication, subject: 3, seed: 4101, scenario: .gap) }
        #expect(Study.Stage.fit.seeds?.count == 128)
        #expect(Study.Stage.select.seeds?.count == 64)
        #expect(Study.Stage.test.seeds?.count == 96)
        #expect(Study.Stage.test.needsChoice && Study.Stage.replication.needsChoice)
        if TA.DeferralScore.selected == nil {
            #expect(throws: Failure.self) { try Study(stage: .test, subject: 1, seed: 11192).run() }
            #expect(throws: Failure.self) { try Study(stage: .replication, subject: 3, seed: 4101, scenario: .up).run() }
        }
    }

    @Test("The registered order and phase are global, including the boundary between fit and selection") func order() throws {
        let start = try Study(stage: .fit, subject: 1, seed: 11000)
        #expect(start.initial == 0.85 && start.phase == 0 && start.scenario == .up)
        let end = try Study(stage: .fit, subject: 904, seed: 11127)
        #expect(end.scenario == .gap && end.initial == 1)
        #expect(end.phase == (43 * 5 + 103 * 127) % 288)
        let next = try Study(stage: .select, subject: 2, seed: 11128)
        #expect(next.initial == 1.15 && next.phase == (43 + 103 * 128) % 288)
        #expect(next.scenario == .up)
    }

    @Test("Each pilot runs six independent loops on one stimulus tape") func pairs() throws {
        for id in [1, 903] {
            let task = try Study(stage: .pilot, subject: id, seed: 10992)
            let result = try task.run()
            #expect(result.traces.count == 6)
            #expect(result.manifest.runs.map(\.controller) == ["adapt", "adapt", "combined", "combined", "memory", "memory"])
            #expect(result.manifest.runs.map(\.policy) == ["daily", "first", "daily", "first", "daily", "first"])
            #expect(result.manifest.profiles[3].scale == task.initial)
            let tape = result.traces[0].map(\.stimulus)
            for trace in result.traces {
                #expect(trace.count == TA.length)
                #expect(trace.map(\.stimulus) == tape)
            }
            for k in [0, 2, 4] {
                let before = TA.warmup + TA.day
                #expect(result.traces[k].prefix(before) == result.traces[k + 1].prefix(before))
            }
        }
    }
}
