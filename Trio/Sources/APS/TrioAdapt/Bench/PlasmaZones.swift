import Foundation

extension TrioAdapt {
    /// Retrospective only. No raw model parameter or dose is part of this display projection.
    struct PlasmaZones: Equatable, Sendable {
        enum Zone: Int, Sendable, CaseIterable {
            case veryLow
            case low
            case target
            case high

            init(_ value: Double) throws {
                guard value.isFinite, value > 0 else { throw Replay.Failure.invalidSample }
                switch value {
                case ..<54: self = .veryLow
                case ..<70: self = .low
                case ...180: self = .target
                default: self = .high
                }
            }

            func below(_ limit: LowSpans.Threshold) -> Bool {
                self == .veryLow || (self == .low && limit == .low)
            }
        }

        let points: [Zone]

        init(values: [Double]) throws {
            guard values.count == Readout.count else { throw Replay.Failure.incomplete }
            points = try values.map { try Zone($0) }
        }

        init(changes: [[Int]]) throws {
            guard (1 ... Readout.count).contains(changes.count) else { throw Replay.Failure.incomplete }
            var output: [Zone] = []
            var prior: Zone?
            var start = -1
            for row in changes {
                guard row.count == 2, row[0] > start, row[0] < Readout.count,
                      let zone = Zone(rawValue: row[1]), prior != zone
                else { throw Replay.Failure.invalidSample }
                if let prior {
                    output.append(contentsOf: repeatElement(prior, count: row[0] - start))
                } else if row[0] != 0 { throw Replay.Failure.incomplete }
                prior = zone
                start = row[0]
            }
            guard let prior else { throw Replay.Failure.incomplete }
            output.append(contentsOf: repeatElement(prior, count: Readout.count - start))
            guard output.count == Readout.count else { throw Replay.Failure.incomplete }
            points = output
        }

        /// Only a complete, paired reference may supply the supplement. Verify the
        /// identity of every trajectory, including cases other than the displayed one.
        static func unpack(_ data: Data, binding original: Data, trial: Replay) throws -> [String: PlasmaZones] {
            struct Record: Decodable {
                let sha256: String
                let changes: [[Int]]
            }
            struct Pack: Decodable {
                let format: Int
                let pack: String
                let revision: String
                let cases: [String: Record]
            }
            struct Identity: Decodable {
                let sha256: String
            }
            struct Source: Decodable {
                let cases: [String: Identity]
            }
            let decoder = JSONDecoder()
            let source = try decoder.decode(Source.self, from: original)
            let pack = try decoder.decode(Pack.self, from: data)
            guard pack.format == 1, pack.pack == trial.resourceName, pack.revision == trial.archiveRevision,
                  Set(pack.cases.keys) == trial.archivedKeys, Set(source.cases.keys) == trial.archivedKeys
            else { throw Replay.Failure.incomplete }
            var result: [String: PlasmaZones] = [:]
            for (name, entry) in pack.cases {
                guard entry.sha256 == source.cases[name]?.sha256, entry.sha256.utf8.count == 64,
                      entry.sha256.utf8.allSatisfy({ (48 ... 57).contains($0) || (97 ... 102).contains($0) })
                else { throw Replay.Failure.invalidSample }
                result[name] = try PlasmaZones(changes: entry.changes)
            }
            return result
        }
    }

    /// The six categories are mutually exclusive. Missing never implies above threshold.
    struct ZoneOverlap: Equatable, Sendable {
        enum Kind: Int, CaseIterable, Sendable {
            case both
            case sensorOnly
            case modelOnly
            case missingLow
            case missingOther
            case neither

            var separate: Bool {
                self == .sensorOnly || self == .modelOnly || self == .missingLow
            }
        }

        let states: [Kind]
        let changes: [Int]
        private let durations: [Int]

        var modelMinutes: Int { minutes(.both) + minutes(.modelOnly) + minutes(.missingLow) }
        var measuredMinutes: Int { minutes(.both) + minutes(.sensorOnly) }
        var missingMinutes: Int { minutes(.missingLow) + minutes(.missingOther) }

        func minutes(_ kind: Kind) -> Int { durations[kind.rawValue] }

        func next(after index: Int) -> Int? {
            changes.first(where: { $0 > index }) ?? changes.first
        }

        init?(cgm: [Int?], model: PlasmaZones, threshold: LowSpans.Threshold) {
            guard cgm.count == model.points.count else { return nil }
            var counts = Array(repeating: 0, count: Kind.allCases.count)
            var visited = [Kind]()
            var starts = [Int]()
            for i in cgm.indices {
                let low = model.points[i].below(threshold)
                let kind: Kind
                if let x = cgm[i] {
                    if x < threshold.rawValue {
                        kind = low ? .both : .sensorOnly
                    } else {
                        kind = low ? .modelOnly : .neither
                    }
                } else {
                    kind = low ? .missingLow : .missingOther
                }
                if kind.separate, visited.last != kind { starts.append(i) }
                visited.append(kind)
                counts[kind.rawValue] += 5
            }
            states = visited
            changes = starts
            durations = counts
        }
    }
}
