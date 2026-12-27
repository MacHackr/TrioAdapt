import Testing
@testable import Trio

@Suite("TrioAdapt · Bounded integer evidence") struct RegimeEvidenceTests {
    private func fixture(
        gain: Int64 = 1_000_000, table: [Int64]? = nil, prior: Int64 = -24000,
        first: Int64 = 1_000_000, last: Int64 = 1_000_000
    ) -> TrioAdapt.RegimeEvidence? {
        var a = [Int64](repeating: 0, count: 25 * 24)
        var b = [Int64](repeating: 0, count: 24 * 11)
        var bias = [Int64](repeating: 0, count: 11)
        a[0] = first
        b[0] = last
        bias[1] = -50_000_000
        bias[2] = 50_000_000
        return TrioAdapt.RegimeEvidence(
            gain: Array(repeating: gain, count: 25), offset: Array(repeating: 0, count: 25),
            w1: a, b1: Array(repeating: 0, count: 24), w2: b, b2: bias,
            table: table ?? (0 ... 800).map { Int64($0) * 1000 },
            logPrior: Array(repeating: prior, count: 11)
        )
    }

    @Test("Check signed ties, interpolation and matrix order")  func arithmetic() throws {
        let evidence = try #require(fixture())
        for (x, y) in [(0, 0), (50, 5), (10000, 1000), (-50, -5), (-9999, -1000), (120_000, 5000)] {
            var features = Array(repeating: -1, count: 25)
            features[0] = x
            let prediction = try #require(evidence.logits(features))
            #expect(prediction.count == 11)
            #expect(prediction[0] == Int64(y))
            #expect(prediction[1] == -1)
            #expect(prediction[2] == 1)
            #expect(prediction.last == 0)
        }
    }

    @Test("Reject invalid dimensions, signs, table order, range and overflow attempts")  func malformed() throws {
        #expect(fixture(gain: 0) == nil)
        #expect(fixture(first: .min) == nil)
        #expect(fixture(last: .max) == nil)
        #expect(fixture(prior: 1) == nil)
        #expect(fixture(table: []) == nil)
        var table = Array(repeating: Int64(0), count: 801)
        table[330] = 1
        #expect(fixture(table: table) == nil)
        let model = try #require(fixture())
        #expect(model.logits(Array(repeating: 0, count: 24)) == nil)
        #expect(model.logits(Array(repeating: Int.min, count: 25)) == nil)
        #expect(model.logits(Array(repeating: 120_001, count: 25)) == nil)
    }
}
