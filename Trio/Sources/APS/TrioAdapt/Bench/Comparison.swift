import Foundation
import Observation

/// Owns just the currently visible synthetic comparison. Nothing survives app termination.
@MainActor @Observable final class TrioAdaptComparison {
    private(set) var choice = TrioAdapt.Replay()
    private(set) var adaptive: TrioAdapt.Readout?
    private(set) var fixed: TrioAdapt.Readout?
    private var display = TrioAdapt.ReferenceDisplay()
    var reference: TrioAdapt.Readout? { display.visible }
    var audit: TrioAdapt.ReferenceAudit? { display.audit }
    var fromArchive: Bool { display.fromArchive }
    private(set) var original: TrioAdapt.Readout?
    private(set) var daily: TrioAdapt.Readout?
    private var controls: [TrioAdapt.Arm: TrioAdapt.Readout] = [:]
    private(set) var prepared = false
    private(set) var working: TrioAdapt.Arm?
    private(set) var progress = 0.0
    private(set) var message: String?
    private(set) var paired: [TrioAdapt.Arm: TrioAdapt.PairedGlucose] = [:]
    private(set) var measuring = false
    private(set) var pairedMessage: String?
    private(set) var jointResults: [TrioAdapt.Arm: TrioAdapt.JointOutcome] = [:]
    private(set) var jointArm: TrioAdapt.Arm?
    private(set) var jointFailure: TrioAdapt.Arm?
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
        display = TrioAdapt.ReferenceDisplay()
        original = nil
        daily = nil
        controls.removeAll()
        paired.removeAll()
        pairedMessage = nil
        jointResults.removeAll()
        jointFailure = nil
        prepared = false
        launch(referenceOnly: false)
    }

    func recompute() {
        guard working == nil, adaptive != nil else { return }
        launch(referenceOnly: true)
    }

    /// Only after the selected histories have finished can the user request independent stable worlds.
    /// Pair an on-device reference with another on-device calculation, never with an archive.
    func measure(recomputeReference: Bool = false) {
        guard working == nil, prepared, let stable = choice.undisturbed else { return }
        let selection = choice
        let arms = selection.pairedArms.filter { arm in
            if recomputeReference { return arm == .trio && !fromArchive && reference != nil }
            return arm != .trio || fromArchive
        }
        var earlier: [TrioAdapt.Arm: TrioAdapt.Readout] = [:]
        for arm in arms {
            guard let readout = result(arm) else { return }
            earlier[arm] = readout
        }
        guard !earlier.isEmpty else { return }
        let current = generation
        pairedMessage = nil
        measuring = true
        working = recomputeReference ? .trio : .adapt
        progress = 0
        work = Task { [weak self, earlier] in
            do {
                var complete: [TrioAdapt.Arm: TrioAdapt.PairedGlucose] = [:]
                for try await event in stable.events(recomputeReference: recomputeReference) {
                    guard let self, !Task.isCancelled, self.generation == current else { return }
                    switch event {
                    case let .progress(_, step):
                        self.progress = Double(step) / Double(TrioAdapt.length)
                    case let .result(arm, projection, archived):
                        guard let prior = earlier[arm] else { continue }
                        guard complete[arm] == nil, archived == (arm == .trio && !recomputeReference) else {
                            throw TrioAdapt.Replay.Failure.invalidSample
                        }
                        complete[arm] = try TrioAdapt.PairedGlucose(
                            selection: selection, changed: prior, stable: projection
                        )
                    }
                }
                guard let self, !Task.isCancelled, self.generation == current else { return }
                guard complete.keys.count == earlier.keys.count else { throw TrioAdapt.Replay.Failure.incomplete }
                self.paired.merge(complete) { _, latest in latest }
            } catch is CancellationError {
                return
            } catch {
                guard let self, self.generation == current else { return }
                self.pairedMessage = "Die beiden Verläufe konnten nicht gemeinsam geprüft werden."
            }
            guard let self, !Task.isCancelled, self.generation == current else { return }
            self.measuring = false
            self.working = nil
            self.work = nil
        }
    }

    /// TA-15. Rebuild all eight worlds after an explicit request; the ordinary comparison stays visible.
    func compareDirections(with other: TrioAdapt.Arm) {
        guard prepared, working == nil, !choice.jointScenarios(with: other).isEmpty,
              result(other) != nil else { return }
        let current = generation
        let request = choice
        let archived = other == .trio && fromArchive
        jointResults.removeValue(forKey: other)
        jointFailure = nil
        jointArm = other
        working = other
        progress = 0
        work = Task { [weak self] in
            do {
                var complete: TrioAdapt.JointOutcome?
                for try await event in request.jointEvents(with: other, archived: archived) {
                    guard let self, !Task.isCancelled, self.generation == current else { return }
                    switch event {
                    case let .progress(step):
                        self.progress = Double(step) / Double(TrioAdapt.JointOutcome.work)
                    case let .result(result):
                        guard complete == nil, result.other == other, result.archived == archived else {
                            throw TrioAdapt.Replay.Failure.invalidSample
                        }
                        complete = result
                    }
                }
                guard let self, !Task.isCancelled, self.generation == current else { return }
                guard let complete else { throw TrioAdapt.Replay.Failure.incomplete }
                self.jointResults[other] = complete
            } catch is CancellationError {
                return
            } catch {
                guard let self, !Task.isCancelled, self.generation == current else { return }
                self.jointFailure = other
            }
            guard let self, !Task.isCancelled, self.generation == current else { return }
            self.jointArm = nil
            self.working = nil
            self.work = nil
        }
    }

    func stop() {
        generation += 1
        work?.cancel()
        work = nil
        progress = 0
        working = nil
        measuring = false
        jointArm = nil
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
                paired.removeValue(forKey: .trio)
                jointResults.removeValue(forKey: .trio)
                if jointFailure == .trio { jointFailure = nil }
                display.receive(readout, archived: archived)
            default: controls[arm] = readout
            }
        }
    }

    deinit {
        work?.cancel()
    }
}
