import Foundation

extension TrioAdapt.Replay {
    /// Two initial profiles of the exact same numerical system. Never a switch during a run.
    var otherOffset: UInt64? {
        guard family == .offset, family.seeds.contains(seed) else { return nil }
        return family.seeds.first { $0 != seed }
    }

    /// The two previously selected meal policies are held fixed across the filter ablations.
    /// No inferred phase or factor is stored outside this replay.
    func regimeLoop(for arm: TrioAdapt.Arm) throws -> TrioAdapt.RegimeLoop {
        guard procedure.infersChange, predictiveArms.contains(arm),
              let response = TrioAdapt.RegimeResponse(TrioAdapt.RegimeResponse.selectedIndex)
        else { throw Failure.invalidSample }
        let method: TrioAdapt.RegimePosterior.Method
        switch arm {
        case .adapt,
             .commonRegime: method = .joint
        case .zero: method = .zero
        case .long: method = .long
        default: throw Failure.invalidSample
        }
        let remembersMeals = procedure == .regimeMemory && arm != .commonRegime
        return TrioAdapt.RegimeLoop(parameters: .selected, method: method, response: response, memory: remembersMeals)
    }

    /// TA-10c repeats the joint policies only. The optional switch experiments are separate local examples.
    func regimeNote(for arm: TrioAdapt.Arm) -> String? {
        guard procedure.infersChange else { return nil }
        switch arm {
        case .long:
            return "Zusatzsimulation. Der Vergleich lässt kurze Wechsel im Schätzmodell weg. Der äußere Verlauf bleibt gleich."
        case .zero:
            return "Zusatzsimulation. Das Vergleichsmodell setzt die anfängliche Abweichung auf null. Beide Regler starten mit denselben Einstellungen."
        case .commonRegime:
            return "Beide Verfahren schätzen Bedarfswechsel. Die Vergleichsregel verwendet die gemeinsame Mahlzeitenvorgabe."
        case .oppositeStart:
            return "Beide Kurven nutzen denselben Regler und dasselbe Modell. Nur die Anfangseinstellung ändert sich. Die beiden Verläufe zählen als ein Paar."
        case .combined,
             .memory:
            return "Beide Verfahren verwenden dieselbe Mahlzeitenregel. Der Vergleich nutzt die frühere Rückkehrschätzung."
        case .trio:
            return procedure == .regimeMemory
                ?
                "Der Vergleich umfasst auch eine andere Mahlzeitenregel. Ihr Beitrag lässt sich hier nicht vom Wechselfilter trennen."
                : "Beide Verfahren verwenden dieselbe virtuelle Mahlzeitenvorgabe."
        default: return nil
        }
    }
}
