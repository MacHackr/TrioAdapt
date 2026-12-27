import Foundation

extension TrioAdapt.Replay {
    var deferralControllers: [TrioAdapt.DeferralController] {
        family == .coordination ? [.combined, .memory] : [.adapt, .combined, .memory]
    }

    /// The replay accepts only the choice compiled from the preregistered split.
    func deferralRule(for arm: TrioAdapt.Arm) throws -> TrioAdapt.DeferralRule {
        guard procedure == .deferral, deferralControllers.contains(deferralController) else {
            throw Failure.invalidSample
        }
        switch arm {
        case .adapt:
            guard let fixed = TrioAdapt.DeferralScore.selected else { throw Failure.invalidSample }
            return .learned(fixed)
        case .daily: return .daily
        case .bound: return .reachable
        case .firstOpportunity: return .firstOpportunity
        default: throw Failure.invalidSample
        }
    }

    func deferralNote(for arm: TrioAdapt.Arm) -> String? {
        guard procedure == .deferral else { return nil }
        switch arm {
        case .trio:
            return "Trio verwendet die tägliche Prüfroutine. Neben der Terminwahl unterscheidet sich hier auch der Regler."
        case .daily:
            return "Beide Kurven verwenden denselben Regler. Der Vergleich prüft das Profil an allen fünf Tagen."
        case .bound:
            return "Beide Regeln lassen Termine aus, wenn keine Änderung mehr möglich ist. Nur TrioAdapt darf einmal zusätzlich auf eine Prüfung verzichten."
        case .firstOpportunity:
            return "Die Vergleichsregel lässt den ersten geeigneten Termin immer aus. TrioAdapt entscheidet einmal anhand der bisherigen Messwerte."
        default: return nil
        }
    }
}

extension TrioAdapt.ReviewSchedule {
    /// Rebuild the five decisions from the displayed measurements and previous edits only.
    /// This also consumes the one opportunity when the fitted score chooses to keep the visit.
    func verifyDeferrals(cgm: [Int?], edits: [Int]) throws {
        guard case let .deferral(rule, records) = self else { return }
        guard records.count == 5, cgm.count == TrioAdapt.Readout.count else { throw TrioAdapt.Replay.Failure.incomplete }
        var planner = TrioAdapt.DeferralRule.Planner(rule)
        for i in records.indices {
            let start = i * TrioAdapt.day
            let stop = start + TrioAdapt.day - 2
            let choice = try planner.reserve(
                number: i + 1, prefix: Array(cgm[start ..< stop]), locked: edits.contains(start)
            )
            guard choice == records[i].decision else { throw TrioAdapt.Replay.Failure.invalidSample }
        }
    }

    var deferralEvidence: [TrioAdapt.DeferralLoop.Evaluation] {
        guard case let .deferral(_, records) = self else { return [] }
        return records
    }
}
