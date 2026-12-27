import Testing
@testable import Trio

@Suite("TrioAdapt · Previous benchmark matrix") struct RegimeEvaluationTests {
    typealias TA = TrioAdapt
    typealias Task = TA.RegimeEvaluation

    @Test("All seven groups contain only their fixed historical settings") func matrix() throws {
        let options = ["nominal", "quest", "noRescue"]
        var counts: [String: Int] = [:]
        var controls = 0
        let examples: [(Int, [UInt64])] = [
            (3, [4101, 4102, 4103, 4104, 5101, 5102, 6101, 6102, 7101, 7102]),
            (101, [8101, 8102]), (201, [9101]), (301, [9201])
        ]
        for (start, seeds) in examples {
            for id in start ..< (start + 8) {
                for seed in seeds {
                    for condition in TA.Scenario.allCases {
                        for policy in TA.ReviewPolicy.allCases {
                            for option in options {
                                guard let task = try? Task(
                                    subject: id, seed: seed, scenario: condition, policy: policy, option: option
                                ) else { continue }
                                counts[task.plan.rawValue, default: 0] += 1
                                controls += task.earlierMemory ? 2 : 1
                            }
                        }
                    }
                }
            }
        }
        let expected = [
            "primary": 320,
            "transfer": 160,
            "validation": 80,
            "coordination": 80,
            "stress": 256,
            "settings": 64,
            "model": 96
        ]
        #expect(counts == expected)
        #expect(controls == 1952)
    }

    @Test("Training cases, mismatched seeds and extra options are never comparisons") func boundaries() {
        for (id, seed) in [(1, 4101), (2, 4101), (3, 10588), (101, 9101), (201, 4101), (301, 8102), (901, 9101)] {
            #expect(throws: TA.Metabolism.Failure.invalidInput) {
                try Task(subject: id, seed: UInt64(seed), scenario: .up, policy: .fixed, option: "nominal")
            }
        }
        #expect(throws: TA.Metabolism.Failure.invalidInput) {
            try Task(subject: 3, seed: 4101, scenario: .up, policy: .fixed, option: "development")
        }
        #expect(throws: TA.Metabolism.Failure.invalidInput) {
            try Task(subject: 301, seed: 9201, scenario: .up, policy: .spaced, option: "nominal")
        }
    }
}
