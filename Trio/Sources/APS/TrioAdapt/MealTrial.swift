import Foundation

extension TrioAdapt {
    /// TA-07. Profiles are generated after the meal decision rule has been frozen.
    struct MealTrial: Sendable {
        static let seed: UInt64 = 9201
        let subject: Hovorka.Parameters
        let startMinute: Int
        let scenario: Scenario
        let policy: ReviewPolicy

        init(number: Int, seed: UInt64, scenario: Scenario, policy: ReviewPolicy) throws {
            let subjects = Hovorka.Parameters.mealHoldout
            guard let index = subjects.firstIndex(where: { $0.number == number }), seed == Self.seed,
                  TransferTrial.scenarios.contains(scenario), policy == .fixed || policy == .standard,
                  Hovorka.Parameters.mealMinutes.indices.contains(index)
            else { throw Metabolism.Failure.invalidInput }
            subject = subjects[index]
            startMinute = Hovorka.Parameters.mealMinutes[index]
            self.scenario = scenario
            self.policy = policy
        }

        func world() -> VirtualWorld<Hovorka> {
            let raw = stimuli(subject: subject.number, seed: Self.seed, scenario: scenario)
            let tape = TransferTrial.rotateMeals(raw, by: startMinute / 5)
            return TransferTrial.makeWorld(
                subject: subject, tape: tape, minutes: startMinute, policy: policy, scenario: scenario
            )
        }
    }
}
