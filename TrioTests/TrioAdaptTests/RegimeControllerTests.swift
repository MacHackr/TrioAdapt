import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Virtual regime intervention") struct RegimeControllerTests {
    typealias TA = TrioAdapt

    private func tracker() throws -> TA.RegimeTracker {
        var bias = [Int64](repeating: 0, count: 11)
        bias[7] = 9_000_000_000_000
        let observation = TA.RegimeEvidence(
            gain: Array(repeating: 1, count: 25), offset: Array(repeating: 0, count: 25),
            w1: Array(repeating: 0, count: 600), b1: Array(repeating: 0, count: 24),
            w2: Array(repeating: 0, count: 264), b2: bias,
            table: Array(repeating: 0, count: 801), logPrior: Array(repeating: -24000, count: 11)
        )
        let params = TA.RegimeParameters(index: 96, power: 1, onset: 48, brief: 6, sustained: 80, diffuse: false)
        return try TA.RegimeTracker(
            classifier: #require(observation), posterior: #require(TA.RegimePosterior(params, method: .zero)),
            response: #require(TA.RegimeResponse(0))
        )
    }

    private func sample(_ tick: Int, scale: Double = 1, missing: Bool = false) -> TA.Observation {
        let p = TA.BenchProfile(TA.VirtualAdult.all[0], scale: scale)
        return TA.Observation(
            time: TA.VirtualClock.baseline.addingTimeInterval(Double(tick * 300)),
            sensor: missing ? nil : 120 + tick % 5, announcedGrams: 0, rescueGrams: 0, mealUnits: 0,
            profile: p, active: nil, previous: tick == 0 ? nil : TA.Receipt(hourly: p.hourly, micro: 0, meal: 0)
        )
    }

    @Test("An edit clears the planning signal and requires new evidence")  func editing() throws {
        var input = try tracker()
        for tick in 0 ..< 36 { try input.ingest(sample(tick)) }
        #expect(input.signal.factor == 1)
        #expect(input.supported == 2)
        for tick in 36 ..< 48 { try input.ingest(sample(tick)) }
        #expect(input.signal.factor > 1)
        #expect(input.signal.factor <= 1.055)
        try input.ingest(sample(48, scale: 1.1))
        #expect(input.signal == TA.RegimeSignal())
        #expect(input.supported == 0)
        #expect(input.estimate.up > 0.9)
        for tick in 49 ..< 84 { try input.ingest(sample(tick, scale: 1.1)) }
        #expect(input.signal.factor == 1)
        #expect(input.supported == 2)
        try input.ingest(sample(84, scale: 1.1))
        #expect(input.supported == 3)
    }

    @Test("Missing data cannot accumulate unsupported adaptations")  func waiting() throws {
        var input = try tracker()
        for tick in 0 ... 72 { try input.ingest(sample(tick)) }
        let prior = input.signal.factor
        #expect(prior > 1)
        for tick in 73 ... 132 { try input.ingest(sample(tick, missing: true)) }
        #expect(input.signal.factor == prior)
        #expect(input.signal.uncertainty == 0.22)
        for tick in 133 ... 144 { try input.ingest(sample(tick, missing: true)) }
        #expect(input.missing == 6)
        #expect(input.signal.factor == 1)
        try input.ingest(sample(150))
        #expect(input.signal == TA.RegimeSignal())
        #expect(input.missing == 0)
    }

    @Test("Every tested response preserves the hourly constraints and the low override")  func bounded() throws {
        #expect(TA.RegimeResponse(-1) == nil)
        #expect(TA.RegimeResponse(36) == nil)
        for number in 0 ..< 36 {
            let rule = try #require(TA.RegimeResponse(number))
            let up = TA.RegimePosterior.Estimate(
                bias: 0.18, change: 0.36, spread: 0.06, down: 0, neutral: 0, up: 1, brief: 0, sustained: 1
            )
            #expect(rule.update(1, estimate: up, edit: 0, minimum: 120) == 1.055)
            #expect(rule.update(1, estimate: up, edit: 0, minimum: 93) == 1)
            #expect(rule.update(1.38, estimate: up, edit: 0, minimum: 77) == 1)
            #expect(rule.update(1.44, estimate: up, edit: -0.5, minimum: 120) == 1.45)
            #expect(rule.update(0.66, estimate: up, edit: 1.5, minimum: 120) == 0.65)
        }
    }
}
