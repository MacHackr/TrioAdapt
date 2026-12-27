import Testing
@testable import Trio

@Suite("TrioAdapt · Initial profile as an experimental intervention") struct OffsetTrialTests {
    typealias TA = TrioAdapt
    typealias Trial = TA.OffsetTrial

    @Test("The physiology, stimuli, start time and true disturbance never vary with the starting profile")  func startingPoint() throws {
        // A previously known test fixture, never one of the held-out TA-11 models.
        let profile = TA.Hovorka.Parameters.all[0]
        let worlds = try Trial.Condition.allCases.map { label in
            try Trial(profile: profile, startMinute: 95, condition: label, scenario: .pulseUp, policy: .fixed).world()
        }
        let base = worlds[0]
        for (i, world) in worlds.enumerated() {
            #expect(world.initialPlant.state == base.initialPlant.state)
            #expect(world.initialPlant.stationaryHourlyInput == base.initialPlant.stationaryHourlyInput)
            #expect(world.startTime == base.startTime)
            let sameTape = world.tape == base.tape
            #expect(sameTape)
            let sameTruth = (0 ..< TA.length).allSatisfy { t in
                world.perturbationAt(t - TA.warmup) == base.perturbationAt(t - TA.warmup)
            }
            #expect(sameTruth)
            let coefficient = [1.0, 0.85, 1.15][i]
            let predicted = TA.VirtualPump.rounded(base.initialPlant.stationaryHourlyInput * coefficient)
            #expect(world.profileAt(1).hourly == predicted)
            #expect(world.profileAt(1).scale == 1)
        }
        #expect(worlds[1].profileAt(1).hourly < worlds[0].profileAt(1).hourly)
        #expect(worlds[2].profileAt(1).hourly > worlds[0].profileAt(1).hourly)
    }

    @Test("Unsupported clocks, mixed offsets and unrelated schedules fail")  func invalidDesign() throws {
        let template = TA.Hovorka.Parameters.all[0]
        for minute in [Int.min, -1, 96, 1440] {
            #expect(throws: TA.Metabolism.Failure.invalidInput) {
                try Trial(profile: template, startMinute: minute, condition: .neutral, scenario: .stable, policy: .fixed)
            }
        }
        #expect(throws: TA.Metabolism.Failure.invalidInput) {
            try Trial(profile: template, startMinute: 95, condition: .high, scenario: .up, policy: .spaced)
        }
        #expect(throws: TA.Metabolism.Failure.invalidInput) {
            try Trial(profile: template, startMinute: 95, condition: .high, scenario: .briefUp, policy: .standard)
        }
        #expect(throws: TA.Metabolism.Failure.invalidInput) {
            try Trial(profile: TA.Hovorka.Parameters.all[2], startMinute: 95, condition: .low, scenario: .down, policy: .fixed)
        }
    }
}
