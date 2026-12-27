#if SWIFT_PACKAGE && !DEBUG
    import Foundation
    import Testing
    @testable import Trio

    /// Compare the display counts to the original Python scoring of each complete
    /// synthetic reference trace. The app itself never reads the research CSV.
    @Suite("TrioAdapt · Low intervals from all reference packs") struct LowArchiveTests {
        typealias TA = TrioAdapt
        typealias F = TA.Cohort.Failure
        let root = CohortArchiveTests().root

        @Test("Episode count, longest run and both low percentages for all 1,016 phone readouts") func match() throws {
            let strict = ProcessInfo.processInfo.environment["TRIOADAPT_COMPLETE_LOWS"] == "1"
            let families = [
                ("TA01", "primary", 320), ("TA01", "stress", 256), ("TA03", "transfer", 160),
                ("TA04", "validation", 80), ("TA05", "cadence", 40), ("TA07", "coordination", 80),
                ("TA11", "offset", 80)
            ]
            var seen = Set<String>(), loaded = Set<String>()
            for (code, group, expected) in families {
                let url = root.appendingPathComponent("Research/Results/\(code)/\(group)-trio.csv")
                guard FileManager.default.fileExists(atPath: url.path) else {
                    if strict { throw F.missingArchive }
                    print("\(group) not released. No partial score.")
                    continue
                }
                let table = try String(contentsOf: url, encoding: .utf8)
                try #require(!table.contains("\""))
                let lines = table.split(whereSeparator: \.isNewline)
                try #require(lines.count == expected + 1)
                let columns = lines[0].split(separator: ",", omittingEmptySubsequences: false).map(String.init)
                try #require(Set(columns).count == columns.count)
                var store: [String: [String: TA.Readout]] = [:]
                var supplements: [String: [String: TA.PlasmaZones]] = [:]
                let extra = root.appendingPathComponent("Research/Results/Exposure/\(group)-plasma.csv")
                let haveZones = FileManager.default.fileExists(atPath: extra.path)
                if strict, !haveZones { throw F.missingArchive }
                var cross = try haveZones ? overlapRows(extra, expected: expected) : [:]
                let clockFile = root.appendingPathComponent("Research/Results/TA24/\(group)-pairs.csv")
                let haveClock = FileManager.default.fileExists(atPath: clockFile.path)
                if (strict && !haveClock) || (haveClock && !haveZones) { throw F.missingArchive }
                var clocks = try haveClock ? clockRows(clockFile, group: group, expected: expected) : [:]
                for line in lines.dropFirst() {
                    let values = line.split(separator: ",", omittingEmptySubsequences: false).map(String.init)
                    guard columns.count == values.count else { throw F.incomplete }
                    let row = Dictionary(uniqueKeysWithValues: zip(columns, values))
                    guard row["arm"] == "trio", row["option"] == "nominal",
                          let subject = Int(row["subject"] ?? ""), let seed = UInt64(row["seed"] ?? ""),
                          let scenario = TA.Scenario(rawValue: row["scenario"] ?? ""),
                          let policy = TA.ReviewPolicy(rawValue: row["policy"] ?? "") else { throw F.mismatched }
                    let trial = TA.Replay(subject: subject, seed: seed, scenario: scenario, policy: policy)
                    let name = trial.resourceName
                    let key = scenario.rawValue + "-" + policy.rawValue
                    guard name == "\(code)-\(subject)-\(seed)", seen.insert(name + "/" + key).inserted else { throw F.mismatched }
                    if store[name] == nil {
                        guard loaded.insert(name).inserted else { throw F.mismatched }
                        let path = root.appendingPathComponent("Trio/Resources/TrioAdapt/\(name).json")
                        let signal = try Data(contentsOf: path)
                        store[name] = try trial.validatedPack(signal)
                        if haveZones {
                            let companion = root.appendingPathComponent("Trio/Resources/TrioAdaptPlasma/\(name)-zones.json")
                            supplements[name] = try TA.PlasmaZones
                                .unpack(Data(contentsOf: companion), binding: signal, trial: trial)
                        }
                    }
                    guard let trace = store[name]?[key] else { throw F.missingArchive }
                    try check(trace, against: row)
                    if haveZones {
                        guard let zones = supplements[name]?[key] else { throw F.missingArchive }
                        try checkModel(trace, zones, row, &cross)
                        if haveClock { try checkClock(trial, trace, zones, row, &clocks) }
                    }
                }
                try #require(store.values.reduce(0, { $0 + $1.count }) == expected)
                try #require(cross.isEmpty && clocks.isEmpty)
                if haveClock { print("\(group) · \(expected * 42) time comparisons verified") }
                print("\(group) · \(expected) low-run displays verified")
            }
            if strict { try #require(seen.count == 1016 && loaded.count == 96) }
        }

        typealias Cross = [String: [String: String]]

        func overlapRows(_ url: URL, expected: Int) throws -> Cross {
            let text = try String(contentsOf: url, encoding: .utf8)
            let lines = text.split(whereSeparator: \.isNewline)
            try #require(lines.count == expected * 2 + 1)
            let columns = lines[0].split(separator: ",").map(String.init)
            try #require(Set(columns).count == columns.count)
            var found: Cross = [:]
            for line in lines.dropFirst() {
                let values = line.split(separator: ",").map(String.init)
                guard columns.count == values.count else { throw F.incomplete }
                let row = Dictionary(uniqueKeysWithValues: zip(columns, values))
                let id = tableKey(row, row["threshold"] ?? "")
                guard found[id] == nil else { throw F.mismatched }
                found[id] = row
            }
            return found
        }

        func tableKey(_ row: [String: String], _ level: String) -> String {
            let keys = ["subject", "seed", "scenario", "policy", "sha256"]
            return keys.map { row[$0] ?? "" }.joined(separator: "/") + "/" + level
        }

        func checkModel(_ trace: TA.Readout, _ zones: TA.PlasmaZones, _ row: [String: String], _ table: inout Cross) throws {
            let fields = ["both", "sensor_only", "model_only", "missing_low", "missing_other", "neither"]
            let target = zones.points.filter { $0 == .target }.count
            let expected = try #require(Double(row["plasma_tir"] ?? ""))
            try #require(abs(100 * Double(target) / Double(TA.Readout.count) - expected) < 1E-10)
            for limit in TA.LowSpans.Threshold.allCases {
                let level = String(limit.rawValue)
                let key = tableKey(row, level)
                guard let check = table.removeValue(forKey: key),
                      let data = TA.ZoneOverlap(cgm: trace.cgm, model: zones, threshold: limit),
                      let rate = Double(row["plasma_tbr" + level] ?? ""),
                      abs(100 * Double(data.modelMinutes) / Double(TA.Readout.count * 5) - rate) < 1E-10,
                      data.measuredMinutes == TA.LowSpans(trace.cgm, threshold: limit).minutes
                else { throw F.mismatched }
                for kind in TA.ZoneOverlap.Kind.allCases where String(data.minutes(kind)) != check[fields[kind.rawValue]] {
                    throw F.mismatched
                }
            }
        }

        func check(_ trace: TA.Readout, against row: [String: String]) throws {
            let summary = trace.summary
            for threshold in TA.LowSpans.Threshold.allCases {
                let runs = TA.LowSpans(trace.cgm, threshold: threshold)
                let level = String(threshold.rawValue)
                guard let percent = runs.percentage, let expected = Double(row["tbr" + level] ?? ""),
                      abs(percent - expected) < 1E-10, runs.observed == summary.measured,
                      runs.minutes == (threshold == .low ? summary.below70 : summary.below54) * 5,
                      row["episodes" + level] == String(runs.episodes) else { throw F.mismatched }
                if threshold == .low, row["longest_low_min"] != String(runs.longestMinutes) { throw F.mismatched }
            }
        }
    }
#endif
