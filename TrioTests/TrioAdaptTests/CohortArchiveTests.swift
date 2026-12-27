#if SWIFT_PACKAGE && !DEBUG
    import Foundation
    import Testing
    @testable import Trio

    /// A slower, independent end-to-end check. Only optimized package tests have access to
    /// research CSV files. The phone loads the Trio projections and computes its other arm locally.
    @Suite("TrioAdapt · Release group reproduction") struct CohortArchiveTests {
        typealias TA = TrioAdapt
        typealias Group = TA.Cohort
        typealias Key = Group.Key
        typealias Family = TA.Replay.Family
        typealias Measure = Group.Measure
        typealias Table = [Key: [String: String]]

        let root = URL(fileURLWithPath: #filePath).resolvingSymlinksInPath()
            .deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent()

        func load(_ file: String, family: Family, arm: String) throws -> Table {
            // These fixed, machine-written source tables contain no quoted or multi-line fields.
            let data = try String(contentsOf: root.appendingPathComponent("Research/Results/" + file), encoding: .utf8)
            try #require(!data.contains("\""))
            let rows = data.split(whereSeparator: \.isNewline)
            let first = try #require(rows.first)
            let fields = first.split(separator: ",", omittingEmptySubsequences: false).map(String.init)
            guard !fields.contains(""), Set(fields).count == fields.count else { throw Group.Failure.mismatched }
            var records: Table = [:]
            for row in rows.dropFirst() {
                let values = row.split(separator: ",", omittingEmptySubsequences: false).map(String.init)
                guard fields.count == values.count else { throw Group.Failure.incomplete }
                let columns = Dictionary(uniqueKeysWithValues: zip(fields, values))
                guard columns["arm"] == arm, let seed = UInt64(columns["seed"] ?? ""), family.seeds.contains(seed) else {
                    continue
                }
                let key = Key(
                    subject: try #require(Int(columns["subject"] ?? "")), seed: seed,
                    scenario: try #require(TA.Scenario(rawValue: columns["scenario"] ?? "")),
                    policy: try #require(TA.ReviewPolicy(rawValue: columns["policy"] ?? ""))
                )
                guard records[key] == nil else { throw Group.Failure.mismatched }
                records[key] = columns
            }
            try #require(Set(records.keys) == Set(Group.keys(family)))
            return records
        }

        /// Reconcile both sides, the paired intersections and the separated timing effect
        /// for each candidate, scenario and lead time. No precomputed offers ship in the app.
        func deadlines(_ group: Group, arm: String, plan: String, strict: Bool) throws {
            let path = "Research/Results/TA18/Analysis/\(plan)-trio-comparisons.csv"
            let url = root.appendingPathComponent(path)
            if !strict, group.family != .primary, !FileManager.default.fileExists(atPath: url.path) { return }
            let data = try String(contentsOf: url, encoding: .utf8)
            try #require(!data.contains("\""))
            let rows = data.split(whereSeparator: \.isNewline)
            let first = try #require(rows.first)
            let fields = first.split(separator: ",", omittingEmptySubsequences: false).map(String.init)
            guard !fields.contains(""), Set(fields).count == fields.count else { throw Group.Failure.mismatched }
            var seen = Set<String>()
            for row in rows.dropFirst() {
                let values = row.split(separator: ",", omittingEmptySubsequences: false).map(String.init)
                guard fields.count == values.count else { throw Group.Failure.incomplete }
                let columns = Dictionary(uniqueKeysWithValues: zip(fields, values))
                guard columns["condition"] == plan, columns["arm"] == arm, columns["against"] == "trio" else { continue }
                let label = try #require(columns["scenario"])
                let scenario = TA.Scenario(rawValue: label)
                guard label == "all" || scenario.map(TA.TransferTrial.scenarios.contains) == true
                else { throw Group.Failure.mismatched }
                let minutes = try #require(Int(columns["lead"] ?? ""))
                let lead = try #require(TA.ReviewCertainty.Lead(rawValue: minutes))
                let entry = try #require(group.deadline(lead, scenario: scenario))
                guard seen.insert("\(label) \(minutes)").inserted else { throw Group.Failure.mismatched }
                let counts = [
                    "cases": entry.cases, "daily": entry.daily, "reference": entry.referenceOffers, "candidate": entry.offers,
                    "timingDelta": entry.timingDelta, "sameRuleDelta": entry.sameRuleDelta,
                    "fewer": entry.fewer, "same": entry.same, "more": entry.more,
                    "edits": entry.edits, "referenceEdits": entry.referenceEdits,
                    "both": entry.both, "withCGM": entry.withCGM
                ]
                for (field, value) in counts where Double(columns[field] ?? "") != Double(value) {
                    Issue.record("TA-18 mismatch at \(plan) \(label) \(minutes) minutes for \(field)")
                    return
                }
            }
            let labels = TA.TransferTrial.scenarios.map(\.rawValue) + ["all"]
            let required = Set(labels.flatMap { label in TA.ReviewCertainty.Lead.allCases.map { "\(label) \($0.rawValue)" } })
            #expect(required.count == 54)
            #expect(seen == required)
        }

        func checkOverlap(_ group: Group, arm: String, plan: String, strict: Bool) throws {
            let path = "Research/Results/TA15/Analysis/\(plan)-trio-directions.csv"
            let url = root.appendingPathComponent(path)
            if !strict, group.family != .primary, !FileManager.default.fileExists(atPath: url.path) { return }
            let data = try String(contentsOf: url, encoding: .utf8)
            try #require(!data.contains("\""))
            let rows = data.split(whereSeparator: \.isNewline)
            let first = try #require(rows.first)
            let fields = first.split(separator: ",", omittingEmptySubsequences: false).map(String.init)
            guard !fields.contains(""), Set(fields).count == fields.count else { throw Group.Failure.mismatched }
            var seen = Set<String>()
            for row in rows.dropFirst() {
                let values = row.split(separator: ",", omittingEmptySubsequences: false).map(String.init)
                guard fields.count == values.count else { throw Group.Failure.incomplete }
                let columns = Dictionary(uniqueKeysWithValues: zip(fields, values))
                guard columns["group"] == plan, columns["method"] == arm, columns["reference"] == "trio" else { continue }
                let label = try #require(columns["duration"])
                guard ["sustained", "pulse"].contains(label), seen.insert(label).inserted else { throw Group.Failure.mismatched }
                let entry = try #require(group.overlap(pulse: label == "pulse"))
                let counts = [
                    "n": entry.cases, "up_and_down": entry.both, "up_only": entry.upOnly,
                    "down_only": entry.downOnly, "neither": entry.neither, "reference_active_both": entry.referenceBoth
                ]
                for (field, value) in counts where Int(columns[field] ?? "") != value {
                    Issue.record("TA-15 mismatch at \(plan) \(label) for \(field)")
                    return
                }
            }
            #expect(seen.count == 2)
        }

        func expected(_ measure: Measure, _ row: [String: String]) throws -> Int {
            func number(_ name: String) throws -> Double { try #require(Double(row[name] ?? "")) }
            switch measure {
            case .below54,
                 .below70,
                 .tir:
                let metric = measure == .tir ? "tir" : (measure == .below70 ? "tbr70" : "tbr54")
                return Int((try number(metric) * Double(TA.Readout.count) / 100).rounded())
            case .changes: return try Int(number("edits"))
            case .rescues: return try Int(number("rescues"))
            case .by24: return try Int(number("hit24"))
            case .by48: return try Int(number("hit48"))
            case .falseShift: return try Int(number("false_shift"))
            case .return24:
                if row["return_h"] == "" { return 0 }
                return try number("return_h") <= 24 ? 1 : 0
            }
        }

        @Test("Local adaptive worlds and the packaged original match all released point counts") func reproduce() throws {
            let suites: [(Family, String, String, String)] = [
                (.primary, "TA01/primary", "TA01/primary-adapt-ablation.csv", "adapt"),
                (.transfer, "TA03/transfer", "TA03/transfer-adapt-ablation.csv", "adapt"),
                (.validation, "TA04/validation", "TA04/validation-reversible-calibrated-combined.csv", "combined"),
                (.coordination, "TA07/coordination", "TA07/coordination-combined-constant-current-memory.csv", "memory"),
                (.offset, "TA11/offset", "TA11/predictors.csv", "regime")
            ]
            var verified = 0
            let strict = ProcessInfo.processInfo.environment["TRIOADAPT_COMPLETE_GROUPS"] == "1"
            for (family, prefix, source, arm) in suites {
                let filename = prefix + "-trio.csv"
                if !FileManager.default.fileExists(atPath: root.appendingPathComponent("Research/Results/" + filename).path) {
                    if strict || family == .primary { throw Group.Failure.missingArchive }
                    print("\(family.code) not released. No partial comparison.")
                    continue
                }
                let original = try load(filename, family: family, arm: "trio")
                let learned = try load(source, family: family, arm: arm)
                var read = 0
                var progress: [Int] = []
                let group = try Group.compute(family, archive: { trial in
                    read += 1
                    return try Data(
                        contentsOf: root
                            .appendingPathComponent("Trio/Resources/TrioAdapt/\(trial.resourceName).json")
                    )
                }, progress: { progress.append($0) })
                #expect(read == family.seeds.count * family.subjects.count)
                #expect(progress == Array(1 ... original.count))
                #expect(group.checks().count == 14)
                if family == .primary {
                    let up = try #require(group.contrast(.by24, scenario: .up, policy: .fixed))
                    let common = try #require(up.common)
                    #expect(up.items.count == 32 && common.count == 17)
                    #expect(common.filter { $0.left == 1 }.count == 15)
                    #expect(common.filter { $0.right == 1 }.count == 3)
                    #expect(group.checks().filter { $0.contrast.meets }.count == 12)
                }
                var comparisons = 0
                for scenario in TA.TransferTrial.scenarios {
                    for policy in [TA.ReviewPolicy.fixed, .standard] {
                        for measure in Measure.allCases {
                            guard let result = group.contrast(measure, scenario: scenario, policy: policy) else { continue }
                            for item in result.items {
                                let key = item.id
                                let a = try #require(learned[key])
                                let b = try #require(original[key])
                                let left = try expected(measure, a)
                                let right = try expected(measure, b)
                                guard a["stimuli"] == b["stimuli"], item.left == left, item.right == right else {
                                    Issue
                                        .record(
                                            "Mismatch at \(key) for \(measure). Expected \(left)/\(right), got \(item.left)/\(item.right)."
                                        )
                                    return
                                }
                                comparisons += 1
                            }
                        }
                    }
                }
                #expect(comparisons == read * 54)
                let plan = String(try #require(prefix.split(separator: "/").last))
                try deadlines(group, arm: arm, plan: plan, strict: strict)
                try checkOverlap(group, arm: arm, plan: plan, strict: strict)
                try checkRules(group, arm: arm, plan: plan, strict: strict)
                try checkStable(group, arm: arm, plan: plan, strict: strict)
                verified += original.count
                print("\(family.code) \(read) packs, \(original.count) pairs, \(comparisons) paired counts")
            }
            #expect(verified >= 320)
            if strict { #expect(verified == 720) }
        }
    }
#endif
