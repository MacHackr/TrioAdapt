import Foundation

extension TrioAdapt.Replay {
    /// These procedures always run against a virtual plant. Device timing has no access to this selection.
    enum Procedure: String, Sendable, CaseIterable {
        case first
        case combined
        case reversible
        case calibrated
        case memory
        case regime
        case regimeMemory
        case gaps
        case notice
        case deferral

        var infersChange: Bool { self == .regime || self == .regimeMemory }

        init(_ value: TrioAdapt.ForecastMode?) {
            switch value {
            case nil: self = .first
            case .combined: self = .combined
            case .reversible: self = .reversible
            case .calibrated: self = .calibrated
            }
        }

        var forecast: TrioAdapt.ForecastMode? {
            switch self {
            case .combined: return .combined
            case .reversible: return .reversible
            case .calibrated: return .calibrated
            case .deferral,
                 .first,
                 .gaps,
                 .memory,
                 .notice,
                 .regime,
                 .regimeMemory: return nil
            }
        }

        var title: String {
            switch self {
            case .first: return "Erster Entwurf"
            case .combined: return "Kombination"
            case .reversible: return "Nur Rückkehrschätzung"
            case .calibrated: return "Nur Prognosekorrektur"
            case .memory: return "Mahlzeitengedächtnis"
            case .regime: return "Bedarfswechsel"
            case .regimeMemory: return "Bedarfswechsel mit Gedächtnis"
            case .gaps: return "Lernen mit Messlücken"
            case .notice: return "Prüftermine mit Vorlauf"
            case .deferral: return "Einmaliger Prüfaufschub"
            }
        }
    }

    var families: [Family] {
        Family.allCases.filter {
            switch $0 {
            case .coordination: return procedure == .memory || procedure == .notice || procedure == .deferral || procedure
                .infersChange
            case .offset: return procedure.infersChange || procedure == .deferral
            default: return true
            }
        }
    }

    var availableScenarios: [TrioAdapt.Scenario] {
        procedure == .gaps || procedure == .notice || procedure == .deferral ? TrioAdapt.TransferTrial.scenarios : family
            .scenarios
    }

    /// Keep a stored reference out of a comparison with missing data, including after a picker change.
    var preferredComparator: TrioAdapt.Arm {
        switch procedure {
        case .memory: return .combined
        case .regime: return .combined
        case .regimeMemory: return .memory
        case .gaps: return .restart
        case .notice: return .daily
        case .deferral: return .bound
        default: return .trio
        }
    }

    func continuing(_ previous: TrioAdapt.Arm, from old: Self) -> TrioAdapt.Arm {
        old.procedure == procedure && comparators.contains(previous) ? previous : preferredComparator
    }

    var studyName: String {
        switch procedure {
        case .memory: return family == .coordination ? "TA‑07" : "TA‑07 · Übertragung"
        case .regime,
             .regimeMemory: return family == .offset ? family.code : "TA‑10c"
        case .gaps: return "TA‑08"
        case .notice: return "TA‑09b"
        case .deferral: return "TA‑14 · Wiederholung"
        default: return isStress ? "TA‑01 · Belastung" : policy == .spaced ? "TA‑05" : family.code
        }
    }

    var procedureChoice: Procedure {
        get { procedure }
        set {
            guard newValue != procedure else { return }
            procedure = newValue
            if procedure == .memory || procedure == .notice { family = .coordination }
            if !families.contains(family) { family = .validation }
            if !deferralControllers.contains(deferralController) { deferralController = .combined }
            if !availableScenarios.contains(scenario) { scenario = .up }
            if !availableSeeds.contains(seed) { seed = availableSeeds[0] }
            if !reviewChoices.contains(policy) { policy = reviewChoices[0] }
            if policy != .spaced { dailyTrio = false }
        }
    }
}

extension TrioAdapt.Arm {
    func coordination() throws -> TrioAdapt.Coordination {
        switch self {
        case .adapt: return .memory
        case .combined: return .combined
        case .constant: return .constant
        case .current: return .current
        default: throw TrioAdapt.Replay.Failure.invalidSample
        }
    }

    func continuity() throws -> TrioAdapt.ObservationContinuity {
        switch self {
        case .adapt: return .partial
        case .restart: return .restart
        case .whole: return .whole
        case .join: return .join
        default: throw TrioAdapt.Replay.Failure.invalidSample
        }
    }
}

extension TrioAdapt.GapSchedule {
    var title: String {
        switch self {
        case .clean: return "Ohne Lücken"
        case .pair: return "Zweimal 15 Minuten täglich"
        case .block: return "30 Minuten täglich"
        case .split: return "Sechsmal 5 Minuten täglich"
        case .random: return "Sechs Zufallszeitpunkte täglich"
        case .shifted: return "Zweimal 15 Minuten, versetzt"
        case .hourly: return "5 Minuten pro Stunde"
        case .dense: return "5 Minuten pro halbe Stunde"
        case .once5: return "Einmal 5 Minuten"
        case .once90: return "Einmal 90 Minuten"
        case .once115: return "Einmal 115 Minuten"
        case .once120: return "Einmal 2 Stunden"
        case .once240: return "Einmal 4 Stunden"
        }
    }
}
