#if SWIFT_PACKAGE && !DEBUG
    import Foundation
    import Testing
    @testable import Trio

    /// Optimized package check, using only the two closed local loops and the released measurements.
    /// No research file is linked into the native app by this test.
    @Suite("TrioAdapt · Pool reproduction from both interactive case matrices") struct PoolArchiveTests {
        typealias TA = TrioAdapt
        typealias Key = TA.Cohort.Key
        typealias Family = TA.Replay.Family
        typealias Row = [String: String]

        func check(_ outcome: TA.Readout, against row: Row?, key: Key) throws {
            let columns = try #require(row)
            let summary = outcome.summary
            func value(_ name: String) throws -> Double {
                let x = try #require(Double(columns[name] ?? ""))
                try #require(x.isFinite)
                return x
            }
            func minutes(_ field: String) throws -> Int? {
                if columns[field] == "" { return nil }
                let x = try value(field) * 60
                try #require(abs(x - x.rounded()) < 1E-8)
                return Int(x.rounded())
            }
            try #require(summary.measured == TA.Readout.count)
            for (field, n) in [("tir", summary.inRange), ("tbr70", summary.below70), ("tbr54", summary.below54)] {
                let expected = try value(field) * Double(TA.Readout.count) / 100
                try #require(abs(expected - Double(n)) < 1E-8)
            }
            let edits = try value("edits")
            let rescues = try value("rescues")
            try #require(Double(summary.changes) == edits && Double(summary.rescues) == rescues)
            let response = try minutes("response_h")
            let recovery = try minutes("return_h")
            try #require(outcome.responseMinutes(key.scenario) == response)
            try #require(outcome.returnMinutes(key.scenario) == recovery)
            if key.scenario == .stable {
                try #require(columns["false_shift"] == (outcome.falseShift ? "1" : "0"))
            }
        }

        @Test("All 960 local trajectories reproduce counts and both factor clocks") func compare() throws {
            let loader = CohortArchiveTests()
            let strict = ProcessInfo.processInfo.environment["TRIOADAPT_COMPLETE_POOLS"] == "1"
            let groups: [(Family, String)] = [(.primary, "primary"), (.transfer, "transfer")]
            var count = 0
            for (family, plan) in groups {
                let file = "TA21/" + plan + "-measurements.csv"
                let target = loader.root.appendingPathComponent("Research/Results/" + file)
                if !FileManager.default.fileExists(atPath: target.path) {
                    if strict { throw TA.Cohort.Failure.missingArchive }
                    print("\(plan) not yet released. No partial comparison.")
                    continue
                }
                let adaptive = try loader.load(file, family: family, arm: "pool")
                let equal = try loader.load(file, family: family, arm: "equal")
                let audit = try loader.load("TA21/" + plan + "-audit.csv", family: family, arm: "pool")
                for key in TA.Cohort.keys(family) {
                    let pair = try TA.PoolComparison(key.trial)
                    try check(pair.learner, against: adaptive[key], key: key)
                    try check(pair.equal, against: equal[key], key: key)
                    let row = try #require(audit[key])
                    try #require(String(pair.moments.count) == row["hours"])
                    try #require(String(pair.intervals) == row["segments"])
                    let last = try #require(pair.moments.last)
                    for (field, actual) in [("loss", last.loss), ("uniform", last.uniform), ("bound", last.bound)] {
                        let expected = try #require(Double(row[field] ?? ""))
                        try #require(abs(actual - expected) < 1E-8)
                    }
                    count += 2
                }
                print("\(plan) · \(adaptive.count * 2) complete interactive loops confirmed")
            }
            if strict { try #require(count == 960) }
        }
    }
#endif
