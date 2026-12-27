#if SWIFT_PACKAGE && !DEBUG
    import Foundation
    import Testing
    @testable import Trio

    extension CohortArchiveTests {
        func checkRules(_ group: Group, arm: String, plan: String, strict: Bool) throws {
            let url = root.appendingPathComponent("Research/Results/TA23/\(plan)-trio-groups.csv")
            if !strict, group.family != .primary, !FileManager.default.fileExists(atPath: url.path) { return }
            let grids = try #require(group.rules)
            var seen = Set<String>()
            let labels = group.family == .offset ? ["offset-low", "offset-high"] : [plan]
            try #require(labels.count == grids.count)
            var expected = [String: TA.ReviewSensitivity.Record]()
            for (name, grid) in zip(labels, grids) {
                try #require(grid.records.count == 81)
                for record in grid.records {
                    let identifier = name + " " + record.rule.code
                    guard expected[identifier] == nil else { throw Group.Failure.mismatched }
                    expected[identifier] = record
                }
            }

            func rows(_ file: URL) throws -> [[String: String]] {
                let content = try String(contentsOf: file, encoding: .utf8)
                try #require(!content.contains("\""))
                let lines = content.split(whereSeparator: \.isNewline)
                let header = try #require(lines.first)
                let fields = header.split(separator: ",", omittingEmptySubsequences: false).map(String.init)
                guard !fields.contains(""), Set(fields).count == fields.count else { throw Group.Failure.mismatched }
                return try lines.dropFirst().map { row in
                    let values = row.split(separator: ",", omittingEmptySubsequences: false).map(String.init)
                    guard fields.count == values.count else { throw Group.Failure.incomplete }
                    let data = Dictionary(uniqueKeysWithValues: zip(fields, values))
                    guard data["arm"] == arm, data["reference"] == "trio" else { throw Group.Failure.mismatched }
                    return data
                }
            }

            let cases = root.appendingPathComponent("Research/Results/TA23/\(plan)-trio-cases.csv")
            var examples = [String: [String: String]]()
            for data in try rows(cases) where data["left_first_change"] != "0" || data["right_first_change"] != "0" {
                let name = (data["group"] ?? "") + " " + (data["rule"] ?? "")
                let key = name + " " + (data["scenario"] ?? "")
                if examples[key] == nil { examples[key] = data }
            }

            for data in try rows(url) {
                let name = (data["group"] ?? "") + " " + (data["rule"] ?? "")
                let record = try #require(expected[name])
                let scenario = try #require(TA.Scenario(rawValue: data["scenario"] ?? ""))
                let value = try #require(record.results[scenario])
                let key = name + " " + scenario.rawValue
                guard seen.insert(key).inserted, data["result"] == value.verdict.rawValue else {
                    throw Group.Failure.mismatched
                }
                if let example = value.example {
                    guard let row = examples.removeValue(forKey: key), example.key.policy == .standard,
                          example.key.scenario == scenario, String(example.key.subject) == row["subject"],
                          String(example.key.seed) == row["seed"]
                    else { throw Group.Failure.mismatched }
                    for (prefix, bound) in [("left_", example.learned), ("right_", example.original)] {
                        let evidence = row[prefix + "complete"] == "1" ? 6 : row[prefix + "actions"]?.count
                        guard bound.observedDays == evidence, String(bound.firstChange) == row[prefix + "first_change"],
                              String(bound.lower) == row[prefix + "lower"], String(bound.upper) == row[prefix + "upper"]
                        else { throw Group.Failure.mismatched }
                    }
                }
                let fields = [
                    "shifts": record.rule.shifts, "n": value.pairs,
                    "left_lower": value.learned.lower, "left_upper": value.learned.upper,
                    "left_complete": value.learned.complete, "left_changed": value.learned.changed,
                    "left_count_exact": value.learned.exact, "right_lower": value.original.lower,
                    "right_upper": value.original.upper, "right_complete": value.original.complete,
                    "right_changed": value.original.changed, "right_count_exact": value.original.exact,
                    "both_complete": value.bothComplete, "lower": value.lower, "upper": value.upper
                ]
                for (field, number) in fields where Int(data[field] ?? "") != number {
                    Issue.record("TA-23 mismatch at \(key) for \(field)")
                    return
                }
            }
            #expect(seen.count == expected.count * 5)
            #expect(examples.isEmpty)

            let joint = root.appendingPathComponent("Research/Results/TA23/\(plan)-trio-joint.csv")
            for data in try rows(joint) {
                let name = (data["group"] ?? "") + " " + (data["rule"] ?? "")
                guard let record = expected.removeValue(forKey: name) else { throw Group.Failure.mismatched }
                guard data["result"] == record.joint.rawValue else { throw Group.Failure.mismatched }
            }
            #expect(expected.isEmpty)
        }
    }
#endif
