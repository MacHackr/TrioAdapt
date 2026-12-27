import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Delayed online quantiles") struct ForecastBandsTests {
    typealias Bands = TrioAdapt.ForecastBands

    @Test("Exact integer recurrences, ties and independent frozen control") func countLaw() throws {
        for method in Bands.Method.allCases {
            var state = Bands.State()
            let origin = state.issue(120)
            try state.score(origin, 90, steps: 12, method: method)
            try state.score(origin, 120, steps: 12, method: method)
            try state.score(origin, 150, steps: 12, method: method)
            #expect(state.n == 3 && state.below == 0 && state.underMiddle == 1 && state.above == 0)
            let after = state.issue(120)
            #expect(after.lower == (method == .onlineBand ? 90.6 : 90))
            #expect(after.middle == (method == .onlineBand ? 121 : 120))
            #expect(after.upper == (method == .onlineBand ? 149.4 : 150))
        }
    }

    @Test("The first 12 and 30 tickets are immutable and scored against their own event context") func delay() throws {
        var stream = Bands(.onlineBand)
        for t in 0 ... 32 {
            let item = try stream.ingest(120 + t % 2, event: t == 0)
            if t < 2 { #expect(item == nil) }
            let stats = stream.audit
            #expect(stats.cells[1].scored == max(0, t - 13))
            #expect(stats.cells[3].scored == max(0, t - 31))
            #expect(stats.cells[0].scored == 0 && stats.cells[2].scored == 0)
            if t >= 24 { #expect(item?.near.support == 0 && item?.far.support == 0) }
        }
        let cells = stream.audit.cells
        #expect(cells[1].issued == 22 && cells[3].issued == 22)
        #expect(cells[0].issued == 9 && cells[2].issued == 9)
        #expect(cells[3].lowerLoss == cells[3].fixedLowerLoss)
    }

    @Test("Profile changes, gaps, spikes and repeated values discard unresolved forecasts") func interruptions() throws {
        var clean = Bands(.onlineBand)
        for t in 0 ..< 100 { _ = try clean.ingest(120 + t % 2, event: t == 99) }
        for kind in 0 ... 3 {
            var stream = clean
            let last = kind == 3 ? 121 : kind == 2 ? 185 : 120
            if kind == 3 {
                for _ in 0 ..< 7 { _ = try stream.ingest(121, event: false) }
            }
            let rejected = try stream.ingest(kind == 1 ? nil : last, event: true, restart: kind == 0)
            #expect(rejected == nil)
            let audit = stream.audit
            #expect(audit.cells.map(\.dropped).reduce(0, +) == 42)
            #expect(audit.cells.allSatisfy { $0.pending == 0 && $0.issued == $0.scored + $0.dropped })
            if kind == 3 { #expect(try stream.ingest(last, event: true) == nil) }
            let first = kind == 2 ? 165 : 122
            if kind != 0 { _ = try stream.ingest(first, event: false) }
            _ = try stream.ingest(first + 1, event: false)
            let item = try #require(try stream.ingest(first + 2, event: false))
            #expect(item.near.support == 0 && item.far.support == 0)
            #expect(abs(item.near.upper - item.near.lower - 60) < 1E-10)
            #expect(stream.audit.segments == 2)
        }
    }

    @Test("Long alternating extremes keep the finite-delay bound, including crossings") func extremes() throws {
        for steps in [12, 30] {
            var state = Bands.State()
            var queue = [Bands.Triplet]()
            var crossings = 0
            for i in 0 ..< 24000 {
                if queue.count == steps {
                    try state.score(queue.removeFirst(), i % 6000 < 3000 ? 39 : 400, steps: steps, method: .onlineBand)
                }
                let prediction = state.issue(i % 6000 < 3000 ? 400 : 39)
                queue.append(prediction)
                if !prediction.ordered { crossings += 1 }
            }
            #expect(crossings > 0)
            #expect(state.n == 24000 - steps)
        }
    }

    @Test("Scoring is exhaustive and finite for a whole virtual trial") func full() throws {
        for method in Bands.Method.allCases {
            var stream = Bands(method)
            for t in 0 ..< TrioAdapt.length {
                _ = try stream.ingest(t % 499 == 0 ? nil : 120 + t % 9, event: t % 103 == 7, restart: t == 1245)
            }
            let a = stream.audit
            #expect(a.total == a.valid + a.warming + a.rejected)
            #expect(a.segments == 6 && a.rejected == 5 && a.warming == 12)
            #expect(a.cells.map(\.issued).reduce(0, +) == 2 * a.valid)
            for cell in a.cells {
                #expect(cell.scored + cell.pending + cell.dropped == cell.issued)
                #expect(cell.scored > 0 && cell.lowerLoss > 0 && cell.upperLoss > 0)
                if method == .staticBand {
                    #expect(cell.maxAbsolute == 150 && cell.crossed == 0)
                    #expect(cell.fixedLowerLoss == cell.lowerLoss && cell.fixedMiddleLoss == cell.middleLoss)
                    #expect(cell.fixedUpperLoss == cell.upperLoss)
                }
            }
            #expect(throws: Bands.Failure.invalid) { _ = try stream.ingest(120, event: false) }
        }
    }
}
