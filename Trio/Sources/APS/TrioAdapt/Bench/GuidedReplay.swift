extension TrioAdapt {
    /// Named, reproducible examples of contrasting questions. No precomputed answer is presented.
    /// Each opens the ordinary experiment using the same parameters as the study.
    enum GuidedReplay: String, CaseIterable, Sendable {
        case clocks
        case temporary
        case simultaneous
        case thresholds
        case observation
        case meals
        case confounding
        case baseline

        var trial: Replay {
            var choice: Replay
            switch self {
            case .clocks:
                return Replay(subject: 3, seed: 4101, scenario: .up)
            case .temporary:
                choice = Replay(subject: 303, seed: 9201, scenario: .pulseDown)
                choice.procedure = .regime
            case .simultaneous:
                return Replay(subject: 6, seed: 4104, scenario: .up, policy: .standard)
            case .thresholds:
                return Replay(subject: 208, seed: 9101, scenario: .down, policy: .standard, method: .combined)
            case .observation:
                return Replay(subject: 202, seed: 9101, scenario: .down, policy: .standard, method: .combined)
            case .meals:
                choice = Replay(subject: 305, seed: 9201, scenario: .down)
                choice.procedure = .memory
            case .confounding:
                return Replay(subject: 3, seed: 5101, scenario: .unannounced)
            case .baseline:
                choice = Replay(subject: 403, seed: 9301, scenario: .stable)
                choice.procedure = .regime
            }
            return choice
        }

        var comparator: Arm {
            switch self {
            case .clocks,
                 .observation: return .trio
            case .meals,
                 .temporary: return .combined
            case .confounding,
                 .simultaneous: return .ablation
            case .thresholds: return .original
            case .baseline: return .oppositeStart
            }
        }

        var name: String {
            switch self {
            case .clocks: return "Faktor und Glukose"
            case .temporary: return "Ein Tag mit weniger Bedarf"
            case .simultaneous: return "Beide Richtungen im selben Modell"
            case .thresholds: return "Zwei Grenzen für Tiefs"
            case .observation: return "Sensor und Modellplasma"
            case .meals: return "Gedächtnis für Mahlzeiten"
            case .confounding: return "Fehlende Mahlzeitenmeldung"
            case .baseline: return "Zwei verschiedene Startprofile"
            }
        }

        var prompt: String {
            switch self {
            case .clocks:
                return "Wann reagiert der Faktor und wann nähert sich die Glukose dauerhaft an? Berechne unter dem Diagramm die Gegenprobe mit konstantem Bedarf und vergleiche die beiden Zeiten bei 10 mg/dl."
            case .temporary:
                return "Der Bedarf ist nach 24 Stunden wieder normal. Berechne die Gegenprobe und prüfe, ob die erste Annäherung an die ungestörte Kurve bis zum Ende anhält."
            case .simultaneous:
                return "Was bleibt vom Vorteil über sechs Tage an einzelnen Tagen übrig? Prüfe unter dem Diagramm beide Richtungen gegen den Entwurf ohne Lernen."
            case .thresholds:
                return "Vergleiche die Zahl der Profiländerungen und die Minuten unter 70 und unter 54 mg/dl. Zeigen alle drei Größen in dieselbe Richtung?"
            case .observation:
                return "Öffne unter der Kurve „Niedrige Werte · 6 Tage“. Vergleiche die Minuten unter 70 von Sensor und Modellplasma. Stimmen die Richtungen überein? Wie viele längere Abschnitte gibt es?"
            case .meals:
                return "Warum steht bei der Erkennung zweimal „Grenze“? Vergleiche die Zeiten unter 70 und 54 mg/dl sowie die Zahl der simulierten Rettungen."
            case .confounding:
                return "Der Bedarf bleibt konstant. Welche Veränderung zeigt der Faktor, wenn die Meldung für das Mittagessen fehlt?"
            case .baseline:
                return "Der Bedarf bleibt konstant. Vergleiche die beiden Startprofile und verschiebe die Zeitmarke ans Ende. Was schreibt das Modell einem späteren Wechsel zu?"
            }
        }
    }

    /// Keep a manual change and the resulting comparator selection in the same UI transaction.
    /// A named example must never stay attached to a different experiment.
    struct ReplaySetup: Equatable, Sendable {
        private(set) var guide: GuidedReplay?
        var trial = Replay() {
            didSet {
                guard trial != oldValue else { return }
                guide = nil
                comparator = trial.continuing(comparator, from: oldValue)
            }
        }

        var comparator: Arm = .trio {
            didSet {
                if comparator != oldValue { guide = nil }
            }
        }

        mutating func open(_ item: GuidedReplay) {
            trial = item.trial
            comparator = item.comparator
            guide = item
        }

        mutating func dismiss() {
            guide = nil
        }
    }
}
