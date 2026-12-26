import Foundation

extension TrioAdapt {
    /// TA-07 is a choice among four *reductions* of the existing synthetic input.
    /// No arbitrary quantity, increase, queue, later delivery or change to a stored profile.
    enum MealLevel: Int, CaseIterable, Sendable {
        case nominal
        case first
        case second
        case third

        func simulatedInput(_ nominal: Double) -> Double {
            guard self != .nominal else { return nominal }
            // Round integer grid positions only once, including exact half ticks.
            let ticks = (nominal * VirtualPump.increments).rounded()
            return (ticks * Double(8 - rawValue) / 8).rounded() / VirtualPump.increments
        }
    }

    /// The synthetic coordinator sees the same observation as the controller, before any
    /// action at this instant. Its memory is advanced even if the current meal is zero.
    protocol MealPolicy {
        mutating func select(_ request: Observation, after previous: BenchDecision?) throws -> MealLevel
    }

    struct ProfileMeals: MealPolicy {
        func select(_: Observation, after _: BenchDecision?) -> MealLevel { .nominal }
    }
}

extension TrioAdapt.Observation {
    func applying(_ level: TrioAdapt.MealLevel) -> Self {
        guard mealUnits > 0, level != .nominal else { return self }
        return Self(
            time: time, sensor: sensor, announcedGrams: announcedGrams, rescueGrams: rescueGrams,
            mealUnits: level.simulatedInput(mealUnits), profile: profile, active: active, previous: previous
        )
    }
}
