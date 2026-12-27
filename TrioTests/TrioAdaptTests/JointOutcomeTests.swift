import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Simultaneous glucose and profile outcomes in the phone") struct JointOutcomeTests {
    typealias TA = TrioAdapt
    typealias Replay = TA.Replay

    @Test("Only comparable directions, schedules and procedure pairs are exposed") func selection() throws {
        for method in Replay.Procedure.allCases {
            var choice = Replay()
            choice.procedureChoice = method
            let reference = choice.jointScenarios(with: .trio)
            switch method {
            case .combined,
                 .first,
                 .memory,
                 .regime,
                 .regimeMemory:
                #expect(reference == [.up, .down])
                choice.scenarioChoice = .pulseDown
                #expect(choice.jointScenarios(with: .trio) == [.pulseUp, .pulseDown])
            default:
                #expect(reference.isEmpty)
            }
            #expect(choice.jointScenarios(with: .oppositeStart).isEmpty)
            #expect(choice.jointScenarios(with: .adapt).isEmpty)
        }
        let unsupported = [
            Replay(scenario: .stable),
            Replay(seed: 5101, scenario: .gap),
            Replay(policy: .spaced),
            Replay(subject: 0),
            Replay(seed: 0)
        ]
        for trial in unsupported {
            #expect(trial.jointScenarios(with: .trio).isEmpty)
            #expect(throws: Replay.Failure.invalidSample) { try trial.joint(with: .trio, archived: true) }
        }
        #expect(throws: Replay.Failure.invalidSample) { try Replay().joint(with: .ablation, archived: true) }
    }

    @Test("A satisfied case can still lose time in range on an individual day") func together() throws {
        let request = Replay(subject: 6, seed: 4104, scenario: .down, policy: .standard)
        var steps: [Int] = []
        let comparison = try request.joint(with: .ablation, archived: false) { steps.append($0) }
        #expect(steps.last == 8 * TA.length && steps == steps.sorted())
        #expect(comparison.meets && !comparison.archived && comparison.other == .ablation)
        let up = comparison.rise
        #expect(up.scenario == .up && up.failuresByDay.isEmpty)
        #expect(up.fixed.glucose.inRange == 1700)
        #expect(up.reviewed.glucose.inRange == 825)
        #expect(up.reviewed.edits == 0 && up.reviewed.referenceEdits == 2)
        let down = comparison.fall
        #expect(down.scenario == .down && down.failuresByDay == [2])
        #expect(down.fixed.glucose.inRange == 190 && down.fixed.glucose.low == -185)
        #expect(down.reviewed.glucose.inRange == 175 && down.reviewed.glucose.low == -165)
        #expect(down.reviewed.edits == 0 && down.reviewed.referenceEdits == 1)
    }

    @Test("A higher severe-low count invalidates the combined goal even as target time and edits improve")  func veryLow() throws {
        let request = Replay(subject: 208, seed: 9101, method: .combined)
        let result = try request.joint(with: .original, archived: false)
        #expect(result.rise.meets && result.fall.fewer && !result.fall.meets && !result.meets)
        #expect(result.fall.fixed.glucose.inRange == 185 && result.fall.fixed.glucose.veryLow == 20)
        #expect(result.fall.reviewed.glucose.inRange == 145 && result.fall.reviewed.glucose.veryLow == 15)
        #expect(result.fall.reviewed.edits == 2 && result.fall.reviewed.referenceEdits == 3)
    }

    @MainActor @Test("Switching profiles cannot publish an eight-world result for the earlier selection")  func lifecycle() async throws {
        let owner = TrioAdaptComparison()
        func ready() async throws {
            let deadline = ContinuousClock.now.advanced(by: .seconds(180))
            while owner.working != nil, ContinuousClock.now < deadline {
                try await Task.sleep(for: .milliseconds(50))
            }
            try #require(owner.prepared && owner.working == nil)
        }
        owner.prepare(Replay())
        try await ready()
        owner.compareDirections(with: .ablation)
        #expect(owner.jointArm == .ablation)
        owner.prepare(Replay(subject: 6, seed: 4102))
        try await ready()
        #expect(owner.jointResults.isEmpty && owner.jointFailure == nil && owner.jointArm == nil)
        let main = owner.adaptive
        owner.compareDirections(with: .ablation)
        try await ready()
        let result = try #require(owner.jointResults[.ablation])
        #expect(result.meets && result.rise.fixed.glucose.inRange == 1580)
        #expect(owner.adaptive == main && owner.jointArm == nil && owner.jointFailure == nil)
        owner.prepare(Replay())
        #expect(owner.jointResults.isEmpty)
        owner.stop()
    }
}
