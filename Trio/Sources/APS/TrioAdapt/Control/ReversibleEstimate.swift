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
            let observed: Int

            /// An empty slot has no mass, no vote and no measured intervals.
            static let absent = Self(ratio: 0, reference: 0, support: 0, observed: 0)
        }

        let settings: ReturnSettings
        private(set) var clock: EvidenceClock
        private(set) var lastEvent: EvidenceEvent = .none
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

        init(_ settings: ReturnSettings, continuity: ObservationContinuity = .restart) {
            self.settings = settings
            clock = EvidenceClock(continuity)
        }

        mutating func interrupt(long: Bool, missing: Bool = false, warming: Bool = false) {
            lastEvent = .none
            if long {
                self = Self(settings, continuity: clock.policy)
                lastEvent = .reset
                return
            }
            recentLevels.removeAll(keepingCapacity: true)
            sinceEvent = 0
            doubtful = 0
            evidence = 0
            agreement = 0
            uncertainty = 0.22
            if clock.policy != .restart, clock.started, missing || (warming && clock.recovering) {
                if clock.policy == .join { clearWindow() }
                _ = advanceClock(valid: false)
                return
            }
            clock = EvidenceClock(clock.policy)
            samples.removeAll(keepingCapacity: true)
            clearWindow()
        }

        /// On the third fresh reading the sensor is usable, but there is no preceding valid interval yet.
        mutating func finishRecovery() {
            lastEvent = .none
            if clock.recovering { _ = advanceClock(valid: false) }
        }

        private mutating func clearWindow() {
            window = BalanceWindow()
            masked = 0
        }

        private mutating func append(_ reading: Reading) {
            samples.append(reading)
            if samples.count > 24 + settings.span { samples.removeFirst() }
        }

        private mutating func advanceClock(valid: Bool) -> Bool {
            switch clock.advance(valid: valid, observed: window.count) {
            case .open: return false
            case .accept: return true
            case .discard:
                append(.absent)
                clearWindow()
                lastEvent = .discarded
            case .expire:
                self = Self(settings, continuity: clock.policy)
                lastEvent = .expired
            }
            return false
        }

        /// A fast rise without a recent announcement could also be an unreported disturbance.
        /// This flag cannot issue a meal bolus. It only weakens evidence for an upward shift.
        mutating func observe(
            from prior: Double, to level: Double, impact: DelayModel.Impact,
            profile: BenchProfile, event: Bool
        ) {
            lastEvent = .none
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
            guard advanceClock(valid: true) else { return }
            defer { clearWindow() }
            guard window.scheduled > 0, window.basal > 0, profile.sensitivity > 0 else { return }
            let relativeLoad = min(2, max(0, (window.scheduled - window.basal) / window.basal))
            let fraction = Double(window.count) / Double(hour)
            let pressure = (window.mean - (123 + 8 * relativeLoad)) * settings.pressure / profile.sensitivity * fraction
            let offset = max(-0.45 * window.basal, min(0.40 * window.basal, pressure))
            let ratio = (window.insulin + offset) / window.scheduled
            update(
                ratio: ratio, reference: window.scheduled, lowest: window.lowest,
                fractionAmbiguous: Double(masked) / Double(window.count), observed: window.count
            )
        }

        private func cycle(_ count: Int) -> Double {
            var net = 0.0
            var mass = 0.0
            for sample in samples.suffix(count) where sample.observed > 0 {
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
            var paired = 0
            let first = samples.count - settings.span
            for i in first ..< samples.count {
                let current = samples[i]
                let previous = samples[i - 24]
                guard current.observed > 0, previous.observed > 0 else { continue }
                paired += 1
                let matched = min(current.reference, previous.reference)
                let support = min(current.support, previous.support)
                let delta = min(0.55, max(-0.55, current.ratio - previous.ratio)) * support
                change += matched * delta
                magnitude += matched * abs(delta)
                weight += matched
                let vote = min(1, abs(delta) / 0.065)
                if delta > 0 { positive += vote } else { negative += vote }
            }
            guard paired >= 2 else {
                evidence = 0
                agreement = 0
                return
            }
            evidence = change / weight
            let votes = (evidence > 0 ? positive : negative) / Double(settings.span)
            let coherence = abs(change) / max(magnitude, 1E-9)
            agreement = min(1, votes * 1.5) * coherence
        }

        mutating func update(
            ratio: Double, reference: Double, lowest: Double, fractionAmbiguous: Double, observed: Int = hour
        ) {
            guard ratio.isFinite, reference.isFinite, reference > 0, lowest.isFinite,
                  (0 ... 1).contains(fractionAmbiguous), (3 ... 12).contains(settings.span),
                  (8 ... hour).contains(observed) else { return }
            let reliability = ratio > 1 ? 1 - settings.ambiguity * fractionAmbiguous : 1
            if reliability < 1 { ambiguousHours += 1 }
            append(Reading(
                ratio: min(1.85, max(0.25, ratio)), reference: reference, support: reliability, observed: observed
            ))
            lastEvent = .integrated
            guard samples.count >= 12 else { return }

            var hours = Double(samples.count)
            if clock.disrupted, clock.policy.timeAligned {
                let available = samples.suffix(24).reduce(0) { $0 + $1.observed }
                let recent = samples.suffix(3).reduce(0) { $0 + $1.observed }
                guard available >= 12 * hour, recent >= 2 * hour else { return }
                hours = Double(available) / Double(hour)
            }
            lastEvent = .estimated
            let whole = cycle(24)
            if anchor == nil, samples.count >= 24, hours >= 18 {
                anchor = 1 + settings.anchorWeight * min(0.13, max(-0.13, whole - 1))
            }
            let base = anchor ?? 1
            let daily = whole / base - 1
            let recent = cycle(settings.span) / base - 1
            let confidence = min(1, (hours - 11) / 13)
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
