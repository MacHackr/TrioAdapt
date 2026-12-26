import Foundation

extension TrioAdapt {
    /// TA-04 development coefficients. They do not change the locked TA-01 policy.
    struct CalibrationSettings: Codable, Equatable, Sendable {
        var gain = 0.55
        var tailWeight = 0.45
        var halfLife = 36.0
        var ridge = 6.0
        var clip = 45.0
    }

    /// Online scoring of old forecasts. Everything needed to compute a label is obtained from
    /// observations and past receipts. In particular there is no query to the simulated plant.
    struct ForecastCalibration: Sendable {
        typealias Features = SIMD8<Double>
        static let count = 7
        static let stride = 6

        struct Correction: Sendable, Equatable {
            var bias = 0.0
            var tail = 0.0
        }

        struct Projection: Sendable {
            let shifts: [Correction]
            let tailWeight: Double

            /// The planner queries 15-minute points. Interpolate between adjacent half-hour fits.
            func at(_ step: Int) -> Correction {
                guard (1 ... count * stride).contains(step) else { return Correction() }
                let index = (step - 1) / stride
                let before = index == 0 ? Correction() : shifts[index - 1]
                let after = shifts[index]
                let fraction = Double(step - index * stride) / Double(stride)
                return Correction(
                    bias: before.bias + fraction * (after.bias - before.bias),
                    tail: before.tail + fraction * (after.tail - before.tail)
                )
            }
        }

        struct Audit: Equatable, Sendable {
            var observations = 0
            var baselineAbsolute = 0.0
            var adjustedAbsolute = 0.0
            var baselineOver20 = 0
            var adjustedOver20 = 0
        }

        /// Seven bounded-memory regressions. Robust innovations limit one observation's leverage.
        struct Fit: Sendable {
            private var inverse: [Features]
            private var coefficients = Features.zero
            private var misses: [Double] = []
            private var upperMiss = 0.0
            private let forgetting: Double
            private(set) var audit = Audit()

            init(_ settings: CalibrationSettings) {
                inverse = (0 ..< 8).map { i in
                    var row = Features.zero
                    row[i] = 1 / settings.ridge
                    return row
                }
                forgetting = exp(-log(2) * 0.5 / settings.halfLife)
            }

            func proposal(_ features: Features, settings: CalibrationSettings) -> Correction {
                let estimate = (features * coefficients).sum()
                let bias = settings.gain * min(38, max(-48, estimate))
                let support = min(1.0, Double(misses.count) / 12)
                return Correction(bias: bias, tail: support * min(50, max(0, upperMiss)))
            }

            mutating func learn(_ features: Features, error: Double, issued: Double, settings: CalibrationSettings) {
                // Use the correction that was actually issued, never the updated coefficients.
                let miss = issued - error
                audit.observations += 1
                audit.baselineAbsolute += abs(error)
                audit.adjustedAbsolute += abs(miss)
                if -error > 20 { audit.baselineOver20 += 1 }
                if miss > 20 { audit.adjustedOver20 += 1 }
                if misses.count == 64 { misses.removeFirst() }
                misses.append(miss)
                let ordered = misses.sorted()
                upperMiss = ordered[Int((Double(ordered.count) * 0.85).rounded(.up)) - 1]

                let innovation = error - (coefficients * features).sum()
                var column = Features.zero
                for i in 0 ..< 8 { column[i] = (inverse[i] * features).sum() }
                let norm = forgetting + (features * column).sum()
                guard norm.isFinite, norm > 0 else {
                    self = Fit(settings)
                    return
                }
                let gain = column / norm
                coefficients += gain * min(settings.clip, max(-settings.clip, innovation))
                for i in 0 ..< 8 {
                    inverse[i] = (inverse[i] - column * gain[i]) / forgetting
                }
                // Long, unexcited sequences cannot be allowed to create unbounded gain.
                for i in 0 ..< 8 where !inverse[i][i].isFinite || !(0 ... 1000).contains(inverse[i][i]) {
                    self = Fit(settings)
                    return
                }
            }
        }

        /// Coordinates of a realized interval. The two recursively discounted sums let us
        /// remove any subsequent, unanticipated change of control without replaying the past.
        struct Moment: Sendable {
            let level: Double
            let extrapolation: Double
            let disturbance: Double
            let factor: Double
            let features: Features
            let source: Double
            let exposure: Double
            let event: Bool
        }

        private struct Origin: Sendable {
            let moment: Moment
            let source: Double
            let exposure: Double
            let issued: [Correction]
        }

        private struct Horizon: Sendable {
            let retention: Double
            let momentum: Double
        }

        let settings: CalibrationSettings
        private let retained: Double
        private let resting: Double
        private let horizons: [Horizon]
        private var fits: [Fit]
        private var origins: [Origin] = []
        private var source = 0.0
        private var exposure = 0.0
        private var tick = 0
        var audit: [Audit] { fits.map(\.audit) }

        init(settings: CalibrationSettings, tuning: PredictiveParameters) {
            self.settings = settings
            resting = tuning.resting
            let r = exp(-5 / tuning.reversionMinutes)
            retained = r
            var momentum = 0.0
            var slope = 1.0
            var horizon: [Horizon] = []
            for i in 1 ... (Self.count * Self.stride) {
                momentum = r * momentum + slope
                slope *= tuning.persistence
                if i.isMultiple(of: Self.stride) {
                    horizon.append(Horizon(retention: pow(r, Double(i)), momentum: momentum))
                }
            }
            horizons = horizon
            fits = Array(repeating: Fit(settings), count: Self.count)
        }

        mutating func interrupt(clearFits: Bool) {
            tick = 0
            origins.removeAll(keepingCapacity: true)
            source = 0
            exposure = 0
            if clearFits { fits = Array(repeating: Fit(settings), count: Self.count) }
        }

        private mutating func assess(_ level: Double) {
            for i in origins.indices {
                let prior = origins[origins.count - 1 - i]
                let horizon = horizons[i]
                let r = horizon.retention
                let base = resting + r * (prior.moment.extrapolation - resting)
                let unplannedSource = source - r * prior.source
                let realizedExposure = (exposure - r * prior.exposure) / prior.moment.factor
                let predicted = base + horizon.momentum * prior.moment.disturbance + unplannedSource - realizedExposure
                fits[i].learn(
                    prior.moment.features, error: level - predicted,
                    issued: prior.issued[i].bias, settings: settings
                )
            }
        }

        mutating func update(_ now: Moment) -> Projection {
            source = retained * source + now.source
            exposure = retained * exposure + now.exposure
            let sample = tick.isMultiple(of: Self.stride)
            if sample { assess(now.level) }
            // The CGM at the instant of an announced event can label earlier forecasts.
            // From the next tick on, no older forecast is scored across a new meal/rescue.
            if now.event { origins.removeAll(keepingCapacity: true) }
            let corrections = fits.map { $0.proposal(now.features, settings: settings) }
            if sample {
                if origins.count == Self.count { origins.removeFirst() }
                origins.append(Origin(moment: now, source: source, exposure: exposure, issued: corrections))
            }
            tick += 1
            return Projection(shifts: corrections, tailWeight: settings.tailWeight)
        }
    }
}
