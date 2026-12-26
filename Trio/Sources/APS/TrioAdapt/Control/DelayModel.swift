import Foundation

extension TrioAdapt {
    /// Reduced-order model used by the controller. It shares no states or coefficients
    /// with the virtual organism. Values are amounts per 5-minute interval.
    struct DelayModel: Sendable {
        struct Impact: Equatable, Sendable {
            let insulin: Double
            let carbs: Double
            var scheduled: Double?
        }

        // Three serial exponential compartments for insulin, two paths for food.
        private var depot: Double
        private var plasma: Double
        private var effect: Double
        private var quick1 = 0.0
        private var quick2 = 0.0
        private var long1 = 0.0
        private var long2 = 0.0

        private static let insulin = 1 - exp(-5.0 / 46)
        private static let fast = 1 - exp(-5.0 / 21)
        private static let slow = 1 - exp(-5.0 / 61)
        static let carry = 3 * (1 - insulin) / insulin

        var pendingInsulin: Double { depot + plasma + effect }
        var pendingCarbs: Double { quick1 + quick2 + long1 + long2 }

        init(hourly: Double) {
            let resting = hourly / 12 * Self.carry / 3
            depot = resting
            plasma = resting
            effect = resting
        }

        private static func transfer(_ input: Double, through pool: inout Double, fraction: Double) -> Double {
            pool += input
            let out = pool * fraction
            pool -= out
            return out
        }

        mutating func advance(units: Double, grams: Double) -> Impact {
            let a = Self.transfer(units, through: &depot, fraction: Self.insulin)
            let b = Self.transfer(a, through: &plasma, fraction: Self.insulin)
            let i = Self.transfer(b, through: &effect, fraction: Self.insulin)

            let quick = Self.transfer(grams * 0.46, through: &quick1, fraction: Self.fast)
            let slow = Self.transfer(grams * 0.54, through: &long1, fraction: Self.slow)
            let fastOutput = Self.transfer(quick, through: &quick2, fraction: Self.fast)
            let slowOutput = Self.transfer(slow, through: &long2, fraction: Self.slow)
            return Impact(insulin: i, carbs: fastOutput + slowOutput)
        }
    }

    /// Causal tracking filter with explicit reacquisition after gaps and implausible samples.
    struct SensorTrack: Sendable {
        private(set) var level = 0.0
        private(set) var velocity = 0.0
        private(set) var valid = 0
        private(set) var loss = 0
        private var last: Int?
        private var same = 0

        mutating func update(_ measurement: Int?) -> Bool {
            let equal = measurement != nil && last == measurement
            same = equal ? same + 1 : 0
            let spike = last.map { abs(Double(measurement ?? $0) - Double($0)) > 44 } ?? false
            last = measurement
            guard let measurement, (39 ... 400).contains(measurement), !spike, same < 8 else {
                valid = 0
                velocity = 0
                loss += 1
                return false
            }
            if valid == 0 {
                level = Double(measurement)
                velocity = 0
            } else {
                let prediction = level + velocity
                let innovation = min(18, max(-18, Double(measurement) - prediction))
                level = prediction + 0.55 * innovation
                velocity = min(8, max(-8, 0.84 * velocity + 0.13 * innovation))
            }
            valid += 1
            loss = 0
            return valid >= 3
        }
    }
}
