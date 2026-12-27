import Foundation

extension TrioAdapt {
    /// A synthetic profile. Inputs never come from the user's saved therapy settings.
    struct BenchProfile: Equatable, Sendable {
        let hourly: Double
        let sensitivity: Double
        let gramsPerUnit: Double
        let target: Double
        let scale: Double

        init(_ subject: VirtualAdult, scale: Double = 1, useQuestCF: Bool = false) {
            let nominal = VirtualPump.rounded(subject.stationaryHourlyInput)
            hourly = VirtualPump.rounded(nominal * scale)
            let baseSensitivity = useQuestCF ? subject.questCF : (1800 / subject.daily).rounded()
            sensitivity = (baseSensitivity / scale * 100).rounded() / 100
            gramsPerUnit = (subject.carbRatio / scale * 100).rounded() / 100
            target = 120
            self.scale = scale
        }

        func mealInput(announcedGrams: Double) -> Double {
            min(15, VirtualPump.rounded(announcedGrams / gramsPerUnit))
        }
    }

    /// The complete information boundary of a causal controller.
    /// No sequence ID, scenario, future meals, hidden need or plasma truth.
    struct Observation: Equatable, Sendable {
        let time: Date
        let sensor: Int?
        let announcedGrams: Double
        let rescueGrams: Double
        let mealUnits: Double
        let profile: BenchProfile
        let active: TemporaryRate?
        let previous: Receipt?
    }

    struct TemporaryRate: Equatable, Sendable {
        let hourly: Double
        let minutes: Int
    }

    struct Receipt: Equatable, Sendable {
        let hourly: Double
        let micro: Double
        let meal: Double
        var total: Double { hourly / 12 + micro + meal }
    }

    /// nil means to leave a running temporary rate untouched. Zero minutes means cancel.
    /// This type has no conversion to Determination, PumpManager, DoseEntry or a therapy profile.
    struct BenchDecision: Equatable, Sendable {
        enum State: String, Sendable {
            case waiting, reference, tracking, adapting, guarded, uncertain, fallback
        }

        var temporary: TemporaryRate?
        var micro = 0.0
        var factor = 1.0
        var state: State
        var uncertainty = 0.0
    }

    protocol VirtualController {
        mutating func decide(_ input: Observation) throws -> BenchDecision
    }

    /// Closed virtual endpoint. This component can only update its own numerical state.
    struct VirtualPump: Sendable {
        enum Failure: Error { case unsupportedCommand }

        static let maxRate = 4.0
        static let maxMicro = 3.0
        static let increments = 20.0
        static let rates: [Decimal] = (0 ... 80).map { Decimal($0) / 20 }

        private(set) var active: TemporaryRate?
        private(set) var receipt: Receipt?

        static func rounded(_ value: Double) -> Double {
            (value * increments).rounded() / increments
        }

        private static func supported(_ value: Double, maximum: Double) -> Bool {
            value.isFinite && value >= 0 && value <= maximum && abs(value - rounded(value)) < 1E-8
        }

        /// Apply one 5-minute action atomically. Reject malformed requests without changing the state.
        mutating func accept(_ decision: BenchDecision, profile: BenchProfile, meal: Double) throws -> Receipt {
            guard Self.supported(decision.micro, maximum: Self.maxMicro),
                  Self.supported(meal, maximum: 15),
                  Self.supported(profile.hourly, maximum: Self.maxRate)
            else { throw Failure.unsupportedCommand }
            var next = active
            if let command = decision.temporary {
                guard Self.supported(command.hourly, maximum: Self.maxRate),
                      (0 ... 120).contains(command.minutes), command.minutes.isMultiple(of: 5)
                else { throw Failure.unsupportedCommand }
                next = command.minutes > 0 ? command : nil
            }
            let result = Receipt(hourly: next?.hourly ?? profile.hourly, micro: decision.micro, meal: meal)
            if let rate = next, rate.minutes > 5 {
                active = TemporaryRate(hourly: rate.hourly, minutes: rate.minutes - 5)
            } else {
                active = nil
            }
            receipt = result
            return result
        }
    }
}
