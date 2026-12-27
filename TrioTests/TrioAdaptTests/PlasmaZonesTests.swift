import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Agreement of sensor and model zones") struct PlasmaZonesTests {
    typealias TA = TrioAdapt
    typealias Signal = TA.PlasmaZones
    typealias Status = TA.ZoneOverlap
    private let count = TA.Readout.count

    @Test("Unrounded glucose and the supplied transitions give the same four bands") func bands() throws {
        var series: [Double] = [53.99999, 54, 69.9999, 70, 180, 180.00001]
        series += Array(repeating: 181, count: count - series.count)
        let model = try Signal(values: series)
        let archive = try Signal(changes: [[0, 0], [1, 1], [3, 2], [5, 3]])
        #expect(model == archive)
        #expect(Array(model.points.prefix(6)) == [.veryLow, .low, .low, .target, .target, .high])
        for bad in [0.0, -.infinity, .nan, -1.0] {
            series[0] = bad
            #expect(throws: TA.Replay.Failure.invalidSample) { try Signal(values: series) }
        }
        #expect(throws: TA.Replay.Failure.incomplete) { try Signal(values: []) }
        for invalid in [
            [],
            [[0, 2], [0, 1]],
            [[0, 2], [10, 2]],
            [[-1, 2]],
            [[1, 2]],
            [[0, 4]],
            [[0, 3], [count, 1]],
            [[0, 2, 1]],
            [[0]],
            [[0, 1], [100, 2], [99, 1]]
        ] {
            #expect(throws: Error.self) { try Signal(changes: invalid) }
        }
    }

    @Test("Gaps never count as a normal sensor value, and navigation cycles over disagreement intervals") func gaps() throws {
        var sensor: [Int?] = [42, 42, 54, 70, nil, nil, 100, 54, 53]
        let n = count - sensor.count
        sensor += Array(repeating: 70, count: n)
        let model = try Signal(values: [42, 80, 53, 65, 53, 80, 120, 200, 190] + Array(repeating: 70, count: n))
        let low = try #require(Status(cgm: sensor, model: model, threshold: .low))
        let deep = try #require(Status(cgm: sensor, model: model, threshold: .veryLow))
        #expect(Status.Kind.allCases.map(low.minutes) == [10, 15, 5, 5, 5, 5 + n * 5])
        #expect(Status.Kind.allCases.map(deep.minutes) == [5, 10, 5, 5, 5, 15 + n * 5])
        #expect(low.modelMinutes == 20 && low.missingMinutes == 10 && low.measuredMinutes == 25)
        #expect(deep.modelMinutes == 15 && deep.missingMinutes == 10 && deep.measuredMinutes == 15)
        #expect(low.changes == [1, 3, 4, 7] && deep.changes == [1, 2, 4, 8])
        #expect(low.next(after: 4) == 7 && low.next(after: 7) == 1 && low.next(after: 1) == 3)
        #expect(Status(cgm: [], model: model, threshold: .low) == nil)
        let none = try #require(Status(
            cgm: Array(repeating: 70, count: count), model: Signal(changes: [[0, 2]]), threshold: .low
        ))
        #expect(none.next(after: 0) == nil && none.minutes(.neither) == 8640)
    }

    @Test("A supplement belongs to every exact case in one archived pack") func identity() throws {
        let trial = TA.Replay()
        let id = String(repeating: "a", count: 64)
        let keys = trial.archivedKeys
        let pairs = Dictionary(uniqueKeysWithValues: keys.map { ($0, ["sha256": id]) })
        let source = try JSONSerialization.data(withJSONObject: ["cases": pairs])
        let item: [String: Any] = ["sha256": id, "changes": [[0, 2]]]
        var records = Dictionary(uniqueKeysWithValues: keys.map { ($0, item) })
        func decode(_ name: String, _ revision: String, _ format: Int = 1) throws -> [String: Signal] {
            let input: [String: Any] = ["pack": name, "revision": revision, "format": format, "cases": records]
            let data = try JSONSerialization.data(withJSONObject: input)
            return try Signal.unpack(data, binding: source, trial: trial)
        }
        let name = trial.resourceName
        let revision = trial.archiveRevision
        let good = try decode(name, revision)
        #expect(Set(good.keys) == keys)
        #expect(throws: TA.Replay.Failure.incomplete) { try decode(name, revision, 2) }
        #expect(throws: TA.Replay.Failure.incomplete) { try decode(name, "x") }
        #expect(throws: TA.Replay.Failure.incomplete) { try decode("TA01-4-4101", revision) }
        records["down-standard"]?["sha256"] = String(repeating: "b", count: 64)
        #expect(throws: TA.Replay.Failure.invalidSample) { try decode(name, revision) }
        records.removeValue(forKey: "down-standard")
        #expect(throws: TA.Replay.Failure.incomplete) { try decode(name, revision) }
    }
}
