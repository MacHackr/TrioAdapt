import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Transfer protocol") struct TransferTrialTests {
    typealias Transfer = TrioAdapt.TransferTrial

    @Test("Balanced clock shifts rotate meals without changing counts, times or noise autocorrelation")  func clocks() throws {
        for seed in Transfer.seeds {
            var offsets: [Int] = []
            for p in TrioAdapt.Hovorka.Parameters.all {
                let plan = Transfer(subject: p, seed: seed, scenario: .stable, policy: .fixed)
                offsets.append(plan.offsetHours)
                let world = try plan.world()
                let source = TrioAdapt.stimuli(subject: p.number, seed: seed, scenario: .stable)
                #expect(world.tape.map(\.noise) == source.map(\.noise))
                #expect(world.startTime.timeIntervalSince(TrioAdapt.VirtualClock.baseline) == Double(plan.offsetHours) * 3600)
                for day in 0 ..< 8 {
                    let start = day * TrioAdapt.day
                    let range = start ..< (start + TrioAdapt.day)
                    let meals = range.filter { world.tape[$0].meal > 0 }
                    #expect(meals.count == 3)
                    for meal in meals {
                        let time = (meal + plan.offsetHours * 12) % TrioAdapt.day
                        let raw = source[start + time]
                        let shifted = world.tape[meal]
                        #expect(shifted.meal == raw.meal)
                        #expect(shifted.reported == raw.reported)
                        #expect([90, 156, 228].contains { abs($0 - time) <= 8 })
                    }
                }
            }
            #expect(offsets.sorted() == Array(stride(from: 0, to: 24, by: 3)))
        }
    }

    @Test("The virtual input profile is fixed before the perturbation and shared across cases")  func initial() throws {
        for p in TrioAdapt.Hovorka.Parameters.all {
            let nominal = TrioAdapt.VirtualPump.rounded(TrioAdapt.Hovorka(p).stationaryHourlyInput * p.profile)
            let daily = nominal * 24 * 2.15
            for scenario in Transfer.scenarios {
                let world = try Transfer(subject: p, seed: 8101, scenario: scenario, policy: .standard).world()
                let base = world.profileAt(1)
                #expect(base.hourly == nominal)
                #expect(base.gramsPerUnit == (450 / daily).rounded())
                #expect(base.sensitivity == (1800 / daily).rounded())
                #expect(world.profileAt(0.9).scale == 0.9)
                #expect(world.profileAt(1.1).hourly == TrioAdapt.VirtualPump.rounded(nominal * 1.1))
                #expect(world.perturbationAt(-1).peripheral == 1)
                #expect(world.perturbationAt(0).peripheral == scenario.change(at: 0).peripheral)
            }
        }
    }

    @Test("Unsupported combinations are rejected before the first tick")  func reject() throws {
        let p = TrioAdapt.Hovorka.Parameters.all[0]
        for (seed, scenario, policy) in [
            (UInt64(8100), TrioAdapt.Scenario.up, TrioAdapt.ReviewPolicy.fixed),
            (8101, .gap, .fixed),
            (8102, .down, .strict)
        ] {
            let trial = Transfer(subject: p, seed: seed, scenario: scenario, policy: policy)
            #expect(throws: TrioAdapt.Metabolism.Failure.self) { try trial.world() }
        }
        var model = TrioAdapt.Hovorka(p)
        #expect(throws: TrioAdapt.Metabolism.Failure.self) {
            try model.advance(unitsPerMinute: 0, newMeal: 0, perturbation: .init(1.2, hepatic: 1))
        }
    }

    private struct NeutralProbe: TrioAdapt.VirtualController {
        mutating func decide(_: TrioAdapt.Observation) throws -> TrioAdapt.BenchDecision {
            TrioAdapt.BenchDecision(state: .tracking)
        }
    }

    @Test("A neutral probe has identical history through the first changed sample")  func hiddenChange() throws {
        let p = TrioAdapt.Hovorka.Parameters.all[4]
        func run(_ scenario: TrioAdapt.Scenario) throws -> [TrioAdapt.Trial.Sample] {
            let plan = Transfer(subject: p, seed: 8102, scenario: scenario, policy: .fixed)
            return try plan.world().run(NeutralProbe(), steps: TrioAdapt.warmup + 50)
        }
        let a = try run(.up)
        let b = try run(.down)
        let end = TrioAdapt.warmup + 1
        #expect(a.prefix(end).map(\.sensor) == b.prefix(end).map(\.sensor))
        #expect(a.prefix(end).map(\.plasma) == b.prefix(end).map(\.plasma))
        #expect(a.prefix(end).map(\.receipt) == b.prefix(end).map(\.receipt))
        #expect(a.map(\.stimulus) == b.map(\.stimulus))
        #expect(a[TrioAdapt.warmup].truth.peripheral == 1.25)
        #expect(b[TrioAdapt.warmup].truth.peripheral == 0.75)
        #expect(a[end + 6].plasma > b[end + 6].plasma)
    }
}
