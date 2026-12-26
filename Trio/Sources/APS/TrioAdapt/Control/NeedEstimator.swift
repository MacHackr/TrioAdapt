import Foundation

extension TrioAdapt {
    /// Hourly observations of mismatches between an independent delay model and the sensor.
    /// No access to the plant, scenario identity, absolute date or future data.
    struct BalanceWindow: Sendable {
        private(set) var count = 0
        private(set) var observed = 0.0
        private(set) var insulin = 0.0
        private(set) var scheduled = 0.0
        private(set) var meal = 0.0
        private(set) var basal = 0.0
        private(set) var mean = 0.0
        private(set) var lowest = Double.infinity

        mutating func append(
            from prior: Double, to level: Double, impact: DelayModel.Impact, profile: BenchProfile
        ) {
            count += 1
            observed += level - prior + (prior - NeedEstimator.resting) * NeedEstimator.reversion
            insulin += impact.insulin
            scheduled += impact.scheduled ?? (profile.hourly / 12 + impact.carbs / profile.gramsPerUnit)
            meal += impact.carbs / profile.gramsPerUnit
            basal += profile.hourly / 12
            mean += (level - mean) / Double(count)
            lowest = min(lowest, level)
        }
    }

    /// Comparisons share one predictive policy. The frozen variant
    /// preserves feedback and delayed action, but never changes the need factor.
    struct NeedEstimator: Sendable {
        enum Method: String, Sendable {
            case frozen
            case balance
            case bayes
            case matched
            case daily
        }

        static let resting = 135.0
        static let reversion = 1 - exp(-5.0 / 230)
        static let ratios = (0 ... 36).map { 0.60 + Double($0) * 0.025 }
        private static let prior: [Double] = {
            let shape = ratios.map { exp(-0.5 * pow(log($0) / 0.16, 2)) / $0 }
            let mass = shape.reduce(0, +)
            return shape.map { $0 / mass }
        }()

        let method: Method
        private(set) var factor = 1.0
        private(set) var uncertainty = 0.15
        private(set) var updates = 0
        private var weights = prior
        private var exposure = 0.0
        private var expectation = 0.0
        private var window = BalanceWindow()
        private var matched = MatchedEstimate()
        private var daily = DailyEstimate()
        let parameters: PredictiveParameters

        init(method: Method, parameters: PredictiveParameters = .original) {
            self.method = method
            self.parameters = parameters
        }

        mutating func invalidate(longGap: Bool) {
            window = BalanceWindow()
            daily.interrupt()
            if longGap { self = Self(method: method, parameters: parameters) }
        }

        mutating func observe(
            from prior: Double, to level: Double, impact: DelayModel.Impact, profile: BenchProfile
        ) {
            guard method != .frozen else { return }
            window.append(from: prior, to: level, impact: impact, profile: profile)
            guard window.count == hour else { return }
            update(window, sensitivity: profile.sensitivity)
            window = BalanceWindow()
        }

        mutating func update(_ evidence: BalanceWindow, sensitivity: Double) {
            guard method != .frozen, evidence.count == hour, evidence.insulin.isFinite, evidence.insulin >= 0,
                  evidence.observed.isFinite, evidence.meal.isFinite, evidence.basal > 0,
                  sensitivity.isFinite, sensitivity > 0
            else { return }
            let proposed: Double
            switch method {
            case .frozen: return
            case .balance: proposed = massBalance(evidence, sensitivity: sensitivity)
            case .bayes: proposed = posterior(evidence, sensitivity: sensitivity)
            case .matched:
                proposed = matched.update(evidence, sensitivity: sensitivity)
                uncertainty = matched.spread
            case .daily:
                proposed = daily.update(evidence, sensitivity: sensitivity, parameters: parameters)
                uncertainty = daily.uncertainty
            }
            guard proposed.isFinite else { return }
            updates += 1
            // Low observations veto increases. A fall can be expressed more quickly than a rise.
            let upLimit = evidence.lowest < 94 ? 0.0 : 0.055
            let adjustment = min(upLimit, max(-0.08, proposed - factor))
            factor = min(1.45, max(0.65, factor + adjustment))
            if evidence.lowest < 78 { factor = min(factor, 1) }
        }

        /// Alternative estimator: forget old observations exponentially, matching the
        /// effective insulin that reached the last compartment to the glucose balance.
        private mutating func massBalance(_ e: BalanceWindow, sensitivity: Double) -> Double {
            if expectation == 0 {
                expectation = 4 * e.basal
                exposure = expectation
            }
            let corrected = e.basal + e.meal - e.observed / sensitivity
            let demand = min(1.7 * (e.basal + e.meal), max(0.45 * e.basal, corrected))
            let confidence = 1 / (1 + e.meal * 0.55)
            expectation = 0.86 * expectation + confidence * demand
            exposure = 0.86 * exposure + confidence * e.insulin
            uncertainty = min(0.24, max(0.08, 0.32 / sqrt(expectation)))
            return exposure / expectation
        }

        /// A hidden Markov filter over 37 demand levels. A small jump component
        /// preserves support for genuine changes even after a long stable period.
        /// Student-t likelihood limits the leverage of unmodeled disturbances.
        private mutating func posterior(_ e: BalanceWindow, sensitivity: Double) -> Double {
            var next = weights
            let scale = 9 + 0.27 * sensitivity * e.meal
            let last = weights.count - 1
            var mass = 0.0
            for i in weights.indices {
                let local = 0.52 * weights[i] + 0.24 * (weights[max(0, i - 1)] + weights[min(last, i + 1)])
                let transition = 0.925 * local + 0.045 * Self.prior[i] + 0.030 / Double(weights.count)
                let expected = sensitivity * (e.basal + e.meal - e.insulin / Self.ratios[i])
                let residual = (e.observed - expected) / scale
                let likelihood = pow(1 + residual * residual / 4, -2.5)
                next[i] = transition * likelihood
                mass += next[i]
            }
            guard mass.isFinite, mass > 1E-15 else {
                weights = Self.prior
                uncertainty = 0.20
                return 1
            }
            var mean = 0.0
            var second = 0.0
            for i in next.indices {
                weights[i] = next[i] / mass
                mean += weights[i] * Self.ratios[i]
                second += weights[i] * Self.ratios[i] * Self.ratios[i]
            }
            uncertainty = sqrt(max(0, second - mean * mean))
            return mean
        }
    }
}
