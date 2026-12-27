import Foundation

extension TrioAdapt {
    /// TA-11. The condition labels the starting settings, never the stimulus stream.
    /// Only the generated profile list is used by the app and public study commands.
    struct OffsetTrial: Sendable {
        enum Condition: UInt64, Sendable, CaseIterable {
            case neutral = 9300
            case low = 9301
            case high = 9302

            var multiplier: Double {
                switch self {
                case .neutral: return 1
                case .low: return 0.85
                case .high: return 1.15
                }
            }
        }

        let subject: Hovorka.Parameters
        let startMinute: Int
        let condition: Condition
        let scenario: Scenario
        let policy: ReviewPolicy

        init(number: Int, seed: UInt64, scenario: Scenario, policy: ReviewPolicy) throws {
            guard let index = Hovorka.Parameters.offsetHoldout.firstIndex(where: { $0.number == number }),
                  Hovorka.Parameters.offsetMinutes.indices.contains(index),
                  let condition = Condition(rawValue: seed)
            else { throw Metabolism.Failure.invalidInput }
            try self.init(
                profile: Hovorka.Parameters.offsetHoldout[index], startMinute: Hovorka.Parameters.offsetMinutes[index],
                condition: condition, scenario: scenario, policy: policy
            )
        }

        init(
            profile: Hovorka.Parameters, startMinute: Int, condition: Condition,
            scenario: Scenario, policy: ReviewPolicy
        ) throws {
            guard profile.profile == 1, (0 ..< 1440).contains(startMinute), startMinute.isMultiple(of: 5),
                  TransferTrial.scenarios.contains(scenario), policy == .fixed || policy == .standard
            else { throw Metabolism.Failure.invalidInput }
            subject = Hovorka.Parameters(
                profile.number, profile.kg, profile.transport, profile.disposal, profile.production,
                profile.insulinTime, profile.mealTime, profile.sensorTime, condition.multiplier
            )
            self.startMinute = startMinute
            self.condition = condition
            self.scenario = scenario
            self.policy = policy
        }

        /// The unrounded stationary input and all compartment states are independent of the profile multiplier.
        func world() -> VirtualWorld<Hovorka> {
            let raw = stimuli(subject: subject.number, seed: Condition.neutral.rawValue, scenario: scenario)
            return TransferTrial.makeWorld(
                subject: subject, tape: TransferTrial.rotateMeals(raw, by: startMinute / 5),
                minutes: startMinute, policy: policy, scenario: scenario
            )
        }
    }
}
