import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Forecast search measurements")
struct ForecastSearchTests {
    typealias TA = TrioAdapt
    typealias Search = TA.ForecastSearch

    @Test("The two stages have immutable, disjoint inputs")
    func matrix() throws {
        for (stage, count, seeds) in [(1, 42, [UInt64(9011)]), (2, 504, [9021, 9022, 9023])] {
            let matrix = try Search.matrix(stage: stage)
            #expect(matrix.count == count)
            #expect(Set(matrix.map(\.number)) == [1, 2, 901, 902, 903, 904])
            #expect(Set(matrix.map(\.seed)) == Set(seeds))
            #expect(Set(matrix.map { "\($0.number)-\($0.seed)-\($0.scenario)-\($0.policy)" }).count == count)
            if stage == 1 { #expect(matrix.allSatisfy { $0.policy == .fixed }) }
        }
        for stage in [-1, 0, 3] {
            #expect(throws: TA.Metabolism.Failure.self) { try Search.matrix(stage: stage) }
        }
    }

    @Test("All 513 candidates are distinct, including the pilot")
    func parameters() throws {
        let options = try (0 ... 512).map(Search.candidate)
        #expect(options.first == TA.ForecastOptions())
        let encoder = JSONEncoder()
        encoder.outputFormatting = .sortedKeys
        let serialized = try options.map { try encoder.encode($0) }
        #expect(Set(serialized).count == 513)
        #expect(options[1].change.pressure == 0.26)
        #expect(options[1].change.span == 5)
        #expect(Set(options.map(\.change.span)) == Set(3 ... 10))
        for index in [-2, -1, 513] {
            #expect(throws: TA.Metabolism.Failure.self) { try Search.candidate(index) }
        }
    }

    @Test("Only complete windows count, including a nonzero slice offset")
    func detection() {
        var series = Array(repeating: 1.0, count: 170)
        for i in 100 ..< 158 { series[i] = 1.125 }
        #expect(Search.first(series[87...]) { $0 > 1 } == 72)
        #expect(Search.first(series[100...]) { $0 > 1 } == nil)
        #expect(Search.first(series[101...]) { $0 > 1 } == nil)
        #expect(Search.first(series[40...]) { $0 > 1 } == 118)
        series[157] = 1
        #expect(Search.first(series[...]) { $0 > 1 } == nil)
    }

    @Test("Unreached changes are censored and brief detections are not rewarded")
    func censoring() throws {
        let neutral = Array(repeating: 1.0, count: 6 * TA.day)
        let elevated = Array(repeating: 1.13, count: 6 * TA.day)
        func result(_ scenario: TA.Scenario, _ values: [Double]) throws -> Search.Row {
            var row = Search.Row(subject: 1, seed: 9011, scenario: scenario.rawValue, policy: "fixed")
            try Search.timing(&row, ratios: values, scenario: scenario)
            return row
        }
        #expect(try result(.down, neutral).reactionSteps == 1728)
        #expect(try result(.reverse, neutral).reactionSteps == 864)
        #expect(try result(.pulseUp, neutral).reactionSteps == 288)
        #expect(try result(.pulseUp, neutral).returnSteps == 72)
        #expect(try result(.pulseUp, elevated).returnSteps == 1440)
        #expect(try result(.briefUp, elevated).reactionSteps == 0)
        #expect(try result(.briefUp, elevated).returnSteps == 1656)
        #expect(try result(.unannounced, elevated).falseShift == 1)
        #expect(try result(.unannounced, neutral).falseShift == 0)
        #expect(throws: TA.Metabolism.Failure.self) { try result(.bias, [1]) }
    }

    @Test("Measurable coverage, matched stimuli and event counts agree with the trace")
    func totals() throws {
        let trial = try TA.ForecastTraining(number: 901, seed: 9002, scenario: .gap, policy: .standard)
        func score(_ controller: TA.PredictiveController) throws -> Search.Row {
            let samples = try trial.run(controller)
            let assessed = samples.dropFirst(TA.warmup)
            let row = try Search.score(samples, trial: trial)
            #expect(row.observed == 6 * 20 * TA.hour)
            #expect(row.dayTwo == 20 * TA.hour)
            #expect(row.low == assessed.compactMap(\.sensor).filter { $0 < 70 }.count)
            #expect(row.veryLow == assessed.compactMap(\.sensor).filter { $0 < 54 }.count)
            #expect(row.modelLow == assessed.filter { $0.plasma < 70 }.count)
            #expect(row.modelVeryLow == assessed.filter { $0.plasma < 54 }.count)
            #expect(row.edits == 0 && row.prevented == 0)
            #expect(row.falseShift == 0 && row.reactionSteps == 0 && row.returnSteps == 0)
            #expect(throws: TA.Metabolism.Failure.self) { try Search.score(Array(assessed), trial: trial) }
            return row
        }
        let a = try score(.init(learning: true))
        let b = try score(.init(experiment: .combined, options: .init()))
        #expect(!a.tape.isEmpty)
        #expect(a.tape == b.tape)
    }
}
