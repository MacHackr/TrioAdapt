import Testing
@testable import Trio

@Suite("TrioAdapt · Competing explanations") struct RegimePosteriorTests {
    typealias Posterior = TrioAdapt.RegimePosterior
    let parameters = TrioAdapt.RegimeParameters(index: 48, power: 0.45, onset: 48, brief: 6, sustained: 80, diffuse: false)
    let prior = [Int64](repeating: 0, count: 11)

    @Test("The first observation cannot distinguish duration before either process has had time to return")  func ambiguity() throws {
        var posterior = try #require(Posterior(parameters))
        let fixed = posterior.estimate
        #expect(abs(fixed.neutral - 0.96) < 1E-14)
        #expect(abs(fixed.change) < 1E-15)
        var logits = prior
        logits[7] = 46000
        try posterior.observe(logits: logits, count: 12, prior: prior, edit: 0)
        #expect(abs(posterior.estimate.sustained - posterior.estimate.brief) < 1E-14)
        #expect(posterior.estimate.change > 0)
        for _ in 0 ..< 20 { try posterior.observe(logits: logits, count: 12, prior: prior, edit: 0) }
        let estimate = posterior.estimate
        #expect(estimate.sustained > estimate.brief)
        #expect(estimate.up > 0.90)
        #expect(estimate.spread.isFinite && estimate.spread >= 0)
        #expect(abs(estimate.down + estimate.up + estimate.neutral - 1) < 1E-12)
    }

    @Test("Time-only updates retain no history after six unsupported hours")  func missing() throws {
        let start = try #require(Posterior(parameters))
        var state = start
        let dip = (0 ... 10).map { -Int64($0) * 9500 }
        for _ in 0 ..< 16 { try state.observe(logits: dip, count: 12, prior: prior, edit: 0) }
        #expect(state.estimate.change < 0)
        for _ in 0 ..< 5 { try state.observe(logits: nil, count: 7, prior: prior, edit: 0) }
        #expect(state.mass != start.mass)
        try state.observe(logits: nil, count: 0, prior: prior, edit: 0)
        #expect(state.mass == start.mass)
        var clean = start
        try state.observe(logits: dip, count: 8, prior: prior, edit: 0.11)
        try clean.observe(logits: dip, count: 8, prior: prior, edit: 0.11)
        #expect(state.mass == clean.mass)
    }

    @Test("Disabling a cause removes all of its mass and keeps a normalized distribution")  func ablations() throws {
        var slow = try #require(Posterior(parameters, method: .long))
        var zero = try #require(Posterior(parameters, method: .zero))
        for _ in 0 ..< 192 {
            try slow.observe(logits: prior, count: 12, prior: prior, edit: 0)
            try zero.observe(logits: prior, count: 12, prior: prior, edit: 0)
        }
        #expect(slow.estimate.brief == 0)
        #expect(zero.estimate.bias == 0)
        #expect(abs(slow.mass.reduce(0, +) - 1) < 1E-12)
        #expect(abs(zero.mass.reduce(0, +) - 1) < 1E-12)
        let bad = TrioAdapt.RegimeParameters(index: 48, power: 1, onset: 48, brief: 6, sustained: 80, diffuse: false)
        #expect(Posterior(bad) == nil)
    }

    @Test("An invalid hour does not advance, normalize or reset an existing state")  func invalid() throws {
        var state = try #require(Posterior(parameters))
        let before = state.mass
        for input in [(prior, 7, 0.0), ([], 12, 0.0), (prior, 12, .nan), ([Int64](repeating: .min, count: 11), 9, 0.0)] {
            #expect(throws: Posterior.Failure.invalidObservation) {
                try state.observe(logits: input.0, count: input.1, prior: prior, edit: input.2)
            }
        }
        #expect(state.mass == before)
    }
}
