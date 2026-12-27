#if SWIFT_PACKAGE && !DEBUG
    import Foundation
    @testable import Trio

    /// A fresh simulation through the same procedure chosen by the app. No archived
    /// adaptive curve is passed to the controller, or even loaded by this test.
    extension LowArchiveTests {
        typealias Clock = TA.ClockAgreement

        func clockRows(_ url: URL, group: String, expected: Int) throws -> Cross {
            let text = try String(contentsOf: url, encoding: .utf8)
            let lines = text.split(whereSeparator: \.isNewline)
            guard !text.contains("\""), lines.count == expected * 14 + 1 else { throw F.incomplete }
            let columns = lines[0].split(separator: ",").map(String.init)
            guard Set(columns).count == columns.count else { throw F.mismatched }
            let methods = ["validation": "combined", "cadence": "combined", "coordination": "memory", "offset": "regime"]
            var rows = Cross()
            for line in lines.dropFirst() {
                let values = line.split(separator: ",", omittingEmptySubsequences: false).map(String.init)
                guard values.count == columns.count else { throw F.incomplete }
                let row = Dictionary(uniqueKeysWithValues: zip(columns, values))
                let id = clockKey(row, row["signal"] ?? "", row["day"] ?? "")
                guard row["plan"] == group, row["arm"] == (methods[group] ?? "adapt"), rows[id] == nil
                else { throw F.mismatched }
                rows[id] = row
            }
            return rows
        }

        private func clockKey(_ row: [String: String], _ signal: String, _ day: String) -> String {
            let keys = ["subject", "seed", "scenario", "policy"]
            return keys.map { row[$0] ?? "" }.joined(separator: "/") + "/" + signal + "/" + day
        }

        func checkClock(
            _ trial: TA.Replay, _ trace: TA.Readout, _ zones: TA.PlasmaZones,
            _ row: [String: String], _ table: inout Cross
        ) throws {
            var setup = trial
            setup.procedure = setup.family.cohortProcedure
            var original = trace
            original.modelZones = zones
            let learned = try setup.run(.adapt)
            for signal in Clock.Signal.allCases {
                let kind = signal == .sensor ? "sensor" : "model"
                for index in 0 ... 6 {
                    let identifier = clockKey(row, kind, String(index))
                    guard let info = table.removeValue(forKey: identifier) else { throw F.missingArchive }
                    for area in Clock.Area.allCases {
                        let name: String
                        switch area {
                        case .low: name = "low70"
                        case .veryLow: name = "low54"
                        case .target: name = "target"
                        }
                        let day = index == 0 ? nil : index - 1
                        guard let record = Clock(learned, original, signal: signal, area: area, dayIndex: day),
                              String(record.observed) == info["observed_min"],
                              String(record.minutes(.missing)) == info["missing_min"],
                              String(record.minutes(.primary)) == info[name + "_learner_only_min"],
                              String(record.minutes(.other)) == info[name + "_trio_only_min"],
                              String(record.minutes(.both)) == info[name + "_both_min"],
                              String(record.difference) == info[name + "_net_min"]
                        else { throw F.mismatched }
                        for part in [Clock.Kind.primary, .other, .both, .neither, .missing] {
                            guard let start = record.next(part, after: -1) else {
                                guard record.minutes(part) == 0 else { throw F.mismatched }
                                continue
                            }
                            guard record.state(at: start) == part, record.state(at: start - 1) != part
                            else { throw F.mismatched }
                        }
                    }
                }
            }
        }
    }
#endif
