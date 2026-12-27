import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Prospective mixtures on delayed balance") struct ForecastPoolTests {
    typealias Pool = TrioAdapt.ForecastPool
    static let models = [1.45, 0.65, 1, 0.85, 1.15]

    @Test("An issued prediction cannot be replaced or scored twice") func chronology() throws {
        var pool = Pool(.pool)
        let before = pool.weights
        let first = try pool.issue(factors: Self.models)
        #expect(first.weights == before && pool.hours == 0)
        #expect(throws: Pool.Failure.expired) { try pool.issue(factors: Array(Self.models.reversed())) }
        let label = try Pool.Label(value: 0, weight: 1)
        let score = try pool.record(first, against: label)
        #expect(score.ticket == first && pool.hours == 1)
        #expect(pool.weights[0] > before[0] && pool.weights[1] < before[1])
        let updated = pool.weights
        #expect(throws: Pool.Failure.expired) { try pool.record(first, against: label) }
        let next = try pool.issue(factors: Self.models)
        #expect(throws: Pool.Failure.expired) { try pool.record(first, against: label) }
        #expect(next.weights == updated && pool.weights == updated)
    }

    @Test("The two endpoints, ties, symmetric exchange and the convex hull") func substitution() throws {
        for j in 0 ... 100 {
            let x = Double(j) / 100
            let all = [Double](repeating: x, count: 5)
            #expect(try Pool.combine(all, Pool.uniform) == x)
            let inputs = [0, x, 0.3, 0.89, 0.5]
            let a = try Pool.combine(inputs, Pool.uniform)
            let b = try Pool.combine(inputs.map { 1 - $0 }, Pool.uniform)
            #expect(abs(a + b - 1) < 1E-12)
            let single = try Pool.combine(inputs, [0, 1, 0, 0, 0])
            #expect(abs(single - x) < 1E-12)
        }
    }

    @Test("Every bounded label satisfies the weighted logarithmic inequality") func bound() throws {
        var strongest = -Double.infinity
        for j in 0 ... 100 {
            var pool = Pool(.pool)
            for k in 0 ... 100 {
                let ticket = try pool.issue(factors: Self.models)
                let label = try Pool.Label(value: Double(j) / 100, weight: Double(k) / 100)
                let score = try pool.record(ticket, against: label)
                strongest = max(strongest, score.loss - score.bound)
            }
        }
        #expect(strongest <= 1E-12)
    }

    @Test("A long run can reverse model preference. The uniform control never does.") func reversal() throws {
        var pool = Pool(.pool), other = Pool(.equal)
        var cumulative = 0.0, bill = 0.0
        for i in 0 ..< 192 {
            let t = try pool.issue(factors: Self.models)
            let u = try other.issue(factors: Self.models)
            let label = try Pool.Label(value: i < 96 ? 0 : 1, weight: 1)
            let score = try pool.record(t, against: label)
            _ = try other.record(u, against: label)
            cumulative += score.loss
            bill += score.bound
            #expect(cumulative <= bill + 1E-8)
            #expect(u.forecast == t.unweighted)
            #expect(u.weights == Pool.uniform)
            if i == 95 { #expect(pool.weights[0] > 0.5) }
        }
        #expect(pool.weights[1] > 0.5)
        #expect(throws: Pool.Failure.expired) { try pool.issue(factors: Self.models) }
        // The zero-loss path picks the first expert for 96 hours and the second for 96.
        let rate = 1.0 / 96
        let cost = -0.5 * (log(1.0 / 20) + 190 * log(1 - rate + rate / 5) + log(rate / 5))
        #expect(bill <= cost + 1E-8)
    }

    @Test("Hours with no activity carry no weight. Malformed inputs cannot alter the posterior.") func labels() throws {
        let blank = try Pool.Label(basal: 1, meal: 0, activity: 0, change: 5, sensitivity: 10)
        #expect(blank.weight == 0 && blank.loss(0.9) == 0)
        let measured = try Pool.Label(basal: 1, meal: 2, activity: 0.5, change: 25, sensitivity: 10)
        #expect(abs(measured.weight - 1.0 / 6) < 1E-12)
        #expect(abs(Pool.lower + measured.value * (Pool.upper - Pool.lower) - 1) < 1E-12)
        var pool = Pool(.pool)
        for value in [Double.nan, .infinity, -1.0, 2.0] {
            #expect(throws: Pool.Failure.invalid) { try Pool.Label(value: value, weight: 1) }
            #expect(throws: Pool.Failure.invalid) { try Pool.Label(value: 0, weight: value) }
            #expect(throws: Pool.Failure.invalid) { try pool.issue(factors: [1, 1, 1, 1, value]) }
        }
        #expect(throws: Pool.Failure.invalid) { try pool.issue(factors: [1]) }
        #expect(throws: Pool.Failure.invalid) { try Pool.combine(Self.models, [1]) }
        #expect(throws: Pool.Failure.invalid) {
            try Pool.Label(basal: 0, meal: 1, activity: 1, change: 0, sensitivity: 1)
        }
        #expect(pool.hours == 0 && pool.weights == Pool.uniform)
    }
}
