import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Interactive comparison lifecycle")
@MainActor struct ComparisonTests {
    typealias TA = TrioAdapt

    @Test("Switching the selection prevents a late result from replacing the visible case")  func replace() async throws {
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

    @Test("An invalid profile reports failure without partial results")  func invalid() async throws {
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
