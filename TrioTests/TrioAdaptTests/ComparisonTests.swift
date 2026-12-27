import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Interactive comparison lifecycle")
@MainActor struct ComparisonTests {
    typealias TA = TrioAdapt

    private func ready(_ model: TrioAdaptComparison) async throws {
        let deadline = ContinuousClock.now.advanced(by: .seconds(90))
        while model.working != nil, ContinuousClock.now < deadline {
            try await Task.sleep(for: .milliseconds(50))
        }
        try #require(model.working == nil)
        try #require(model.prepared)
        try #require(model.pairedMessage == nil)
    }

    @Test("The optional stable-world pass never replaces a visible reference or survives a changed case")  func stableWorlds() async throws {
        let model = TrioAdaptComparison()
        model.measure()
        #expect(!model.measuring)
        model.prepare(TA.Replay())
        try await ready(model)
        let adaptive = model.adaptive
        let reference = model.reference
        let initialSource = model.fromArchive
        model.measure(recomputeReference: true)
        #expect(model.working == nil)
        model.measure()
        #expect(model.measuring)
        model.stop()
        #expect(!model.measuring)
        #expect(model.paired.isEmpty)
        model.measure()
        model.recompute()
        #expect(model.working == .adapt)
        try await ready(model)
        #expect(model.adaptive == adaptive)
        #expect(model.reference == reference)
        #expect(model.fromArchive == initialSource)
        #expect(model.paired[.adapt]?.clock(.standard).permanent == 1187)
        #expect(model.paired[.ablation]?.clock(.standard).permanent == nil)
        #expect(model.paired[.ablation] != nil)
        #expect((model.paired[.trio] != nil) == initialSource)
        model.measure()
        model.prepare(TA.Replay(scenario: .stable))
        #expect(model.paired.isEmpty)
        try await ready(model)
        model.measure()
        #expect(model.working == nil)
        #expect(model.paired.isEmpty)
    }

    @Test("Switching the selection prevents a late result from replacing the visible case") func replace() async throws {
        let model = TrioAdaptComparison()
        model.prepare(TA.Replay(subject: 1, seed: 101, scenario: .up))
        let selection = TA.Replay(subject: 7, seed: 4103, scenario: .pulseDown)
        model.prepare(selection)
        let deadline = ContinuousClock.now.advanced(by: .seconds(60))
        while model.working != nil, ContinuousClock.now < deadline {
            try await Task.sleep(for: .milliseconds(50))
        }
        #expect(model.choice == selection)
        #expect(model.prepared)
        #expect(model.working == nil)
        #expect(model.adaptive?.summary.inRange == 1724)
        #expect(model.fixed != nil)
        #expect(model.message == nil)
        model.recompute()
        #expect(model.working == .trio)
        model.stop()
        #expect(model.working == nil)
        #expect(model.progress == 0)
        #expect(model.adaptive?.summary.inRange == 1724)
    }

    @Test("An invalid profile reports failure without partial results") func invalid() async throws {
        let model = TrioAdaptComparison()
        model.prepare(TA.Replay(subject: 0))
        let deadline = ContinuousClock.now.advanced(by: .seconds(10))
        while model.working != nil, ContinuousClock.now < deadline {
            try await Task.sleep(for: .milliseconds(10))
        }
        #expect(model.message != nil)
        #expect(!model.prepared)
        #expect(model.adaptive == nil)
        #expect(model.fixed == nil)
        #expect(model.reference == nil)
    }
}
