import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Display-only reference projections")
struct ReplayStreamTests {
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

    @Test("The correct reference case is selected and cannot be substituted for another profile or seed")
    func reference() throws {
        let pack = try firstPack()
        let replay = TA.Replay(scenario: .down)
        let result = try replay.readPack(pack)
        let stored = try #require(result)
        #expect(stored.summary.inRange == 1720)
        #expect(stored.summary.below70 == 8)
        #expect(stored.summary.rescues == 1)
        #expect(try TA.Replay(scenario: .gap).readPack(pack) == nil)
        #expect(throws: TA.Replay.Failure.incomplete) { try TA.Replay(subject: 8).readPack(pack) }
        #expect(throws: TA.Replay.Failure.incomplete) { try TA.Replay(seed: 4102).readPack(pack) }
    }

    @Test("Comparison streams two new worlds before any archived control")
    func ordered() async throws {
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
