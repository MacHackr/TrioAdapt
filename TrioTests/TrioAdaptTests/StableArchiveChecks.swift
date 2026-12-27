#if SWIFT_PACKAGE && !DEBUG
    import Foundation
    import Testing
    @testable import Trio

    extension CohortArchiveTests {
        /// Check every displayed TA-25 aggregate and profile subset, including signs hidden by cancellation.
        func checkStable(_ group: Group, arm: String, plan: String, strict: Bool) throws {
            guard group.family == .primary || group.family == .transfer else {
                #expect(group.stableContrast(.tir, scenario: .up, policy: .fixed) == nil)
                return
            }
            try #require(arm == "adapt")
            let url = root.appendingPathComponent("Research/Results/TA25/\(plan)-cases.csv")
            if !strict, group.family != .primary, !FileManager.default.fileExists(atPath: url.path) { return }
            let content = try String(contentsOf: url, encoding: .utf8)
            try #require(!content.contains("\""))
            let lines = content.split(whereSeparator: \.isNewline)
            let header = try #require(lines.first)
            let fields = header.split(separator: ",", omittingEmptySubsequences: false).map(String.init)
            try #require(Set(fields).count == fields.count)
            typealias Values = (stable: Int, extra: Int, observed: Int)
            var cases = [String: [Key: Values]]()
            let names: [String: Measure] = ["target_min": .tir, "low70_min": .below70, "low54_min": .below54, "edits": .changes]
            for line in lines.dropFirst() {
                let values = line.split(separator: ",", omittingEmptySubsequences: false).map(String.init)
                guard fields.count == values.count else { throw Group.Failure.incomplete }
                let row = Dictionary(uniqueKeysWithValues: zip(fields, values))
                guard row["plan"] == plan else { throw Group.Failure.mismatched }
                guard row["day"] == "0", let name = row["metric"], let measure = names[name] else { continue }
                let subject = try #require(Int(row["subject"] ?? ""))
                let seed = try #require(UInt64(row["seed"] ?? ""))
                let scenario = try #require(TA.Scenario(rawValue: row["scenario"] ?? ""))
                let policy = try #require(TA.ReviewPolicy(rawValue: row["policy"] ?? ""))
                guard measure.applicable(to: scenario, policy: policy) else { continue }
                let key = Key(subject: subject, seed: seed, scenario: scenario, policy: policy)
                guard cases[name]?[key] == nil else { throw Group.Failure.mismatched }
                let a = try #require(Int(row["whole_stable"] ?? ""))
                let b = try #require(Int(row["whole_extra"] ?? ""))
                let c = try #require(Int(row["whole_observed"] ?? ""))
                cases[name, default: [:]][key] = (a, b, c)
            }
            var checked = 0
            let subjects: [Int?] = [nil] + group.family.subjects.map { Optional($0) }
            for (name, measure) in names {
                let table = try #require(cases[name])
                let width = measure.isTime ? 5 : 1
                for scenario in TA.TransferTrial.scenarios where scenario != .stable {
                    for policy in [TA.ReviewPolicy.fixed, .standard] where measure.applicable(to: scenario, policy: policy) {
                        for subject in subjects {
                            let selected = table.filter { key, _ in
                                key.scenario == scenario && key.policy == policy && (subject == nil || subject == key.subject)
                            }.values
                            let result = try #require(
                                group
                                    .stableContrast(measure, scenario: scenario, policy: policy, subject: subject)
                            )
                            #expect(result.cases == selected.count)
                            #expect(result.observed * width == selected.reduce(0) { $0 + $1.observed })
                            #expect(result.stable * width == selected.reduce(0) { $0 + $1.stable })
                            #expect(result.extra * width == selected.reduce(0) { $0 + $1.extra })
                            #expect(result.lower == selected.filter { $0.extra < 0 }.count)
                            #expect(result.equal == selected.filter { $0.extra == 0 }.count)
                            #expect(result.higher == selected.filter { $0.extra > 0 }.count)
                            checked += 1
                        }
                    }
                }
            }
            #expect(checked == 28 * subjects.count)
        }
    }
#endif
