import Testing
@testable import Trio

@Suite("TrioAdapt · Observed low runs in the phone timeline") struct LowSpansTests {
    typealias Runs = TrioAdapt.LowSpans

    @Test("Exact thresholds, missing samples and the first minimum in tied runs") func thresholds() throws {
        let cgm: [Int?] = [70, 69, 54, 53, nil, 54, 53, 53, 70, 60]
        let all = Runs(cgm, threshold: .low)
        let deep = Runs(cgm, threshold: .veryLow)
        #expect(all.observed == 9 && all.minutes == 35 && all.episodes == 2)
        #expect(all.longest == 0 && all.longestMinutes == 15)
        #expect(all.percentage == 700.0 / 9.0)
        #expect(all.spans.map(\.samples) == [1 ..< 4, 5 ..< 8, 9 ..< 10])
        #expect(all.spans.map(\.minimum) == [53, 53, 60])
        #expect(all.spans.map(\.nadir) == [3, 6, 9])
        #expect(deep.longest == 1 && deep.longestMinutes == 10)
        #expect(deep.episodes == 0 && deep.minutes == 15)
        #expect(deep.spans.map(\.samples) == [3 ..< 4, 6 ..< 8])
        #expect(all.previous(before: 2) == nil && all.next(after: 2) == 1)
        #expect(all.previous(before: 4) == 0 && all.next(after: 4) == 1)
        #expect(all.containing(4) == nil && all.containing(3) == 0)
        #expect(all.previous(before: 9) == 1 && all.next(after: 9) == nil)
        #expect(all.containing(7) == 1 && all.containing(9) == 2)
    }

    @Test("One run crossing an evaluation-day boundary navigates to the correct shifted clock") func clock() throws {
        var cgm = [Int?](repeating: 100, count: TrioAdapt.Readout.count)
        for i in 286 ... 289 { cgm[i] = 62 }
        cgm[288] = 50
        let all = Runs(cgm, threshold: .low)
        let span = try #require(all.spans.first)
        #expect(all.spans.count == 1 && all.episodes == 1 && all.minutes == 20)
        let first = Runs.Position(span.start, startMinute: 123)
        let last = Runs.Position(span.end, startMinute: 123)
        #expect(first.dayIndex == 0 && first.minute == 1430 && first.clock == "01:53")
        #expect(last.dayIndex == 1 && last.minute == 5 && last.clock == "02:08")
        let nadir = Runs.Position(span.nadir, startMinute: 123)
        #expect(nadir.dayIndex == 1 && nadir.minute == 0 && nadir.clock == "02:03")
        for i in cgm.indices {
            let at = Runs.Position(i, startMinute: 123)
            let day = TrioAdapt.DisplayDay(at.dayIndex, startMinute: 123)
            if day.index(at: at.minute) != i || day.clock(at: at.minute) != at.clock {
                Issue.record("Clock did not round-trip at step \(i)")
                return
            }
        }
        #expect(Runs.Position(-1, startMinute: 0).clock == "00:00")
        #expect(Runs.Position(Int.max, startMinute: 0).clock == "23:55")
    }

    @Test("All low, none low, no observations and a span interrupted by a single gap") func edges() {
        let none = Runs([nil, nil], threshold: .low)
        #expect(none.observed == 0 && none.percentage == nil && none.longest == nil)
        #expect(none.longestMinutes == 0 && none.episodes == 0)
        let clean = Runs([70, nil, 180], threshold: .low)
        #expect(clean.observed == 2 && clean.percentage == 0 && clean.spans.isEmpty)
        let full = Runs(Array(repeating: 39, count: TrioAdapt.Readout.count), threshold: .veryLow)
        #expect(full.longestMinutes == 8640 && full.episodes == 1 && full.percentage == 100)
        let broken = Runs([40, 40, nil, 40, 40], threshold: .veryLow)
        #expect(broken.episodes == 0 && broken.longestMinutes == 10 && broken.minutes == 20)
    }

    @Test("Exhaustive agreement with splitting on every non-low or missing sample") func exhaustive() {
        let alphabet: [Int?] = [nil, 53, 54, 69, 70]
        var total = 0
        func visit(_ input: [Int?]) {
            for threshold in Runs.Threshold.allCases {
                let runs = Runs(input, threshold: threshold)
                let truth = input.indices.split { (input[$0] ?? 400) >= threshold.rawValue }
                let ranges = truth.map { $0.startIndex ..< $0.endIndex }
                let most = truth.map(\.count).max() ?? 0
                guard runs.spans.map(\.samples) == ranges, runs.episodes == truth.filter({ $0.count >= 3 }).count,
                      runs.longestMinutes == most * 5, runs.longest == truth.firstIndex(where: { $0.count == most }),
                      runs.minutes == truth.reduce(0, { $0 + 5 * $1.count }),
                      runs.observed == input.compactMap({ $0 }).count
                else {
                    Issue.record("Disagreement for \(input) under \(threshold.rawValue)")
                    return
                }
                total += 1
            }
            if input.count < 6 { for value in alphabet { visit(input + [value]) } }
        }
        visit([])
        #expect(total == 39062)
    }
}
