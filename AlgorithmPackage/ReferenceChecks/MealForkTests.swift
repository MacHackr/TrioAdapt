import Testing
@testable import Trio

@Suite("TrioAdapt · Matched synthetic continuations") struct MealForkTests {
    typealias TA = TrioAdapt
    typealias Forks = TA.MealForks

    @Test("Sealed cases cannot enter training")  func boundaries() {
        for id in [0, 3, 10, 101, 201, 301, 905] {
            #expect(throws: Forks.Failure.self) { try Forks.schedule(subject: id, seed: 9031) }
        }
        for seed in [UInt64(9030), 9055, 9061, 9201] {
            #expect(throws: Forks.Failure.self) { try Forks.schedule(subject: 1, seed: seed) }
        }
    }

    @Test("Schedules preserve exogenous pairing and cover all four levels")  func schedules() throws {
        for id in TA.ForecastTraining.subjects {
            for seed in Forks.seeds {
                let plan = try Forks.schedule(subject: id, seed: seed)
                #expect(plan.count == TA.length)
                let group = (seed - 9031) % 4
                #expect(Set(plan) == (group < 2 ? Set([group == 0 ? .nominal : .first]) : Set(TA.MealLevel.allCases)))
            }
        }
        let a = try Forks.schedule(subject: 1, seed: 9033)
        let b = try Forks.schedule(subject: 2, seed: 9033)
        let c = try Forks.schedule(subject: 1, seed: 9033)
        #expect(a == c)
        #expect(a != b)
    }

    @Test("Four continuations have one factual match, with no truncation imputed at the end")  func alignment() throws {
        let result = try Forks.run(subject: 901, seed: 9033, scenario: .gap)
        let rows = result.samples
        #expect(rows.count == TA.length)
        #expect(result.evidence.events.count == 24)
        for event in result.evidence.events {
            let from = event.step + 1
            let end = from + Forks.horizon
            #expect(event.features.count == TA.MealMemory.count)
            #expect(rows[event.step].sensor ?? 0 == event.features[0])
            if end > TA.length {
                #expect(event.outcomes.isEmpty)
                continue
            }
            #expect(event.outcomes.map(\.level) == [0, 1, 2, 3])
            #expect(event.outcomes[0].mealTicks > event.outcomes[3].mealTicks)
            let current = event.outcomes[event.chosen]
            #expect(current.cgm == rows[from ..< end].map(\.sensor))
            #expect(current.plasma == rows[from ..< end].map(\.plasma))
            #expect(current.rescue == rows[from ..< end].map { Int($0.rescue) })
            #expect(event.outcomes[0].plasma != event.outcomes[3].plasma)
        }
    }
}
