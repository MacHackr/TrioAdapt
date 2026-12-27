import Testing
@testable import Trio

@Suite("TrioAdapt · common appointment deadline") struct ReviewCertaintyTests {
    typealias TA = TrioAdapt
    typealias Timing = TA.ReviewCertainty

    private func check(_ event: TA.ReviewEvent, _ start: [Int?]) throws -> Timing.Entry {
        let values = start + Array(repeating: 100, count: TA.day - start.count)
        let record = TA.DisplayReview(id: 1, scheduled: true, event: event)
        return try Timing.Entry(record, values: values[...])
    }

    @Test("The first possible certainty can differ by 130 minutes for opposite changes") func forced() throws {
        let down = try check(.down, [39, 39, 39])
        #expect(down.certainMinutes == 140)
        #expect(down.directionMinutes == 1425)
        #expect(down.options(.sixHours).keep)
        #expect(!down.options(.coverage).keep)
        let up = try check(.up, Array(repeating: 190, count: 73))
        #expect(up.certainMinutes == 10 && up.directionMinutes == 10)
        #expect(up.options(.quarter).down)
        #expect(!up.options(.ten).down && !up.options(.ten).keep)
        let narrow = try check(.up, [54, 54] + Array(repeating: 181, count: 73))
        #expect(narrow.certainMinutes == 0)
        let near = try check(.stable, Array(repeating: 181, count: 72))
        #expect(near.options(.five).up && near.certainMinutes == 0)
        let untouched = try check(.stable, [70, 180])
        #expect(untouched.certainMinutes == 10)
        #expect(untouched.directionMinutes == nil)
        #expect(throws: TA.Replay.Failure.invalidSample) { try check(.down, [54, nil, 54]) }
        #expect(throws: TA.Replay.Failure.invalidSample) { try check(.up, [70, 180]) }
    }

    @Test("Unseen slots may all fail. An invalid value cannot advance the prefix.") func missing() throws {
        var prefix = Timing.Prefix()
        try prefix.record(nil)
        #expect(prefix.steps == 1)
        #expect(throws: TA.Replay.Failure.invalidSample) { try prefix.record(401) }
        #expect(prefix.steps == 1)
        for _ in 1 ... 27 { try prefix.record(nil) }
        #expect(prefix.outcomes(locked: false).offer)
        try prefix.record(nil)
        #expect(!prefix.outcomes(locked: false).offer)
        for _ in 29 ..< TA.day { try prefix.record(39) }
        #expect(prefix.outcomes(locked: false).keep)
        #expect(throws: TA.Replay.Failure.invalidSample) { try prefix.record(nil) }
    }

    @Test("All possible actions near the daily boundary are accounted for including missing values") func enumerate() throws {
        let elements: [Int?] = [nil, 39, 54, 70, 181]
        let suffixes = elements.flatMap { a in elements.flatMap { b in elements.map { [a, b, $0] } } }
        var groups = 0
        for n in [257, 258, 259, 260, 285] {
            for low in [0, 1, 2, 3, 10, 11, 12] {
                for high in [0, 64, 65, 66, 70, 71, 72, 73] {
                    let prefixValues: [Int?] = Array(repeating: 54, count: low) + Array(repeating: 181, count: high)
                    let clean: [Int?] = prefixValues + Array(repeating: 100, count: n - low - high)
                    let history: [Int?] = clean + Array(repeating: nil, count: TA.day - 3 - n)
                    var prefix = Timing.Prefix()
                    for value in history { try prefix.record(value) }
                    var up = false
                    var down = false
                    var keep = false
                    for tail in suffixes {
                        let count = n + tail.compactMap { $0 }.count
                        let l = low + tail.filter { ($0 ?? 70) < 70 }.count
                        let v = tail.filter { ($0 ?? 70) < 54 }.count
                        let h = high + tail.filter { ($0 ?? 70) > 180 }.count
                        if count < 260 {
                            keep = true
                        } else if l * 100 > 4 * count || v * 100 > count {
                            down = true
                        } else if h * 100 > 25 * count, l * 100 < count {
                            up = true
                        } else { keep = true }
                    }
                    let expected = Timing.Options(down: down, up: up, keep: keep)
                    let actual = prefix.outcomes(locked: false)
                    let reachable = try TA.ReviewBound(prefix: history, remaining: 3, locked: false)
                    #expect(actual == expected)
                    #expect(reachable.down == down && reachable.up == up)
                    #expect(!prefix.outcomes(locked: true).offer)
                    groups += 1
                }
            }
        }
        #expect(groups * suffixes.count == 35000)
    }

    @Test("The recorded daily example 006/4102 reverses the appointment ranking between 15 and 10 minutes") func example() throws {
        let trial = TA.Replay(subject: 6, seed: 4102, scenario: .up, policy: .standard)
        let adaptive = try Timing(trial.run(.adapt), policy: .standard)
        let baseline = try Timing(trial.run(.ablation), policy: .standard)
        #expect(adaptive.entries.map(\.certainMinutes) == [10, 10, 10, 10, 10])
        #expect(baseline.entries.map(\.certainMinutes) == [5, 10, 1440, 10, 10])
        #expect(adaptive.offers(.quarter) == 5 && baseline.offers(.quarter) == 4)
        #expect(adaptive.offers(.ten) == 0 && baseline.offers(.ten) == 2)
        #expect(adaptive.offers(.end) == 0 && baseline.offers(.end) == 1)
        for item in [baseline, adaptive] {
            let counts = Timing.Lead.allCases.map { item.offers($0) }
            #expect(counts == counts.sorted(by: >))
            #expect(counts.last == item.edits)
        }
        #expect(trial.supportsCertainty(with: .trio))
        #expect(trial.supportsCertainty(with: .ablation))
        #expect(!trial.supportsCertainty(with: .bound))
        var other = trial
        other.procedure = .notice
        #expect(!other.supportsCertainty(with: .trio))
        other.procedure = .deferral
        #expect(!other.supportsCertainty(with: .trio))
        other.procedure = .first
        other.policy = .fixed
        #expect(!other.supportsCertainty(with: .trio))
    }
}
