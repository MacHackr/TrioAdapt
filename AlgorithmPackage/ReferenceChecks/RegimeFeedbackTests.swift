import Testing
@testable import Trio

@Suite("TrioAdapt · Closed feedback design") struct RegimeFeedbackTests {
    typealias TA = TrioAdapt
    typealias Program = TA.RegimeFeedback

    @Test("The development scan excludes both passive and feedback evaluation groups")  func boundaries() throws {
        for seed in [UInt64(10000), 10448, 10575, 10640, 10704] {
            #expect(throws: TA.Metabolism.Failure.invalidInput) { try Program.run(subject: 1, seed: seed) }
        }
        let fixed = try Program.Variant("control", -1)
        #expect(throws: TA.Metabolism.Failure.invalidInput) {
            try Program.run(subject: 3, seed: 9992, single: fixed)
        }
        #expect(throws: TA.Metabolism.Failure.invalidInput) { try Program.Variant("control", 0) }
        #expect(throws: TA.Metabolism.Failure.invalidInput) { try Program.Variant("joint", 36) }
        #expect(throws: TA.Metabolism.Failure.invalidInput) {
            try Program.run(subject: 1, seed: 10576, single: Program.Variant("long", 0))
        }
    }

    @Test("The fixed control is identical to the previously captured historical policy")  func original() throws {
        let control = try Program.Variant("control", -1)
        let combined = try Program.run(subject: 901, seed: 9996, single: control)
        let memory = try Program.run(subject: 902, seed: 9993, single: control)
        let (a, first) = try TA.RegimeCapture.run(subject: 901, seed: 9996)
        let (b, other) = try TA.RegimeCapture.run(subject: 902, seed: 9993)
        #expect(a.design.history == "combined")
        #expect(b.design.history == "memory")
        let sameEarlier = combined.traces[0] == first
        let sameLater = memory.traces[2] == other
        #expect(sameEarlier && sameLater)
    }

    @Test("All worlds see identical external stimuli through the full eight days")  func independence() throws {
        let variant = try Program.Variant("joint", 15)
        let group = try Program.run(subject: 2, seed: 9995, single: variant)
        let evidence = group.evidence
        try #require(group.traces.count == 4 && evidence.rows.count == 4)
        #expect(evidence.profiles.count == 7)
        #expect(evidence.rows.map(\.meal) == ["common", "common", "memory", "memory"])
        #expect(evidence.rows.map(\.review) == ["fixed", "standard", "fixed", "standard"])
        for idx in 0 ..< 4 {
            let samples = group.traces[idx]
            let sameTape = samples.map(\.stimulus) == group.traces[0].map(\.stimulus)
            let sameTruth = samples.map(\.truth) == group.traces[0].map(\.truth)
            #expect(sameTape && sameTruth)
            let count = samples[Program.start...].filter { $0.sensor != nil }.count
            #expect(count == evidence.rows[idx].observed)
            if idx.isMultiple(of: 2) {
                let unchanged = samples.allSatisfy { $0.review == .none }
                #expect(unchanged)
            } else {
                let prefix = samples.prefix(3 * TA.day) == group.traces[idx - 1].prefix(3 * TA.day)
                #expect(prefix)
            }
        }
    }
}
