import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Prospective closed-loop observer") struct PoolControllerTests {
    typealias TA = TrioAdapt
    typealias Pool = TrioAdapt.ForecastPool

    func sample(
        _ step: Int, scale: Double = 1, missing: Bool = false, previous: Bool = true,
        high: Bool = false, offset: Double = 0
    ) -> TA.Observation {
        let p = TA.BenchProfile(TA.VirtualAdult.all[0], scale: scale)
        let sensor = (high ? 150 : 120) + (step * 3) % 7
        return TA.Observation(
            time: TA.VirtualClock.baseline.addingTimeInterval(Double(step) * 300 + offset),
            sensor: missing ? nil : sensor, announcedGrams: 0, rescueGrams: 0,
            mealUnits: 0, profile: p, active: nil,
            previous: step > 0 && previous ? TA.Receipt(hourly: p.hourly, micro: 0, meal: 0) : nil
        )
    }

    @Test("The current label cannot reach the preceding ticket") func predictThenMeasure() throws {
        var a = TA.PoolObserver(.pool)
        for t in 0 ..< 14 {
            try a.ingest(sample(t))
            #expect(a.last == nil)
        }
        var b = a
        try a.ingest(sample(14))
        try b.ingest(sample(14, high: true))
        let x = try #require(a.last)
        let y = try #require(b.last)
        #expect(x.score.ticket == y.score.ticket && x.score.label != y.score.label)
        #expect(x.score.ticket.hour == 0 && x.next.hour == 1)
        #expect(x.score.ticket.weights == Pool.uniform)
        for t in 15 ... 26 { try a.ingest(sample(t)) }
        let next = try #require(a.last)
        #expect(next.score.ticket == x.next)
        #expect(a.progress == 0 && next.segment == 0)
    }

    @Test("Gaps, profile changes and absent receipts terminate pending hours") func interrupt() throws {
        var base = TA.PoolObserver(.pool)
        for t in 0 ... 32 { try base.ingest(sample(t)) }
        #expect(base.progress == 6)
        for test in 0 ... 3 {
            var a = base
            let scale = test == 1 ? 1.1 : 1.0
            let t = test == 3 ? 36 : 33
            try a.ingest(sample(t, scale: scale, missing: test == 0, previous: test != 2))
            #expect(a.progress == 0 && a.segment == 1 && a.last == nil)
            #expect(a.signal == TA.RegimeSignal())
            let due = t + (test == 0 || test == 2 ? 15 : 14)
            for i in t + 1 ... due {
                try a.ingest(sample(i, scale: scale))
                if i < due { #expect(a.last == nil) }
            }
            let first = try #require(a.last)
            #expect(first.score.ticket.hour == 0 && first.segment == 1)
            #expect(first.score.ticket.weights == Pool.uniform)
            #expect(first.score.ticket.inputs == Array(repeating: first.score.ticket.inputs[0], count: 5))
        }
        #expect(throws: Pool.Failure.invalid) { try base.ingest(sample(32)) }
    }

    @Test("Identical intervals and data produce identical decisions at unrelated dates") func shift() throws {
        for method in Pool.Method.allCases {
            var a = TA.PoolController(method)
            var b = TA.PoolController(method)
            var updates = 0
            for index in 0 ..< 240 {
                let left = try a.decide(sample(index))
                let right = try b.decide(sample(index, offset: 812_345))
                #expect(left == right && a.last == b.last)
                #expect((0.65 ... 1.45).contains(left.factor))
                if let result = a.last {
                    #expect(result.score.ticket.hour == updates)
                    if method == .equal { #expect(result.next.weights == Pool.uniform) }
                    updates += 1
                }
            }
            #expect(updates == 19)
        }
    }
}
