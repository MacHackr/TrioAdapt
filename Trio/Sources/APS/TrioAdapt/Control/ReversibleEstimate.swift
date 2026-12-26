import Foundation

extension TrioAdapt {
    /// TA-04 development coefficients. All timing is relative to past samples.
    struct ReturnSettings: Codable, Equatable, Sendable {
        var pressure = 0.27
        var span = 6
        var anchorWeight = 0.70
        var forward = 0.45
        var reversal = 1.15
        var ambiguity = 0.85
        var deadband = 0.018
        var riseWeight = 0.90
        var fallWeight = 1.0
    }

    /// Reversible inference of a global displacement. Clock-aligned changes are checked for
    /// direction and agreement before they can counteract a stale whole-cycle estimate.
    struct ReversibleEstimate: Sendable {
        private struct Reading: Sendable {
            let ratio: Double
            let reference: Double
            let support: Double
        }

        let settings: ReturnSettings
        private var samples: [Reading] = []
        private var anchor: Double?
        private var window = BalanceWindow()
        private var recentLevels: [Double] = []
        private var sinceEvent = 0
        private var doubtful = 0
        private var masked = 0
        private(set) var factor = 1.0
        private(set) var uncertainty = 0.15
        private(set) var opposedHours = 0
        private(set) var ambiguousHours = 0
        private(set) var evidence = 0.0
        private(set) var agreement = 0.0

        init(_ settings: ReturnSettings) {
            self.settings = settings
        }

        mutating func interrupt(long: Bool) {
            if long {
                self = Self(settings)
                return
            }
            window = BalanceWindow()
            samples.removeAll(keepingCapacity: true)
            recentLevels.removeAll(keepingCapacity: true)
            sinceEvent = 0
            doubtful = 0
            masked = 0
            evidence = 0
            agreement = 0
            uncertainty = 0.22
        }

        /// A fast rise without a recent announcement could also be an unreported disturbance.
        /// This flag cannot issue a meal bolus. It only weakens evidence for an upward shift.
        mutating func observe(
            from prior: Double, to level: Double, impact: DelayModel.Impact,
            profile: BenchProfile, event: Bool
        ) {
            sinceEvent = event ? 0 : min(day, sinceEvent + 1)
            if recentLevels.count == 6 {
                if sinceEvent >= 30, level > 135, level - recentLevels[0] > 28 {
                    doubtful = 5 * hour
                }
                recentLevels.removeFirst()
            }
            recentLevels.append(level)
            if doubtful > 0 {
                masked += 1
                doubtful -= 1
            }
            window.append(from: prior, to: level, impact: impact, profile: profile)
            guard window.count == hour else { return }
            defer {
                window = BalanceWindow()
                masked = 0
            }
            guard window.scheduled > 0, window.basal > 0, profile.sensitivity > 0 else { return }
            let relativeLoad = min(2, max(0, (window.scheduled - window.basal) / window.basal))
            let pressure = (window.mean - (123 + 8 * relativeLoad)) * settings.pressure / profile.sensitivity
            let offset = max(-0.45 * window.basal, min(0.40 * window.basal, pressure))
            let ratio = (window.insulin + offset) / window.scheduled
            update(
                ratio: ratio, reference: window.scheduled, lowest: window.lowest,
                fractionAmbiguous: Double(masked) / Double(hour)
            )
        }

        private func cycle(_ count: Int) -> Double {
            var net = 0.0
            var mass = 0.0
            for sample in samples.suffix(count) {
                net += sample.reference * (sample.ratio - 1) * sample.support
                mass += sample.reference
            }
            return 1 + net / mass
        }

        /// Pair hours from adjacent cycles. A single extreme bin cannot supply the entire contrast.
        private mutating func comparePhases() {
            var change = 0.0
            var magnitude = 0.0
            var weight = 0.0
            var positive = 0.0
            var negative = 0.0
            let first = samples.count - settings.span
            for i in first ..< samples.count {
                let current = samples[i]
                let previous = samples[i - 24]
                let matched = min(current.reference, previous.reference)
                let support = min(current.support, previous.support)
                let delta = min(0.55, max(-0.55, current.ratio - previous.ratio)) * support
                change += matched * delta
                magnitude += matched * abs(delta)
                weight += matched
                let vote = min(1, abs(delta) / 0.065)
                if delta > 0 { positive += vote } else { negative += vote }
            }
            evidence = change / weight
            let votes = (evidence > 0 ? positive : negative) / Double(settings.span)
            let coherence = abs(change) / max(magnitude, 1E-9)
            agreement = min(1, votes * 1.5) * coherence
        }

        mutating func update(ratio: Double, reference: Double, lowest: Double, fractionAmbiguous: Double) {
            guard ratio.isFinite, reference.isFinite, reference > 0, lowest.isFinite,
                  (0 ... 1).contains(fractionAmbiguous), (3 ... 12).contains(settings.span) else { return }
            let reliability = ratio > 1 ? 1 - settings.ambiguity * fractionAmbiguous : 1
            if reliability < 1 { ambiguousHours += 1 }
            samples.append(Reading(ratio: min(1.85, max(0.25, ratio)), reference: reference, support: reliability))
            if samples.count > 24 + settings.span { samples.removeFirst() }
            guard samples.count >= 12 else { return }

            let whole = cycle(24)
            if anchor == nil, samples.count >= 24 {
                anchor = 1 + settings.anchorWeight * min(0.13, max(-0.13, whole - 1))
            }
            let base = anchor ?? 1
            let daily = whole / base - 1
            let recent = cycle(settings.span) / base - 1
            let confidence = min(1, Double(samples.count - 11) / 13)
            var estimated = daily
            if samples.count == 24 + settings.span {
                comparePhases()
                let residual = recent - daily
                if residual * evidence > 0 {
                    let distance = min(abs(residual), abs(evidence)) * agreement
                    if daily * evidence < 0 {
                        // Returning evidence can remove a stale estimate but cannot flip its sign.
                        let amount = min(abs(daily), settings.reversal * distance)
                        estimated += evidence > 0 ? amount : -amount
                        if amount > 0.01 { opposedHours += 1 }
                    } else {
                        estimated += settings.forward * (evidence > 0 ? distance : -distance)
                    }
                }
            }
            let displacement = max(0, abs(estimated) - settings.deadband) / (1 - settings.deadband)
            let weight = estimated >= 0 ? settings.riseWeight : -settings.fallWeight
            let target = 1 + confidence * weight * displacement
            let allowed = lowest < 94 ? 0.0 : 0.055
            factor = min(1.45, max(0.65, factor + min(allowed, max(-0.08, target - factor))))
            if lowest < 78 { factor = min(factor, 1) }
            let spread = 0.06 + 0.11 * (1 - confidence) + 0.28 * abs(recent - daily)
            uncertainty = min(0.24, spread + 0.06 * (1 - reliability))
        }
    }
}
