import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Paired virtual worlds") struct PairedGlucoseTests {
    typealias TA = TrioAdapt
    typealias Study = TA.PairedGlucose

    @Test("An intact history distinguishes unbroken, late recovery and an unobserved endpoint") func windows() throws {
        var series = Array(repeating: 0, count: 72)
        for i in 0 ..< 14 { series[i] = 11 }
        let clear = try Study.Clock(series, limit: .standard)
        #expect(clear.permanent == 0)
        #expect(clear.firstPass == 72)
        series[14] = 11
        let last = try Study.Clock(series, limit: .standard)
        #expect(last.permanent == nil)
        #expect(last.violations == 1)
        #expect(last.firstPass == nil)
        let recovered = try Study.Clock(series + [10], limit: .standard)
        #expect(recovered.permanent == 73)
        #expect(!recovered.relapse)
        let again = try Study.Clock(Array(repeating: 10, count: 72) + series, limit: .standard)
        #expect(again.relapse)
        #expect(again.lastMiss == 144)
        #expect(again.permanent == nil)
        #expect(throws: TA.Replay.Failure.invalidSample) { try Study.Clock([10], limit: .narrow) }
        #expect(throws: TA.Replay.Failure.invalidSample) { try Study.Clock(series + [-1], limit: .wide) }
    }

    private struct Example {
        let subject: Int
        let seed: UInt64
        let scenario: TA.Scenario
        let procedure: TA.Replay.Procedure
        let clocks: [Int?]
        let misses, inRange, stableInRange: Int
        let response, back: Int?
        let distance: Double

        init(
            _ subject: Int, _ seed: UInt64, _ scenario: TA.Scenario, _ procedure: TA.Replay.Procedure,
            _ clocks: [Int?], _ misses: Int, _ inRange: Int, _ stableInRange: Int,
            _ response: Int?, _ back: Int?, _ distance: Double
        ) {
            self.subject = subject
            self.seed = seed
            self.scenario = scenario
            self.procedure = procedure
            self.clocks = clocks
            self.misses = misses
            self.inRange = inRange
            self.stableInRange = stableInRange
            self.response = response
            self.back = back
            self.distance = distance
        }
    }

    @Test("Six sealed TA-13 examples cover both model families and every profile group") func published() throws {
        // Times in the paired measurement CSVs are completed steps of five minutes.
        let cases: [Example] = [
            .init(3, 4101, .up, .first, [nil, 1187, 0], 251, 1718, 1724, 180, nil, 4.659143518518518),
            .init(7, 4103, .pulseDown, .first, [205, 191, 141], 119, 1438, 1438, 168, 168, 2.527083333333333),
            .init(101, 8101, .down, .combined, [nil, nil, nil], 1368, 1534, 1537, 192, nil, 15.058449074074074),
            .init(202, 9101, .pulseUp, .regime, [444, 219, 0], 147, 1174, 1165, nil, 72, 2.6625),
            .init(305, 9201, .down, .memory, [nil, nil, nil], 1425, 1595, 1687, 156, nil, 15.799768518518519),
            .init(403, 9301, .pulseDown, .regimeMemory, [301, 182, 0], 110, 1374, 1393, nil, 142, 3)
        ]
        for c in cases {
            var choice = TA.Replay(subject: c.subject, seed: c.seed, scenario: c.scenario)
            choice.procedure = c.procedure
            let counterfactual = try #require(choice.undisturbed)
            #expect(counterfactual.scenario == .stable)
            #expect(counterfactual.procedure == c.procedure)
            #expect(counterfactual.seed == c.seed)
            #expect(counterfactual.subject == c.subject)
            let a = try choice.run(.adapt)
            let b = try counterfactual.run(.adapt)
            let result = try Study(selection: choice, changed: a, stable: b)
            #expect(Study.Limit.allCases.map { result.clock($0).permanent } == c.clocks)
            #expect(result.clock(.standard).violations == c.misses)
            #expect(result.changed.inRange == c.inRange)
            #expect(result.stable.inRange == c.stableInRange)
            #expect(result.responseMinutes == c.response.map { $0 * 5 })
            #expect(result.returnMinutes == c.back.map { $0 * 5 })
            #expect(abs(result.averageDistance - c.distance) < 1E-12)
            #expect(result.blocks.count == 24)
            #expect(result.blocks.last?.endHour == 144)
            let included = result.blocks.dropFirst(c.scenario.isTemporary ? 4 : 0)
            #expect(included.reduce(0) { $0 + $1.changed.low } == result.changed.low)
            #expect(included.reduce(0) { $0 + $1.stable.veryLow } == result.stable.veryLow)
            #expect(result.changed.count == (c.scenario.isTemporary ? 5 : 6) * TA.day)
        }
    }

    @Test("There is no matched clock for scheduled changes, gaps, stress or incomplete pairs") func boundaries() throws {
        let base = TA.Replay()
        #expect(base.pairedArms == [.adapt, .ablation, .trio])
        var choice = base
        choice.procedure = .regimeMemory
        #expect(choice.pairedArms == [.adapt, .memory, .commonRegime, .trio])
        choice.procedure = .gaps
        #expect(choice.undisturbed == nil)
        #expect(choice.pairedArms.isEmpty)
        #expect(TA.Replay(policy: .standard).undisturbed == nil)
        #expect(TA.Replay(scenario: .stable).undisturbed == nil)
        #expect(TA.Replay(seed: 5101, scenario: .reverse).undisturbed == nil)
        #expect(TA.Replay(subject: 0).undisturbed == nil)
        #expect(TA.Replay(method: .calibrated).undisturbed == nil)
        let earlier = try #require(base.undisturbed)
        let good = try earlier.run(.adapt)
        let bad = try TA.Replay(seed: 5101, scenario: .gap).run(.adapt)
        #expect(throws: TA.Replay.Failure.self) { try Study(selection: base, changed: bad, stable: good) }
        #expect(throws: TA.Replay.Failure.invalidSample) { try Study(selection: choice, changed: good, stable: good) }
    }
}
