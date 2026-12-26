import Foundation

extension TrioAdapt {
    /// Compare complete cycles with the recent section of the *preceding* cycle.
    /// No access to calendar time, a planned switch or the simulated demand.
    struct DailyEstimate: Sendable {
        private struct Pair: Sendable {
            let actual: Double
            let reference: Double
        }

        private var samples: [Pair] = []
        private var anchor: Double?
        private(set) var uncertainty = 0.16
        private(set) var contrast = 0.0

        /// No cross-day comparison after a discontinuity. A long gap also resets
        /// the surrounding estimator and the anchor.
        mutating func interrupt() {
            samples.removeAll(keepingCapacity: true)
            contrast = 0
            uncertainty = 0.20
        }

        mutating func update(
            _ e: BalanceWindow, sensitivity: Double, parameters p: PredictiveParameters
        ) -> Double {
            guard e.scheduled.isFinite, e.scheduled > 0 else { return 1 }
            let relativeLoad = min(2, max(0, (e.scheduled - e.basal) / e.basal))
            let error = e.mean - (123 + 8 * relativeLoad)
            let correction = error * p.pressure / sensitivity
            let offset = max(-0.45 * e.basal, min(0.40 * e.basal, correction))
            let input = min(1.85 * e.scheduled, max(0.25 * e.scheduled, e.insulin + offset))
            samples.append(Pair(actual: input, reference: e.scheduled))
            let span = 8
            if samples.count > 24 + span { samples.removeFirst() }
            guard samples.count >= 12 else { return 1 }

            func ratio(_ block: ArraySlice<Pair>) -> Double {
                var actual = 0.0
                var reference = 0.0
                for sample in block {
                    actual += sample.actual
                    reference += sample.reference
                }
                return actual / reference
            }

            let cycle = ratio(samples.suffix(24))
            if anchor == nil, samples.count >= 24 {
                // A weak, bounded offset for the initial virtual profile mismatch.
                // Large changes must remain learnable even during acquisition.
                anchor = 1 + p.anchorWeight * min(0.13, max(-0.13, cycle - 1))
            }
            let daily = cycle / (anchor ?? 1)
            let short = ratio(samples.suffix(span))
            let support = min(1, Double(samples.count - 11) / 13)
            var estimated = daily
            if samples.count == 24 + span {
                let yesterday = ratio(samples.prefix(span))
                contrast = min(0.36, max(-0.36, short - yesterday))
                // Match direction of the recent level to the within-phase change.
                // This rejects repeated daily meal excursions with little day-to-day change.
                if (short - daily) * contrast > 0 {
                    let corroborated = min(abs(contrast), abs(short - daily))
                    estimated += p.acceleration * (contrast > 0 ? corroborated : -corroborated)
                }
            }
            uncertainty = min(0.24, 0.06 + 0.11 * (1 - support) + 0.28 * abs(short - daily))
            // A small neutral interval arrests low-amplitude oscillations in steady conditions.
            let delta = estimated - 1
            let gain = max(0, abs(delta) - p.deadband) / (1 - p.deadband)
            return 1 + support * (delta > 0 ? gain : -gain)
        }
    }

    /// Coefficients of an experimental model, never imported from device or therapy settings.
    struct PredictiveParameters: Sendable, Codable {
        var pressure = 0.25
        var anchorWeight = 0.4
        var acceleration = 0.2
        var deadband = 0.015
        var influence = 1.0
        var gain = 1.0
        var carbGain = 1.0
        var slopeWeight = 1.0
        var persistence = 0.84
        var reserve = 0.085
        var constraint = 94.0
        var inertia = 1.0
        var lateWeight = 1.0
        var reversionMinutes = 230.0
        var resting = 135.0

        static let original = Self()
        static let daily = Self(influence: 0.72)
    }
}
