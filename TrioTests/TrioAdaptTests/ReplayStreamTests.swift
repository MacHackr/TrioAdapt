import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Display-only reference projections") struct ReplayStreamTests {
    typealias TA = TrioAdapt

    private func firstPack() throws -> Data {
        let name = TA.Replay().resourceName
        #if SWIFT_PACKAGE
            let root = URL(fileURLWithPath: #filePath).resolvingSymlinksInPath()
                .deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent()
            let url = root.appendingPathComponent("Trio/Resources/TrioAdapt/\(name).json")
        #else
            let url = try #require(Bundle.main.url(forResource: name, withExtension: "json"))
        #endif
        return try Data(contentsOf: url)
    }

    @Test("The correct reference case is selected and cannot be substituted for another profile or seed") func reference() throws {
        let pack = try firstPack()
        let replay = TA.Replay(scenario: .down)
        let result = try replay.readPack(pack)
        let stored = try #require(result)
        #expect(stored.summary.inRange == 1720)
        #expect(stored.summary.below70 == 8)
        #expect(stored.summary.rescues == 1)
        #expect(throws: TA.Replay.Failure.incomplete) { try TA.Replay(scenario: .gap).readPack(pack) }
        #expect(throws: TA.Replay.Failure.incomplete) { try TA.Replay(subject: 8).readPack(pack) }
        #expect(throws: TA.Replay.Failure.incomplete) { try TA.Replay(seed: 4102).readPack(pack) }
    }

    @Test("Stress projections require all sixteen fixed tasks and the exact missing times") func stress() throws {
        let replay = TA.Replay(seed: 5101, scenario: .gap)
        #expect(replay.resourceName == "TA01-3-5101")
        #expect(replay.archivedKeys.count == 16)
        #expect(replay.archivedKeys.contains("gap-fixed"))
        #expect(!replay.archivedKeys.contains("gap-standard"))
        let raw = try JSONSerialization.jsonObject(with: firstPack())
        var group = try #require(raw as? [String: Any])
        let regular = try #require(group["cases"] as? [String: [String: Any]])
        let base = try #require(regular["up-fixed"])
        var items = Dictionary(uniqueKeysWithValues: replay.archivedKeys.map { ($0, base) })
        var glucose = try #require(base["cgm"] as? [Any])
        for i in glucose.indices where (60 ..< 108).contains(i % 288) {
            glucose[i] = NSNull()
        }
        items["gap-fixed"]?["cgm"] = glucose
        group["seed"] = 5101
        group["cases"] = items
        let earlier = try JSONSerialization.data(withJSONObject: group)
        #expect(throws: TA.Replay.Failure.incomplete) { try replay.readPack(earlier) }
        #expect(replay.archiveRevision != TA.Replay().archiveRevision)
        group["revision"] = replay.archiveRevision
        let data = try JSONSerialization.data(withJSONObject: group)
        let received = try replay.readPack(data)
        #expect(received?.summary.measured == 1440)
        #expect(throws: TA.Replay.Failure.incomplete) { try TA.Replay().readPack(data) }
        #expect(throws: TA.Replay.Failure.incomplete) {
            try TA.Replay(seed: 5101, scenario: .gap, policy: .standard).readPack(data)
        }
        glucose.swapAt(59, 60)
        items["gap-fixed"]?["cgm"] = glucose
        group["cases"] = items
        let shifted = try JSONSerialization.data(withJSONObject: group)
        #expect(throws: TA.Replay.Failure.invalidSample) { try replay.readPack(shifted) }
    }

    @Test("Comparison streams two new worlds before any archived control") func ordered() async throws {
        var seen: [TA.Arm] = []
        for try await update in TA.Replay().events() {
            if case let .result(arm, report, archived) = update {
                #expect(archived == (arm == .trio))
                #expect(report.summary.measured == 1728)
                seen.append(arm)
            }
        }
        #expect(Array(seen.prefix(2)) == [.adapt, .ablation])
        #if !SWIFT_PACKAGE
            #expect(seen == [.adapt, .ablation, .trio])
        #endif
    }
}
