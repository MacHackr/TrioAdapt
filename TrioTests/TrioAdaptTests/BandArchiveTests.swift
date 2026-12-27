#if SWIFT_PACKAGE && !DEBUG
    import Foundation
    import Testing
    @testable import Trio

    /// A complete, optimized SwiftPM comparison with TA-22. No repository path is linked into the app.
    @Suite("TrioAdapt · Recompute all delayed forecast displays") struct BandArchiveTests {
        typealias TA = TrioAdapt
        typealias Key = TA.Cohort.Key
        typealias Row = [String: String]
        typealias Table = [Key: [Row]]
        let root = CohortArchiveTests().root.appendingPathComponent("Research/Results/TA22")

        func cases(_ plan: String) -> [Key] {
            if plan == "primary" { return TA.Cohort.keys(.primary) }
            if plan == "transfer" { return TA.Cohort.keys(.transfer) }
            var result: [Key] = []
            for n in 3 ... 10 {
                for seed in [UInt64(5101), UInt64(5102)] {
                    for event in TA.Scenario.allCases where !TA.TransferTrial.scenarios.contains(event) {
                        result.append(Key(subject: n, seed: seed, scenario: event, policy: .fixed))
                    }
                }
            }
            return result
        }

        func load(_ file: String, _ arm: String, _ keys: [Key], width: Int = 1) throws -> Table {
            let text = try String(contentsOf: root.appendingPathComponent(file), encoding: .utf8)
            try #require(!text.contains("\""))
            let lines = text.split(whereSeparator: \.isNewline)
            let first = try #require(lines.first)
            let fields = first.split(separator: ",").map(String.init)
            try #require(Set(fields).count == fields.count)
            var records: Table = [:]
            for line in lines.dropFirst() {
                let values = line.split(separator: ",", omittingEmptySubsequences: false).map(String.init)
                guard fields.count == values.count else { throw TA.Cohort.Failure.incomplete }
                let row = Dictionary(uniqueKeysWithValues: zip(fields, values))
                guard row["arm"] == arm else { continue }
                let key = Key(
                    subject: try #require(Int(row["subject"] ?? "")), seed: try #require(UInt64(row["seed"] ?? "")),
                    scenario: try #require(TA.Scenario(rawValue: row["scenario"] ?? "")),
                    policy: try #require(TA.ReviewPolicy(rawValue: row["policy"] ?? ""))
                )
                records[key, default: []].append(row)
            }
            try #require(Set(keys) == Set(records.keys))
            try #require(records.values.allSatisfy { $0.count == width })
            return records
        }

        func check(_ view: TA.Readout, _ key: Key, _ row: Row) throws {
            let result = view.summary
            func value(_ name: String) throws -> Double {
                let x = try #require(Double(row[name] ?? ""))
                try #require(x.isFinite)
                return x
            }
            func minutes(_ field: String) throws -> Int? {
                if row[field] == "" { return nil }
                let x = try value(field) * 60
                try #require(abs(x - x.rounded()) < 1E-8)
                return Int(x.rounded())
            }
            let measured = try value("coverage") * Double(TA.Readout.count) / 100
            try #require(abs(measured - Double(result.measured)) < 1E-8)
            for (name, count) in [("tir", result.inRange), ("tbr70", result.below70), ("tbr54", result.below54)] {
                let expected = try value(name) * Double(result.measured) / 100
                try #require(abs(expected - Double(count)) < 1E-8)
            }
            let edits = try value("edits")
            let rescues = try value("rescues")
            try #require(edits == Double(result.changes) && rescues == Double(result.rescues))
            let response = try minutes("response_h")
            let recovery = try minutes("return_h")
            try #require(view.responseMinutes(key.scenario) == response)
            try #require(view.returnMinutes(key.scenario) == recovery)
            if let falseShift = row["false_shift"], !falseShift.isEmpty {
                try #require(falseShift == (view.falseShift ? "1" : "0"))
            }
        }

        func check(_ audit: TA.BandStudy.Report, _ totals: Row, _ cells: [Row]) throws {
            let f = audit.forecast
            let a = audit.choices
            let expected = [
                "total": f.total, "valid": f.valid, "warming": f.warming, "rejected": f.rejected,
                "segments": f.segments, "noSignal": a.noSignal, "protected": a.protected,
                "noProposal": a.noProposal, "shortHistory": a.shortHistory, "unordered": a.unordered,
                "smaller": a.smaller, "unchanged": a.unchanged, "larger": a.larger,
                "low": a.low, "pending": a.pending, "edges": a.edges
            ]
            for (name, x) in expected where String(x) != totals[name] { throw TA.Cohort.Failure.mismatched }
            try #require(f.cells.count == 4 && cells.count == 4)
            for (c, row) in zip(f.cells, cells) {
                try #require(row["event"] == (c.event ? "True" : "False"))
                let counts = [
                    "steps": c.steps, "issued": c.issued, "scored": c.scored, "dropped": c.dropped,
                    "pending": c.pending, "crossed": c.crossed, "below": c.below, "underMiddle": c.underMiddle,
                    "above": c.above, "fixedBelow": c.fixedBelow, "fixedUnderMiddle": c.fixedUnderMiddle,
                    "fixedAbove": c.fixedAbove, "maxAbsolute": c.maxAbsolute
                ]
                for (name, x) in counts where String(x) != row[name] { throw TA.Cohort.Failure.mismatched }
                let scores = [
                    "lowerLoss": c.lowerLoss, "middleLoss": c.middleLoss, "upperLoss": c.upperLoss,
                    "fixedLowerLoss": c.fixedLowerLoss, "fixedMiddleLoss": c.fixedMiddleLoss, "fixedUpperLoss": c.fixedUpperLoss
                ]
                for (name, x) in scores {
                    let wanted = try #require(Double(row[name] ?? ""))
                    try #require(abs(wanted - x) <= 1E-6)
                }
            }
        }

        @Test("All 1,472 closed-loop displays, including every simulated sensor interruption") func compare() throws {
            let strict = ProcessInfo.processInfo.environment["TRIOADAPT_COMPLETE_BANDS"] == "1"
            var count = 0
            for plan in ["primary", "transfer", "stress"] {
                let target = root.appendingPathComponent(plan + ".json")
                if !FileManager.default.fileExists(atPath: target.path) {
                    if strict { throw TA.Cohort.Failure.missingArchive }
                    print("\(plan) not yet released. No partial comparison.")
                    continue
                }
                let keys = cases(plan)
                let methods = ["onlineBand", "staticBand"]
                let outcomes = try methods.map { try load(plan + "-measurements.csv", $0, keys) }
                let reports = try methods.map { try load(plan + "-audit.csv", $0, keys) }
                let cells = try methods.map { try load(plan + "-cells.csv", $0, keys, width: 4) }
                for key in keys {
                    let pair = try TA.BandComparison(key.trial)
                    for i in methods.indices {
                        let outcome = try #require(outcomes[i][key]?.first)
                        let report = try #require(reports[i][key]?.first)
                        let strata = try #require(cells[i][key])
                        try check(i == 0 ? pair.learner : pair.fixed, key, outcome)
                        try check(i == 0 ? pair.learnedReport : pair.fixedReport, report, strata)
                        count += 1
                    }
                }
                print("\(plan) · \(keys.count * 2) complete delayed forecast loops confirmed")
            }
            if strict { try #require(count == 1472) }
        }
    }
#endif
