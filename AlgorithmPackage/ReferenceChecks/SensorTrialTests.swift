import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Separate synthetic sensor channels") struct SensorTrialTests {
    typealias TA = TrioAdapt
    typealias Study = TA.SensorTrial
    typealias Fault = Study.Fault

    @Test("Local pressure onset and finite support hold across midnight for every possible start")  func pressure() {
        for clock in 0 ..< TA.day {
            let first = (26 - clock + TA.day) % TA.day
            for (fault, magnitude, duration) in [(Fault.pressure10, 10.0, 6), (.pressure24, 24.0, 9), (.pressure48, 48.0, 14)] {
                let shifts = (0 ..< 6 * TA.day).map { fault.distortion($0, clock: clock) ?? 100 }
                let marked = shifts.indices.filter { shifts[$0] != 0 }
                let expected = [first, first + 3 * TA.day].flatMap { Array($0 ..< $0 + duration) }
                guard marked == expected, shifts.min() == -magnitude, shifts.max() == 0 else {
                    Issue.record("Pressure clock or amplitude mismatch at \(clock) for \(fault)")
                    return
                }
            }
        }
    }

    @Test("Drift, gap and repeated pressure respect the specified onset and end")  func timeWindows() {
        #expect(Fault.driftHigh.distortion(-1, clock: 0) == 0)
        #expect(Fault.driftHigh.distortion(5, clock: 0) == 25)
        #expect(Fault.driftLow.distortion(570, clock: 3) == -25)
        #expect(Fault.driftHigh.distortion(576, clock: 0) == 0)
        #expect(Fault.repeated55.distortion(34, clock: 0) == -55)
        #expect(Fault.gap15.distortion(25, clock: 0) == nil)
        #expect(Fault.gap15.distortion(28, clock: 0) == 0)
        #expect(Fault.gap15.distortion(0, clock: 169) == nil)
        let ordinary = TA.stimuli(subject: 3, seed: 4101, scenario: .stable)
        let difficult = TA.stimuli(subject: 3, seed: 4101, scenario: .compression)
        #expect(Fault.repeated55.apply(ordinary, clock: 0) == difficult)
        for fault in Fault.allCases {
            let altered = fault.apply(ordinary, clock: 250)
            #expect(ordinary.prefix(TA.warmup) == altered.prefix(TA.warmup))
            #expect(zip(ordinary, altered).allSatisfy { $0.meal == $1.meal && $0.reported == $1.reported })
        }
    }

    @Test("The routing experiment cannot silently disable the common rescue rule")  func invalid() throws {
        let adult = TA.VirtualAdult.all[2]
        let controller = TA.PredictiveController(learning: true)
        var trial = TA.Trial(subject: adult, seed: 4101, scenario: .stable, policy: .fixed)
        var world = trial.world
        world.alternateRescueTape = []
        #expect(throws: TA.Metabolism.Failure.self) { try world.run(controller, steps: 1) }
        trial.allowRescue = false
        #expect(throws: Study.Failure.input) { try Study.measure(trial.world, clock: 0, controller: controller) }
        #expect(throws: Study.Failure.input) { try Study.run(arm: "trio", subject: 3, seed: 4101, scenario: .up) }
        #expect(throws: Study.Failure.input) { try Study.run(arm: "adapt", subject: 3, seed: 4101, scenario: .gap) }
    }

    @Test("A missing observation stays missing on precisely the requested channel")  func separation() throws {
        let world = TA.Trial(subject: TA.VirtualAdult.all[2], seed: 4101, scenario: .stable, policy: .fixed).world
        let result = try Study.measure(world, clock: 0, controller: TA.PredictiveController(learning: true), faults: [.gap15])
        let paths = result.diagnostics.traces
        #expect(paths.map(\.route) == ["00", "10", "01", "11"])
        #expect(paths.map { $0.sensor.filter { $0 == nil }.count } == [0, 36, 0, 36])
        #expect(paths.map { $0.rescueSensor.filter { $0 == nil }.count } == [0, 0, 36, 36])
        #expect(paths[0].sensor == paths[0].rescueSensor)
        #expect(paths[3].sensor == paths[3].rescueSensor)
        for path in paths {
            #expect(path.plasma.prefix(TA.warmup + 26) == paths[0].plasma.prefix(TA.warmup + 26))
        }
    }
}
