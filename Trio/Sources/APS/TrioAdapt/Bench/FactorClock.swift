extension TrioAdapt {
    /// TA-16 explains the existing pre-event clock. The moving TA-13 twin uses a different denominator.
    struct FactorClock: Equatable, Sendable {
        enum Result: Equatable, Sendable {
            case detected(minutes: Int)
            case missed
            case excluded
            case fixed
            case notApplicable
            case inconsistent
        }

        let rising: Bool
        let ratio: Double
        let steps: Int

        init?(_ scenario: Scenario) {
            switch scenario {
            case .pulseDown,
                 .pulseUp: steps = day
            case .briefDown,
                 .briefUp: steps = 6 * hour
            case .reverse: steps = 3 * day
            default: steps = Readout.count
            }
            switch scenario {
            case .briefUp,
                 .mildUp,
                 .pulseUp,
                 .rampUp,
                 .reverse,
                 .strongUp,
                 .up: rising = true
            case .briefDown,
                 .down,
                 .mildDown,
                 .pulseDown,
                 .rampDown,
                 .strongDown: rising = false
            default: return nil
            }
            let half: Double
            switch scenario {
            case .mildDown,
                 .mildUp: half = 0.06
            case .strongDown,
                 .strongUp: half = 0.20
            default: half = 0.125
            }
            ratio = rising ? 1 + half : 1 - half
        }

        func matches(_ relative: Double) -> Bool {
            rising ? relative >= ratio : relative <= ratio
        }

        /// Bounds of the configured research programs only. No settings or device reads.
        static func bounds(_ arm: Arm) -> ClosedRange<Double>? {
            switch arm {
            case .trio: return 0.70 ... 1.20
            case .ablation: return nil
            default: return 0.65 ... 1.45
            }
        }

        func permits(_ prior: Double, in scale: ClosedRange<Double>) -> Bool {
            guard scale.contains(prior), prior.isFinite, prior > 0 else { return false }
            return matches((rising ? scale.upperBound : scale.lowerBound) / prior)
        }
    }
}

extension TrioAdapt.Readout {
    func factorResult(_ scenario: TrioAdapt.Scenario, arm: TrioAdapt.Arm) -> TrioAdapt.FactorClock.Result {
        guard let clock = TrioAdapt.FactorClock(scenario) else { return .notApplicable }
        guard let scale = TrioAdapt.FactorClock.bounds(arm) else { return .fixed }
        guard scale.contains(preFactor), factors.count == Self.count,
              factors.allSatisfy({ scale.contains($0) }) else { return .inconsistent }
        if !clock.permits(preFactor, in: scale) { return .excluded }
        if let minutes = responseMinutes(scenario) { return .detected(minutes: minutes) }
        return .missed
    }
}
