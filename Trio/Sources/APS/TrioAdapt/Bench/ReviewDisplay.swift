import Foundation

extension TrioAdapt.Replay {
    var isStress: Bool {
        family == .primary && !TrioAdapt.TransferTrial.scenarios.contains(scenario)
    }

    var availableSeeds: [UInt64] { isStress ? [5101, 5102] : family.seeds }

    var reviewChoices: [TrioAdapt.ReviewPolicy] {
        if isStress { return [.fixed] }
        if method == .calibrated || method == .reversible { return [.fixed, .standard] }
        return [.fixed, .standard, .spaced]
    }

    var scenarioChoice: TrioAdapt.Scenario {
        get { scenario }
        set {
            guard family.scenarios.contains(newValue) else { return }
            scenario = newValue
            if !availableSeeds.contains(seed) { seed = availableSeeds[0] }
            if !reviewChoices.contains(policy) { policy = .fixed }
        }
    }

    var methodChoice: TrioAdapt.ForecastMode? {
        get { method }
        set {
            method = newValue
            if !reviewChoices.contains(policy) { policy = .fixed }
        }
    }

    func policy(for arm: TrioAdapt.Arm) -> TrioAdapt.ReviewPolicy {
        switch arm {
        case .trio: return referenceChoice.policy
        case .daily: return .standard
        default: return policy
        }
    }

    var comparators: [TrioAdapt.Arm] {
        [.trio] + predictiveArms.filter { $0 != .adapt }
    }

    func title(for arm: TrioAdapt.Arm) -> String {
        switch arm {
        case .adapt: return "TrioAdapt"
        case .trio: return "Trio 1.1.0"
        case .ablation: return "Ohne Lernen"
        case .original: return "Erster Entwurf"
        case .daily: return "Fünf Termine"
        }
    }
}

extension TrioAdapt {
    /// An omitted inspection is always evaluated on a copy. It never advances the model or the real reviewer.
    struct DisplayReview: Equatable, Sendable, Identifiable {
        let id: Int
        let scheduled: Bool
        let event: ReviewEvent

        var changed: Bool { scheduled && (event == .up || event == .down) }
        var missed: Bool { !scheduled && (event == .up || event == .down) }
        var hour: Int { id * 24 }

        var label: String {
            switch event {
            case .down,
                 .up: return scheduled ? "Geändert" : "Anlass ausgelassen"
            case .blocked,
                 .limit: return scheduled ? "Gesperrt" : "Ausgelassen, gesperrt"
            case .stable: return scheduled ? "Unverändert" : "Ausgelassen"
            case .inadequate: return "Zu wenige Messwerte"
            case .none: return "Keine Prüfung"
            }
        }
    }
}

extension TrioAdapt.Readout {
    func inspections(_ policy: TrioAdapt.ReviewPolicy) throws -> [TrioAdapt.DisplayReview] {
        guard cgm.count == Self.count else { throw TrioAdapt.Replay.Failure.incomplete }
        guard policy != .fixed else {
            guard edits.isEmpty else { throw TrioAdapt.Replay.Failure.invalidSample }
            return []
        }
        var state = TrioAdapt.Reviewer()
        var results: [TrioAdapt.DisplayReview] = []
        for id in 1 ... 5 {
            let end = id * TrioAdapt.day
            let tick = TrioAdapt.warmup + end
            let past = cgm[(end - TrioAdapt.day) ..< end].compactMap { $0 }
            let scheduled = policy.available(at: tick)
            var observer = state
            let event = observer.review(scheduled ? policy : .standard, at: tick, readings: past)
            if scheduled { state = observer }
            results.append(TrioAdapt.DisplayReview(id: id, scheduled: scheduled, event: event))
        }
        guard edits == results.filter(\.changed).map({ $0.id * TrioAdapt.day })
        else { throw TrioAdapt.Replay.Failure.invalidSample }
        return results
    }
}
