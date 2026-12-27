import Foundation

extension TrioAdapt.Replay {
    var isStress: Bool {
        family == .primary && !TrioAdapt.TransferTrial.scenarios.contains(scenario)
    }

    var availableSeeds: [UInt64] { isStress ? [5101, 5102] : family.seeds }

    var reviewChoices: [TrioAdapt.ReviewPolicy] {
        if procedure == .notice || procedure == .deferral { return [.standard] }
        if isStress { return [.fixed] }
        if procedure == .gaps, family != .validation { return [.fixed] }
        if procedure == .gaps || procedure == .memory || procedure.infersChange { return [.fixed, .standard] }
        if method == .calibrated || method == .reversible { return [.fixed, .standard] }
        return [.fixed, .standard, .spaced]
    }

    var scenarioChoice: TrioAdapt.Scenario {
        get { scenario }
        set {
            guard availableScenarios.contains(newValue) else { return }
            scenario = newValue
            if !availableSeeds.contains(seed) { seed = availableSeeds[0] }
            if !reviewChoices.contains(policy) { policy = reviewChoices[0] }
        }
    }

    var methodChoice: TrioAdapt.ForecastMode? {
        get { method }
        set {
            procedureChoice = Procedure(newValue)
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
        case .combined: return procedure == .regime ? "Kombination ohne Wechselfilter" : "Gewöhnliche Mahlzeitenregel"
        case .memory: return "Gedächtnis ohne Wechselfilter"
        case .commonRegime: return "Wechsel ohne Gedächtnis"
        case .oppositeStart: return otherOffset.map { "Gleiches Verfahren · " + seedTitle($0) } ?? "Anderes Startprofil"
        case .zero: return "Ohne Startabweichung im Modell"
        case .long: return "Ohne kurzzeitige Zustände"
        case .constant: return "Konstante Stufe"
        case .current: return "Ohne Mahlzeitengedächtnis"
        case .restart: return "Neustart bei jeder Lücke"
        case .whole: return "Nur vollständige Stunden"
        case .join: return "Messungen aneinanderreihen"
        case .bound: return procedure == .deferral ? "Jede mögliche Änderung prüfen" : "Nur zehn Minuten Vorlauf"
        case .firstOpportunity: return "Erste Gelegenheit auslassen"
        case .unlocked: return "Nur Sperrfrist beachten"
        case .noticeOnly: return "Erste Vorlaufregel"
        case .late: return "Erste Regel mit Zusatzprüfung"
        case .spacedControl: return "Zwei feste Termine"
        }
    }
}

extension TrioAdapt {
    /// An omitted inspection is always evaluated on a copy. It never advances the model or the real reviewer.
    struct DisplayReview: Equatable, Sendable, Identifiable {
        let id: Int
        let scheduled: Bool
        let event: ReviewEvent
        var invitation: NoticePlan.Invitation?
        var locked = false

        var changed: Bool { scheduled && (event == .up || event == .down) }
        var missed: Bool { !scheduled && (event == .up || event == .down) }
        var hour: Int { id * 24 }

        var timingLabel: String? {
            switch invitation {
            case .advance: return "6 h Vorlauf"
            case .short: return "Kurzfristig"
            case .calendar: return "Fest geplant"
            case .omitted: return locked ? "Sperrfrist" : "Ohne Termin"
            case nil: return nil
            }
        }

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
        if appointments != nil, policy != .standard { throw TrioAdapt.Replay.Failure.invalidSample }
        try appointments?.verifyDeferrals(cgm: cgm, edits: edits)
        guard policy != .fixed else {
            guard edits.isEmpty else { throw TrioAdapt.Replay.Failure.invalidSample }
            return []
        }
        var state = TrioAdapt.Reviewer()
        var results: [TrioAdapt.DisplayReview] = []
        for id in 1 ... 5 {
            let end = id * TrioAdapt.day
            let tick = TrioAdapt.warmup + end
            let tape = cgm[(end - TrioAdapt.day) ..< end]
            let locked = results.last?.changed == true
            var observer = state
            let rule = policy == .spaced ? TrioAdapt.ReviewPolicy.standard : policy
            let event = observer.review(rule, at: tick, readings: tape.compactMap { $0 })
            let invitation = try appointments?.verify(day: id, tape: tape, locked: locked, potential: event)
            let scheduled = invitation.map { $0 != .omitted } ?? policy.available(at: tick)
            if scheduled { state = observer }
            results.append(TrioAdapt.DisplayReview(
                id: id, scheduled: scheduled, event: event, invitation: invitation, locked: locked
            ))
        }
        guard edits == results.filter(\.changed).map({ $0.id * TrioAdapt.day })
        else { throw TrioAdapt.Replay.Failure.invalidSample }
        return results
    }
}
