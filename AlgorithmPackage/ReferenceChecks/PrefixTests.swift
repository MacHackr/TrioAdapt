import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Exact reference prefixes") struct PrefixTests {
    typealias TA = TrioAdapt

    struct Control: TA.VirtualController {
        var sum = 0

        mutating func decide(_ input: TA.Observation) throws -> TA.BenchDecision {
            sum += input.sensor ?? 0
            return TA.BenchDecision(factor: Double(sum), state: .tracking)
        }
    }

    private func sample(_ g: Int?, edit: Int = 0) -> TA.Observation {
        TA.Observation(
            time: TA.VirtualClock.baseline.addingTimeInterval(edit == 1 ? 300 : 0),
            sensor: g, announcedGrams: edit == 2 ? 10 : 0, rescueGrams: edit == 3 ? 15 : 0,
            mealUnits: edit == 4 ? 1 : 0, profile: .init(TA.VirtualAdult.all[0], scale: edit == 5 ? 1.1 : 1),
            active: edit == 6 ? .init(hourly: 1, minutes: 25) : nil,
            previous: edit == 7 ? .init(hourly: 1, micro: 0, meal: 0) : nil
        )
    }

    @Test("Equal current inputs cannot merge previously separated histories") func histories() throws {
        for order in [[0, 1, 2], [2, 1, 0], [1, 0, 2]] {
            let pool = try TA.PrefixPool(Control(), width: 3)
            var worlds = order.map { _ in pool.cursor() }
            for (step, values) in [[100, 100, 100], [100, 101, 100], [99, 99, 99]].enumerated() {
                let expected = [[100, 100, 100], [200, 201, 200], [299, 300, 299]][step]
                for i in order {
                    let result = try worlds[i].decide(sample(values[i]))
                    #expect(result.factor == Double(expected[i]))
                }
                let groups = try pool.finish()
                #expect(Set(groups).count == (step == 0 ? 1 : 2))
            }
        }
    }

    @Test("Each field in an observation and missing data can split a prefix") func input() throws {
        let pool = try TA.PrefixPool(Control(), width: 10)
        var cursors = (0 ..< 10).map { _ in pool.cursor() }
        for i in cursors.indices {
            _ = try cursors[i].decide(sample(i == 8 ? nil : 120, edit: i))
        }
        let classes = try pool.finish()
        #expect(classes == [0, 1, 2, 3, 4, 5, 6, 7, 8, 0])
    }

    @Test("Premature, missing and repeated cursors cannot advance the group") func incomplete() throws {
        typealias Pool = TA.PrefixPool<Control>
        #expect(throws: Pool.Failure.self) { try Pool(Control(), width: 0) }
        let pool = try Pool(Control(), width: 2)
        var a = pool.cursor()
        var b = pool.cursor()
        _ = try a.decide(sample(130))
        #expect(throws: Pool.Failure.self) { try pool.finish() }
        #expect(throws: Pool.Failure.self) { try a.decide(sample(130)) }
        _ = try b.decide(sample(130))
        _ = try pool.finish()
        var late = pool.cursor()
        #expect(throws: Pool.Failure.self) { try late.decide(sample(120)) }
    }

    @Test("Ten separate model worlds agree with ordinary step-by-step simulation") func independent() throws {
        let worlds = TA.ReferenceBatch.cells.map { scenario, policy in
            TA.Trial(subject: TA.VirtualAdult.all[0], seed: 777, scenario: scenario, policy: policy).world
        }
        let control = TA.PredictiveController(learning: true)
        let duration = TA.warmup + TA.day + TA.hour
        let paths = try TA.ReferenceBatch.simulate(
            worlds, controller: control, arm: "test", subject: 1, seed: 777, steps: duration
        )
        for (i, world) in worlds.enumerated() {
            let direct = try world.run(control, steps: duration)
            let identical = paths.traces[i] == direct
            #expect(identical)
        }
        #expect(paths.evidence.classes.count == duration)
        #expect(paths.evidence.classes.prefix(TA.warmup).allSatisfy { Set($0).count == 1 })
        #expect(paths.evidence.calls < duration * worlds.count)
        #expect(paths.evidence.calls > duration)
    }

    @Test("The TA-03 path accepts only its original arm and two clock offsets per profile")  func transfer() throws {
        for (arm, subject, seed) in [
            ("trio", 101, 4101), ("trio", 108, 8103), ("trio", 109, 8102),
            ("sigmoid", 101, 8101), ("adapt", 108, 8102)
        ] {
            #expect(throws: TA.Metabolism.Failure.self) {
                try TA.ReferenceBatch.run(arm: arm, subject: subject, seed: UInt64(seed))
            }
        }
        let subject = try #require(TA.Hovorka.Parameters.all.first { $0.number == 104 })
        let worlds = try TA.ReferenceBatch.cells.map { scenario, policy in
            try TA.TransferTrial(subject: subject, seed: 8102, scenario: scenario, policy: policy).world()
        }
        let duration = TA.warmup + TA.day + TA.hour
        let paths = try TA.ReferenceBatch.simulate(
            worlds, controller: Control(), arm: "test", subject: 104, seed: 8102, steps: duration
        )
        for (i, world) in worlds.enumerated() {
            #expect(world.startTime.timeIntervalSince(TA.VirtualClock.baseline) == 21 * 3600)
            let single = try world.run(Control(), steps: duration)
            let same = paths.traces[i] == single
            #expect(same)
        }
        #expect(paths.evidence.classes.count == duration)
        #expect(paths.evidence.classes.prefix(TA.warmup).allSatisfy { Set($0).count == 1 })
        #expect(paths.evidence.calls < duration * worlds.count)
        #expect(paths.evidence.calls > duration)
    }
}
