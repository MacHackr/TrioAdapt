import Foundation

extension TrioAdapt {
    /// An independent virtual plant for TA-03. See Research/Study/TRANSFER.md for sources and deviations.
    /// Amounts are in mmol or mU, concentrations in mmol/L or mU/L. No clinical inputs.
    struct Hovorka: Sendable {
        typealias State = SIMD16<Double>

        struct Parameters: Equatable, Sendable {
            let number: Int
            let kg, transport, disposal, production, insulinTime, mealTime, sensorTime, profile: Double
            var vg: Double { 0.16 * kg }
            var vi: Double { 0.12 * kg }
            var f01: Double { 0.0097 * kg }
            var endogenous: Double { 0.0161 * kg }
            var st: Double { 0.00512 * transport }
            var sd: Double { 0.00082 * disposal }
            var se: Double { 0.052 * production }

            private init(
                _ id: Int, _ mass: Double, _ transport: Double, _ disposal: Double, _ production: Double,
                _ subcutaneous: Double, _ gut: Double, _ lag: Double, _ profile: Double
            ) {
                number = id
                kg = mass
                self.transport = transport
                self.disposal = disposal
                self.production = production
                insulinTime = subcutaneous
                mealTime = gut
                sensorTime = lag
                self.profile = profile
            }

            static let all: [Self] = [
                Self(101, 70, 1, 1, 1, 55, 40, 10, 1),
                Self(102, 62, 0.80, 0.75, 0.85, 65, 32, 13, 0.96),
                Self(103, 82, 1.10, 1.15, 1.05, 45, 52, 7, 1.04),
                Self(104, 95, 0.60, 0.70, 0.65, 72, 35, 12, 1.02),
                Self(105, 76, 1.15, 0.80, 0.75, 43, 47, 9, 0.94),
                Self(106, 88, 0.70, 0.60, 1.10, 60, 56, 15, 1.06),
                Self(107, 68, 0.90, 1.20, 0.62, 75, 30, 8, 1),
                Self(108, 79, 0.65, 0.90, 0.82, 49, 42, 11, 0.98)
            ]
        }

        static let glucoseConversion = 18.0156
        static let transfer = 0.066
        static let elimination = 0.138
        let p: Parameters
        let stationaryHourlyInput: Double
        private(set) var state: State
        var plasma: Double { state[0] * Self.glucoseConversion / p.vg }
        var interstitial: Double { state[10] * Self.glucoseConversion }

        init(_ parameters: Parameters) {
            let p = parameters
            self.p = p
            let glucose = 120 / Self.glucoseConversion
            let q1 = glucose * p.vg
            // At equilibrium every gut flux vanishes. The tissue return is already included
            // in the net flux x2 * Q2. The residual is strictly decreasing over this bracket.
            var lo = 0.0
            var hi = 1 / p.se
            for _ in 0 ..< 64 {
                let insulin = (lo + hi) / 2
                let q2 = p.st * insulin * q1 / (Self.transfer + p.sd * insulin)
                let excess = p.endogenous * (1 - p.se * insulin) - p.f01 - p.sd * insulin * q2
                if excess > 0 { lo = insulin } else { hi = insulin }
            }
            let insulin = (lo + hi) / 2
            let flux = insulin * p.vi * Self.elimination
            stationaryHourlyInput = flux * 60 / 1000
            var initial = State.zero
            initial[0] = q1
            initial[1] = p.st * insulin * q1 / (Self.transfer + p.sd * insulin)
            initial[2] = p.st * insulin
            initial[3] = p.sd * insulin
            initial[4] = p.se * insulin
            initial[5] = flux * p.insulinTime
            initial[6] = flux * p.insulinTime
            initial[7] = insulin
            initial[10] = glucose
            state = initial
        }

        /// One virtual minute. The bolus of food enters the first gut pool at the left endpoint.
        /// Need is imposed through plasma insulin clearance, independently of TA-01's action scaling.
        mutating func advance(unitsPerMinute: Double, newMeal: Double, need: Double) throws {
            guard unitsPerMinute.isFinite, unitsPerMinute >= 0, newMeal.isFinite, newMeal >= 0,
                  need.isFinite, need > 0 else { throw Metabolism.Failure.invalidInput }
            let input = unitsPerMinute * 1000
            var next = state
            next[8] += newMeal * 0.8 / 0.180156
            for _ in 0 ..< 4 {
                let k1 = derivative(next, input: input, need: need)
                let k2 = derivative(next + k1 * 0.125, input: input, need: need)
                let k3 = derivative(next + k2 * 0.125, input: input, need: need)
                let k4 = derivative(next + k3 * 0.25, input: input, need: need)
                next += (k1 + 2 * (k2 + k3) + k4) / 24
            }
            for i in 0 ... 10 where !next[i].isFinite || next[i] < 0 { throw Metabolism.Failure.invalidState }
            guard next[0] > 0, next[10] > 0 else { throw Metabolism.Failure.invalidState }
            state = next
        }

        /// Only numerical tests inspect the flux vector. It is never passed to a policy.
        func derivative(_ x: State, input: Double, need: Double) -> State {
            var dx = State.zero
            let g = x[0] / p.vg
            let utilization = p.f01 * min(1, g / 4.5)
            let renal = 0.003 * max(0, g - 9) * p.vg
            let production = p.endogenous * max(0, 1 - x[4])
            let exchange = x[0] * x[2] - Self.transfer * x[1]
            dx[0] = x[9] / p.mealTime + production - utilization - renal - exchange
            dx[1] = exchange - x[3] * x[1]
            dx[2] = 0.006 * (p.st * x[7] - x[2])
            dx[3] = 0.06 * (p.sd * x[7] - x[3])
            dx[4] = 0.03 * (p.se * x[7] - x[4])
            dx[5] = input - x[5] / p.insulinTime
            dx[6] = (x[5] - x[6]) / p.insulinTime
            dx[7] = x[6] / (p.insulinTime * p.vi) - Self.elimination * need * x[7]
            dx[8] = -x[8] / p.mealTime
            dx[9] = (x[8] - x[9]) / p.mealTime
            dx[10] = (g - x[10]) / p.sensorTime
            return dx
        }
    }
}
