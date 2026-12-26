import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Additional native Trio configurations")
struct DynamicReferenceTests {
    typealias TA = TrioAdapt
    let profile = TA.BenchProfile(TA.VirtualAdult.all[0])
    let origin = Date(timeIntervalSince1970: 1_767_222_000)

    func observation(_ i: Int, previous: TA.Receipt?, meal: Double = 0, cgm: Int = 150) -> TA.Observation {
        TA.Observation(
            time: origin.addingTimeInterval(Double(i) * 300), sensor: cgm, announcedGrams: meal * profile.gramsPerUnit,
            rescueGrams: 0, mealUnits: meal, profile: profile, active: nil, previous: previous
        )
    }

    @Test("Sliding sums agree with an independent, directly sliced series over eleven days")
    func amounts() throws {
        var ledger = TA.DoseHistory(profile: profile)
        let nominal = 1800 / profile.sensitivity
        var totals = Array(repeating: nominal, count: TA.day * 10)
        var received: [TA.Receipt] = []
        let weight = 0.35
        for i in 0 ..< 11 * TA.day {
            let meal = i % 76 == 0 ? 2.45 : 0
            let sample = observation(i, previous: received.last, meal: meal)
            let summary = try ledger.observe(sample, weight: 0.35)
            let tail = received.suffix(TA.day)
            let missing = TA.day - tail.count
            let left = missing == 0 ? (tail.first?.meal ?? 0) : 0
            let total = tail.reduce(0.0) { $0 + $1.total } + nominal * Double(missing) / Double(TA.day) + meal - left
            totals.append(total)
            if i % 47 == 0 || [1, 24, 25, 287, 288, 289, 2879, 2880, 2881].contains(i) {
                let latest = totals.suffix(25).reduce(0, +) / 25
                let full = totals.suffix(2880).reduce(0, +) / 2880
                let mix = weight * latest + (1 - weight) * full
                #expect(abs(Double(summary.currentTDD) - total) < 1E-8)
                #expect(abs(Double(summary.past2hoursAverage) - latest) < 1E-8)
                #expect(abs(Double(summary.average_total_data) - full) < 1E-8)
                #expect(abs(Double(summary.weightedAverage) - mix) < 1E-8)
            }
            received.append(TA.Receipt(
                hourly: Double(i % 41) / 20, micro: i % 16 == 4 ? 0.15 : 0, meal: meal
            ))
        }
    }

    @Test("A missing tick or contradictory receipt is never silently filled")
    func integrity() throws {
        var ledger = TA.DoseHistory(profile: profile)
        _ = try ledger.observe(observation(0, previous: nil, meal: 2), weight: 0.35)
        let item = TA.Receipt(hourly: 1, micro: 0, meal: 0)
        #expect(throws: DeterminationError.missingInputs) {
            _ = try ledger.observe(observation(2, previous: item), weight: 0.35)
        }
        #expect(throws: DeterminationError.missingInputs) {
            _ = try ledger.observe(observation(1, previous: item), weight: 0.35)
        }
    }

    @Test("Both full native formula paths affect the reported ratio")
    func nativeRatio() throws {
        var outputs: [Double] = []
        for sigmoid in [false, true] {
            var reference = TA.DynamicReference(sigmoid: sigmoid)
            var pump = TA.VirtualPump()
            for i in 0 ..< 4 {
                let sample = observation(i, previous: pump.receipt, cgm: 142 + i)
                let decision = try reference.decide(sample)
                _ = try pump.accept(decision, profile: profile, meal: 0)
                if i == 3 {
                    #expect(decision.state == .reference)
                    #expect((0.7 ... 1.2).contains(decision.factor))
                    outputs.append(decision.factor)
                }
            }
        }
        #expect(outputs.count == 2)
        #expect(outputs.first != outputs.last)
    }
}
