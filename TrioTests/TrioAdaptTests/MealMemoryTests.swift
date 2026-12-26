import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Previous synthetic meal responses") struct MealMemoryTests {
    typealias TA = TrioAdapt

    private struct Series {
        var memory = TA.MealMemory()
        var t = 0
        var latest: [Int] = []
        var calls = 0
        var scale = 1.0

        @discardableResult  mutating func tick(
            _ sensor: Int? = 120, grams: Double = 0, rescue: Bool = false,
            stop: Bool = false, missing: Bool = false, level: TA.MealLevel = .first
        ) throws -> TA.MealLevel {
            let profile = TA.BenchProfile(TA.VirtualAdult.all[0], scale: scale)
            let input = TA.Observation(
                time: TA.VirtualClock.baseline.addingTimeInterval(Double(t) * 300),
                sensor: sensor, announcedGrams: grams, rescueGrams: rescue ? 15 : 0,
                mealUnits: profile.mealInput(announcedGrams: grams), profile: profile, active: nil,
                previous: missing || t == 0 ? nil : .init(hourly: stop ? 0 : 1, micro: 0, meal: 0)
            )
            let previous = TA.BenchDecision(factor: 0.912, state: .adapting, uncertainty: 0.1)
            let result = try memory.advance(input, after: t == 0 ? nil : previous) { features in
                latest = features
                calls += 1
                return level
            }
            t += 1
            return result
        }
    }

    @Test("The current input is absent from its own history, a concurrent reading closes the preceding event")  func progression() throws {
        var series = Series()
        try series.tick(93, grams: 57, level: .second)
        #expect(series.latest.count == TA.MealMemory.count)
        #expect(series.latest.prefix(6) == [93, 57, 0, 1000, 0, -999])
        #expect(series.latest.dropFirst(22).allSatisfy { $0 == 0 })
        for i in 1 ... 59 {
            let level = try series.tick(i <= 24 ? 171 : 140, stop: i == 40)
            #expect(level == .nominal)
        }
        try series.tick(65, grams: 84, rescue: true)
        #expect(series.calls == 2)
        #expect(series.latest.prefix(6) == [65, 84, 1, 912, 100, -75])
        #expect(series.latest[6 ..< 14] == [24, 65, 140, 136, 1, 0, 1, 1])
        #expect(series.latest[22] == 1)
        #expect(series.latest[23 ..< 32] == [57, 2, 171, 65, 137, 1, 1, 1, 65])
        #expect(series.latest[23 ..< 32] == series.latest[32 ..< 41])
    }

    @Test("Short, incomplete and overlapping windows cannot be treated as full episodes")  func coverage() throws {
        for (length, missing, accepted) in [(41, 0, 0), (42, 4, 1), (42, 5, 0), (60, 6, 1), (60, 7, 0)] {
            var series = Series()
            try series.tick(grams: 25)
            for i in 1 ..< length { try series.tick(i <= missing ? nil : 120) }
            try series.tick(grams: 62)
            #expect(series.latest[22] == accepted)
        }
    }

    @Test("An earlier episode closes at five hours and the newest event counts twice")  func finiteMemory() throws {
        var series = Series()
        for grams in 51 ... 57 {
            try series.tick(grams: Double(grams))
            for _ in 1 ... 60 { try series.tick(100) }
            for _ in 1 ... 6 { try series.tick(43, rescue: true) }
        }
        #expect(series.latest[22] == 5)
        #expect(series.latest[23] == 56)
        #expect(series.latest[32] == (52 + 53 + 54 + 55 + 56 + 56) / 6)
        #expect(series.latest[26] == 100)
        #expect(series.latest[29] == 0)
        #expect(series.latest[12] == 6)
        #expect(series.latest[14] == 144)
    }

    @Test("Profile changes, missing receipts and time discontinuities clear the history")  func reset() throws {
        for fault in 0 ... 2 {
            var series = Series()
            try series.tick(grams: 40)
            for _ in 1 ... 60 { try series.tick(113) }
            if fault == 0 { series.t += 1 }
            if fault == 1 { series.scale = 1.1 }
            try series.tick(nil, grams: 45, missing: fault == 2)
            #expect(series.latest[22] == 0)
            #expect(series.latest[3 ... 5] == [1000, 0, -999])
            #expect(series.latest[6] == 0)
            #expect(series.latest[14] == 0)
        }
    }
}
