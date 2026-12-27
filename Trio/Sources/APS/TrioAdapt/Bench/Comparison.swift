import Foundation
import Observation

/// Owns just the currently visible synthetic comparison. Nothing survives app termination.
@MainActor @Observable final class TrioAdaptComparison {
    private(set) var choice = TrioAdapt.Replay()
    private(set) var adaptive: TrioAdapt.Readout?
    private(set) var fixed: TrioAdapt.Readout?
    private(set) var reference: TrioAdapt.Readout?
    private(set) var original: TrioAdapt.Readout?
    private(set) var daily: TrioAdapt.Readout?
    private var controls: [TrioAdapt.Arm: TrioAdapt.Readout] = [:]
    private(set) var fromArchive = false
    private(set) var prepared = false
    private(set) var working: TrioAdapt.Arm?
    private(set) var progress = 0.0
    private(set) var message: String?
    @ObservationIgnored private var work: Task<Void, Never>?
    @ObservationIgnored private var generation = 0

    func result(_ arm: TrioAdapt.Arm) -> TrioAdapt.Readout? {
        switch arm {
        case .trio: return reference
        case .adapt: return adaptive
        case .ablation: return fixed
        case .original: return original
        case .daily: return daily
        default: return controls[arm]
        }
    }

    func prepare(_ selection: TrioAdapt.Replay) {
        stop()
        choice = selection
        adaptive = nil
        fixed = nil
        reference = nil
        original = nil
        daily = nil
        controls.removeAll()
        fromArchive = false
        prepared = false
        launch(referenceOnly: false)
    }

    func recompute() {
        guard working == nil, adaptive != nil else { return }
        launch(referenceOnly: true)
    }

    func stop() {
        generation += 1
        work?.cancel()
        work = nil
        progress = 0
        working = nil
    }

    private func launch(referenceOnly: Bool) {
        message = nil
        working = referenceOnly ? .trio : .adapt
        progress = 0
        let current = generation
        let trial = choice
        work = Task { [weak self] in
            do {
                for try await event in trial.events(recomputeReference: referenceOnly) {
                    guard let self, !Task.isCancelled, self.generation == current else { return }
                    self.publish(event)
                }
                guard !Task.isCancelled, self?.generation == current else { return }
                if !referenceOnly { self?.prepared = true }
            } catch is CancellationError {
                return
            } catch {
                guard let self, self.generation == current else { return }
                self.message = "Der Versuch konnte nicht vollständig berechnet werden. Bitte erneut starten."
            }
            guard let self, !Task.isCancelled, self.generation == current else { return }
            self.working = nil
            self.work = nil
        }
    }

    private func publish(_ event: TrioAdapt.Replay.Event) {
        switch event {
        case let .progress(arm, step):
            working = arm
            progress = Double(step) / Double(TrioAdapt.length)
        case let .result(arm, readout, archived):
            switch arm {
            case .adapt:
                adaptive = readout
                working = choice.predictiveArms.dropFirst().first
            case .ablation: fixed = readout
            case .original: original = readout
            case .daily: daily = readout
            case .trio:
                if fromArchive, let reference, reference != readout {
                    message = "Die lokale Berechnung weicht von der archivierten Referenz ab. Sichtbar ist der lokale Lauf."
                } else if fromArchive, !archived {
                    message = "Die angezeigten Messwerte, Faktoren und Ereignisse stimmen mit der archivierten Referenz überein."
                }
                reference = readout
                fromArchive = archived
            default: controls[arm] = readout
            }
        }
    }

    deinit {
        work?.cancel()
    }
}
