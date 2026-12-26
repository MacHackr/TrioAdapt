import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Reserved test set and development boundary") struct ForecastDesignTests {
    typealias TA = TrioAdapt
    typealias Training = TA.ForecastTraining

    @Test("The optimizer cannot request a reserved profile, seed or unsupported scenario")  func separate() throws {
        let reserved = TA.Hovorka.Parameters.forecastHoldout
        let reservedIDs = reserved.map(\.number)
        #expect(reservedIDs == Array(201 ... 208))
        #expect(TA.Hovorka.Parameters.changeMinutes == [65, 255, 400, 565, 730, 940, 1055, 1360])
        #expect(Set(Training.subjects) == [1, 2, 901, 902, 903, 904])
        for number in reservedIDs + Array(3 ... 10) + Array(101 ... 108) {
            #expect(throws: TA.Metabolism.Failure.self) {
                try Training(number: number, seed: 9001, scenario: .up, policy: .fixed)
            }
        }
        for number in Training.subjects {
            for seed in [UInt64(4101), 8101, 9000, 9100, 9101] {
                #expect(throws: TA.Metabolism.Failure.self) {
                    try Training(number: number, seed: seed, scenario: .up, policy: .fixed)
                }
            }
        }
        #expect(throws: TA.Metabolism.Failure.self) {
            try Training(number: 901, seed: 9001, scenario: .hepatic, policy: .standard)
        }
        #expect(throws: TA.Metabolism.Failure.self) {
            try TA.TransferTrial(subject: reserved[0], seed: 8101, scenario: .up, policy: .fixed).world()
        }
    }

    private struct Probe: TA.VirtualController {
        let start: Date
        var tick = 0

        mutating func decide(_ input: TA.Observation) throws -> TA.BenchDecision {
            #expect(input.time.timeIntervalSince(start) == Double(tick) * 300)
            tick += 1
            return .init(state: .tracking)
        }
    }

    @Test("Both development models use a causal clock, local meals and paired perturbations")  func development() throws {
        for id in Training.subjects {
            let up = try Training(number: id, seed: 9002, scenario: .up, policy: .fixed)
            let down = try Training(number: id, seed: 9002, scenario: .down, policy: .fixed)
            let clock = TA.VirtualClock.baseline.addingTimeInterval(Double(up.startMinute) * 60)
            let a = try up.run(Probe(start: clock), steps: TA.warmup + 1)
            let b = try down.run(Probe(start: clock), steps: TA.warmup + 1)
            #expect(a.map(\.plasma) == b.map(\.plasma))
            #expect(a.map(\.sensor) == b.map(\.sensor))
            #expect(a.map(\.stimulus) == b.map(\.stimulus))
            #expect(a.last?.truth.hepatic == 1.25)
            #expect(b.last?.truth.hepatic == 0.75)
            for s in a where s.stimulus.meal > 0 {
                let minute = (up.startMinute + s.step * 5) % 1440
                #expect([450, 780, 1140].contains { abs($0 - minute) <= 40 })
            }
        }
    }
}
