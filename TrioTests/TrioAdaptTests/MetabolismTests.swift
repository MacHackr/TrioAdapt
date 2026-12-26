import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Independent metabolic model")
struct MetabolismTests {
    @Test("Plasma and delayed interstitial glucose match two independent integrators for ten virtual adults")
    func reference() throws {
        var largest = 0.0
        var stock = 0.0
        let people = TrioAdapt.VirtualAdult.all
        #expect(people.count == 10)
        #expect(MetabolicReference.precise.count == 10)
        #expect(MetabolicReference.standard.count == 10)
        let meals: [Int: Double] = [30: 51, 125: 19, 300: 7]
        for (index, person) in people.enumerated() {
            let expected = MetabolicReference.precise[index]
            var plant = TrioAdapt.Metabolism(person)
            var samples: [Double] = []
            for minute in 0 ..< 360 {
                let basal = (187 ..< 224).contains(minute) ? 0 : person.stationaryHourlyInput / 60
                let meal: Double = meals[minute] ?? 0.0
                let impulse = (25 ..< 30).contains(minute) ? 0.65 : 0
                try plant.advance(unitsPerMinute: basal + impulse, newMeal: meal, perturbation: .init())
                if [1, 30, 45, 70, 125, 165, 220, 290, 360].contains(minute + 1) {
                    samples += [plant.plasma, plant.interstitial]
                }
            }
            #expect(samples.count == expected.count)
            #expect(samples.count == 18)
            for (value, target) in zip(samples, MetabolicReference.standard[index]) {
                stock = max(stock, abs(value - target))
            }
            for (value, target) in zip(samples, expected) {
                largest = max(largest, abs(value - target))
            }
        }
        print("Maximum error in mg/dL. DOP853:", largest, "simglucose dopri5:", stock)
        #expect(stock < 0.003)
        #expect(largest < 0.003)
    }

    @Test("The specified factor restores the fasting equilibrium after the transient")
    func stationary() throws {
        for person in TrioAdapt.VirtualAdult.all {
            for factor in [0.75, 1, 1.25] {
                var plant = TrioAdapt.Metabolism(person)
                let initial = plant.plasma
                for _ in 0 ..< 3600 {
                    try plant.advance(unitsPerMinute: person.stationaryHourlyInput * factor / 60,
                                      newMeal: 0, perturbation: .init(factor))
                }
                #expect(abs(plant.plasma - initial) < 0.05)
            }
        }
    }

    @Test("Invalid plant inputs fail before propagation")
    func invalid() {
        var plant = TrioAdapt.Metabolism(TrioAdapt.VirtualAdult.all[0])
        let start = plant.plasma
        #expect(throws: TrioAdapt.Metabolism.Failure.invalidInput) {
            try plant.advance(unitsPerMinute: .nan, newMeal: 0, perturbation: .init())
        }
        #expect(throws: TrioAdapt.Metabolism.Failure.invalidInput) {
            try plant.advance(unitsPerMinute: 0, newMeal: -1, perturbation: .init())
        }
        #expect(throws: TrioAdapt.Metabolism.Failure.invalidInput) {
            try plant.advance(unitsPerMinute: 0, newMeal: 0, perturbation: .init(0))
        }
        #expect(plant.plasma == start)
    }
}
