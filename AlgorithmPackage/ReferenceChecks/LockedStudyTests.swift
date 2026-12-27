import Testing
@testable import Trio

@Suite("TrioAdapt · Locked response and paired starting profiles") struct LockedStudyTests {
    typealias TA = TrioAdapt
    typealias Trial = TrioAdapt.OffsetTrial

    @Test("The response export preserves the five audited fields") func response() throws {
        let value = try #require(TA.RegimeResponse(TA.RegimeResponse.selectedIndex))
        #expect(value.index == 1)
        #expect(value.baseline == 0)
        #expect(value.caution == 0)
        #expect(value.rise == 0.62)
        #expect(value.fall == 1.14)
    }

    @Test(
        "All four generated starting clocks index exactly three conditions",
        arguments: 401 ... 404
    )  func entries(number: Int) throws {
        let times = [95, 445, 830, 1195]
        let subjects = TA.Hovorka.Parameters.offsetHoldout
        try #require(subjects.map(\.number) == Array(401 ... 404))
        #expect(subjects.allSatisfy { $0.profile == 1 })
        let worlds = try Trial.Condition.allCases.map { condition in
            let trial = try Trial(number: number, seed: condition.rawValue, scenario: .up, policy: .fixed)
            #expect(trial.startMinute == times[number - 401])
            #expect(trial.subject.number == number)
            #expect(trial.subject.profile == condition.multiplier)
            #expect(trial.condition == condition)
            return trial.world()
        }
        try #require(worlds.count == 3)
        for variant in worlds.dropFirst() {
            #expect(variant.startTime == worlds[0].startTime)
            #expect(variant.initialPlant.state == worlds[0].initialPlant.state)
            let sameTape = variant.tape == worlds[0].tape
            #expect(sameTape)
        }
        #expect(worlds[1].profileAt(1).hourly < worlds[0].profileAt(1).hourly)
        #expect(worlds[2].profileAt(1).hourly > worlds[0].profileAt(1).hourly)
    }

    @Test("No accidental fallbacks to other series or unregistered conditions") func invalid() {
        for number in [Int.min, 3, 108, 208, 308, 400, 405, 901, Int.max] {
            #expect(throws: TA.Metabolism.Failure.invalidInput) {
                try Trial(number: number, seed: 9301, scenario: .up, policy: .standard)
            }
        }
        for seed in [0, 4101, 8101, 9201, 9299, 9303, UInt64.max] {
            #expect(throws: TA.Metabolism.Failure.invalidInput) {
                try Trial(number: 401, seed: seed, scenario: .up, policy: .standard)
            }
        }
        #expect(throws: TA.Metabolism.Failure.invalidInput) {
            try Trial(number: 404, seed: 9301, scenario: .up, policy: .spaced)
        }
    }
}
