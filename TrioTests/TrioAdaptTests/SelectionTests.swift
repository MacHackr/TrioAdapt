import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Locked comparison")
struct SelectionTests {
    typealias TA = TrioAdapt

    #if SWIFT_PACKAGE
        @Test("The selected coefficients are exactly the point used in the search")
        func selection() throws {
            let saved = TA.PredictiveParameters.selected
            let actual = TA.StudyScreen.candidate(TA.PredictiveParameters.selectedIndex)
            let encoder = JSONEncoder()
            encoder.outputFormatting = .sortedKeys
            #expect(try encoder.encode(saved) == encoder.encode(actual))
        }
    #endif

    @Test("The same planner reacts identically until learning starts")
    func ablation() throws {
        let trial = TA.Trial(subject: TA.VirtualAdult.all[0], seed: 101, scenario: .up, policy: .fixed)
        let adapted = try trial.run(TA.PredictiveController(learning: true))
        let fixed = try trial.run(TA.PredictiveController(learning: false))
        #expect(fixed.allSatisfy { $0.decision.factor == 1 && $0.decision.uncertainty == 0.15 })
        #expect(adapted.prefix(12).map(\.decision) == fixed.prefix(12).map(\.decision))
        #expect(adapted.suffix(TA.day).contains { $0.decision.factor > 1 })
        #expect(adapted.map(\.receipt) != fixed.map(\.receipt))
        #expect(adapted.map(\.scale) == fixed.map(\.scale))
    }
}
