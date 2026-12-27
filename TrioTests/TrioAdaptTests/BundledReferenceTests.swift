import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Packaged reference review integrity") struct BundledReferenceTests {
    typealias TA = TrioAdapt

    private func resources() throws -> [URL] {
        #if SWIFT_PACKAGE
            let root = URL(fileURLWithPath: #filePath).resolvingSymlinksInPath()
                .deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent()
            let folder = root.appendingPathComponent("Trio/Resources/TrioAdapt")
            let files = try FileManager.default.contentsOfDirectory(at: folder, includingPropertiesForKeys: nil)
        #else
            let files = Bundle.main.paths(forResourcesOfType: "json", inDirectory: nil).map { URL(fileURLWithPath: $0) }
        #endif
        return files.filter { url in
            let name = url.lastPathComponent
            return url.pathExtension == "json" && ["TA01-", "TA03-", "TA04-", "TA05-", "TA07-", "TA11-"]
                .contains { name.hasPrefix($0) }
        }
        .sorted { $0.lastPathComponent < $1.lastPathComponent }
    }

    @Test("Every bundled case agrees with the reconstructed review decisions and expected cohort") func packs() throws {
        let files = try resources()
        #expect(files.count >= 12)
        for file in files {
            let name = file.deletingPathExtension().lastPathComponent
            let parts = name.split(separator: "-")
            try #require(parts.count == 3)
            let subject = try #require(Int(parts[1]))
            let seed = try #require(UInt64(parts[2]))
            let stress = (5101 ... 5102).contains(seed)
            let policy: TA.ReviewPolicy = stress ? .fixed : (parts[0] == "TA05" ? .spaced : .standard)
            let replay = TA.Replay(subject: subject, seed: seed, scenario: stress ? .gap : .up, policy: policy)
            #expect(replay.resourceName == name)
            let trace = try replay.readPack(Data(contentsOf: file))
            #expect(trace != nil)
            if stress { #expect(trace?.summary.measured == 1440) }
        }
    }

    @Test("A plausible time alone is insufficient to authenticate an edit") func rejectChangedDecision() throws {
        let files = try resources()
        // The lexicographically first file can be profile 10 or a different study.
        // Bind the deliberate edit mismatch to the exact replay used in the assertion.
        let replay = TA.Replay()
        let url = try #require(files.first { $0.deletingPathExtension().lastPathComponent == replay.resourceName })
        let original = try replay.readPack(Data(contentsOf: url))
        try #require(original != nil)
        let raw = try JSONSerialization.jsonObject(with: Data(contentsOf: url))
        var pack = try #require(raw as? [String: Any])
        var cases = try #require(pack["cases"] as? [String: [String: Any]])
        let edits = try #require(cases["up-standard"]?["edits"] as? [Int])
        cases["up-standard"]?["edits"] = edits.isEmpty ? [TA.day] : [Int]()
        pack["cases"] = cases
        let changed = try JSONSerialization.data(withJSONObject: pack)
        #expect(throws: TA.Replay.Failure.invalidSample) { try replay.readPack(changed) }
    }
}
