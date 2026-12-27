import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Hourly causal observations") struct RegimeWindowTests {
    typealias TA = TrioAdapt

    private func reading(
        _ step: Int, sensor: Int?, food: Double = 0, rescue: Double = 0, received: Bool = true,
        scale: Double = 1, totalOverride: Double? = nil
    ) -> TA.Observation {
        let p = TA.BenchProfile(TA.VirtualAdult.all[0], scale: scale)
        let rate = TA.BenchProfile(TA.VirtualAdult.all[0]).hourly
        return TA.Observation(
            time: TA.VirtualClock.baseline.addingTimeInterval(Double(step) * 300),
            sensor: sensor, announcedGrams: food, rescueGrams: rescue, mealUnits: p.mealInput(announcedGrams: food),
            profile: p, active: nil,
            previous: received && step > 0 ? TA.Receipt(hourly: totalOverride ?? rate, micro: 0, meal: 0) : nil
        )
    }

    private func completed(_ inputs: [TA.Observation]) -> [TA.RegimeBlock] {
        var window = TA.RegimeWindow()
        var blocks = [TA.RegimeBlock]()
        for input in inputs {
            if case let .closed(block) = window.ingest(input) { blocks.append(block) }
        }
        return blocks
    }

    @Test("The current announcement belongs to the next hour") func landmark() throws {
        let a = (0 ... 24).map { reading($0, sensor: 108 + $0) }
        var b = a
        b[12] = reading(12, sensor: 120, food: 55, rescue: 15, scale: 1.1)
        for t in 13 ... 24 { b[t] = reading(t, sensor: 108 + t, scale: 1.1) }
        #expect(completed(Array(a.prefix(12))).isEmpty)
        let origin = completed(a)
        let edited = completed(b)
        try #require(origin.count == 2 && edited.count == 2)
        #expect(origin[0] == edited[0])
        #expect(origin[1] != edited[1])
        try #require(edited[0].eligible && edited[1].eligible)
        #expect(edited[0].features[11] == 0)
        #expect(edited[1].features[11] > 0)
        #expect(edited[1].features[12] == 10000)
        #expect(edited[0].minimum == 109)
        #expect(edited[0].features[6] == 2400)
        #expect(edited[0].features[9] == 1000)
        #expect(edited[0].features[19] == 0)
    }

    @Test("A skipped sensor interval never becomes a fabricated point") func gaps() throws {
        for missing in 0 ... 7 {
            let inputs = (0 ... 12).map { t in
                reading(t, sensor: (3 ..< 3 + missing).contains(t) ? nil : 120 + 2 * t)
            }
            let block = try #require(completed(inputs).first)
            #expect(block.observations == 12 - missing)
            #expect(block.eligible == (missing <= 4))
            if block.eligible {
                #expect(block.features[6] == 4800)
                #expect(block.features[9] == 2000)
            }
        }
        let mixed = (0 ... 12).map { reading($0, sensor: 100 + $0, scale: $0 > 8 ? 0.9 : 1) }
        let invalid = try #require(completed(mixed).first)
        #expect(invalid.observations == 12)
        #expect(!invalid.eligible)
    }

    @Test("Invalid signal values and a stale repeated value lose support") func invalid() throws {
        let frozen = completed((0 ... 12).map { reading($0, sensor: 104) })
        #expect(frozen.first?.observations == 7)
        #expect(frozen.first?.eligible == false)
        let overflow = (0 ... 12).map { reading($0, sensor: $0 == 6 ? Int.min : 120 + $0) }
        #expect(completed(overflow).first?.observations == 10)
        let interrupted = (0 ... 24).map { reading($0, sensor: 100 + $0, received: $0 != 5) }
        #expect(completed(interrupted).count == 1)
        #expect(completed(interrupted).first?.minimum == 106)
        var window = TA.RegimeWindow()
        #expect(window.ingest(reading(0, sensor: 110)) == .open)
        #expect(window.ingest(reading(2, sensor: 112)) == .interrupted)
        #expect(window.ingest(reading(3, sensor: 112, totalOverride: .nan)) == .interrupted)
        #expect(window.ingest(reading(4, sensor: 112, totalOverride: -0.5)) == .interrupted)
    }

    @Test("A change of the final past receipt matters before later samples exist") func receipt() throws {
        var block = (0 ... 12).map { reading($0, sensor: 125 - $0) }
        let end = try #require(completed(block).last)
        block[12] = reading(12, sensor: 113, totalOverride: 0)
        let alternate = try #require(completed(block).last)
        #expect(end.features[13] != alternate.features[13])
        #expect(end.features[0 ... 12] == alternate.features[0 ... 12])
    }
}
