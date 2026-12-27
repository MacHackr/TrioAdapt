import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Hourly explanations on the virtual bench") struct RegimeHistoryTests {
    typealias TA = TrioAdapt

    @Test("The read-only observer leaves both entire feedback worlds unchanged", arguments: [
        false,
        true
    ])  func archive(memory: Bool) throws {
        let subject = try #require(TA.VirtualAdult.all.first { $0.number == 1 })
        let trial = TA.Trial(subject: subject, seed: 9994, scenario: memory ? .down : .gap, policy: .standard)
        let option = try #require(TA.RegimeResponse(15))
        let loop = TA.RegimeLoop(parameters: .selected, method: .joint, response: option, memory: memory)
        var progress = [Int]()
        let observed = try TA.RegimeHistory.simulate(loop, world: trial.world) { progress.append($0) }
        let direct = try loop.simulate(trial.world)
        let sameWorld = observed.samples == direct
        #expect(sameWorld)
        #expect(progress.count == 192)
        #expect(progress.last == TA.length)
        let output = try TA.Readout(samples: direct, history: observed.history)
        let points = observed.history.points
        #expect(points.count == 144)
        #expect(points.filter { $0.phase == .edited }.map(\.step) == output.edits)
        #expect(observed.history.point(at: -1) == nil)
        #expect(observed.history.point(at: 0) == observed.history.point(at: 11))
        #expect(observed.history.point(at: 12) == points[1])
        #expect(observed.history.point(at: TA.Readout.count - 1) == points.last)
        #expect(observed.history.point(at: TA.Readout.count) == nil)
        if !memory {
            #expect(points.contains { $0.phase == .missing })
        }
        let shortened = TA.RegimeHistory(points: Array(points.dropLast()))
        #expect(throws: TA.Replay.Failure.incomplete) { try TA.Readout(samples: direct, history: shortened) }
        var mismatched = output.factors
        mismatched[10] += 0.02
        #expect(throws: TA.Replay.Failure.invalidSample) {
            try observed.history.validate(factors: mismatched, edits: output.edits)
        }
    }

    @Test("Only normalized distributions are shown. A bundled reference cannot inject a history.")  func scope() throws {
        func point(_ neutral: Double, observations: Int = 12) -> TA.RegimeHistory.Point {
            let estimate = TA.RegimePosterior.Estimate(
                bias: 0, change: 0, spread: 0.10, down: 0.1, neutral: neutral, up: 0.3,
                brief: 0.1, sustained: 0.3
            )
            return TA.RegimeHistory.Point(
                step: 0, estimate: estimate, observations: observations, phase: .updated, factor: 1
            )
        }
        #expect(point(0.6).valid)
        #expect(!point(0.7).valid)
        #expect(!point(0.6, observations: 7).valid)
        #expect(!point(.nan).valid)
        let fake: [String: Any] = [
            "cgm": [120], "factors": [1.0], "preFactor": 1.0, "edits": [Int](),
            "rescueCount": 0, "history": ["points": [1, 2, 3]]
        ]
        let data = try JSONSerialization.data(withJSONObject: fake)
        let result = try JSONDecoder().decode(TA.Readout.self, from: data)
        #expect(result.history == nil)
        #expect(throws: TA.Replay.Failure.incomplete) { try result.validate() }
    }
}
