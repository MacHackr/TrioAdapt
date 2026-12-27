import Foundation
import Observation

extension TrioAdapt.Cohort {
    /// Decode each archive only once. A missing, malformed or mislabelled pack prevents even
    /// the first synthetic world from starting. No reference value enters the adaptive world.
    static func compute(
        _ family: Family, archive: (TrioAdapt.Replay) throws -> Data,
        simulate: (TrioAdapt.Replay) throws -> TrioAdapt.Readout = { try $0.run(.adapt) },
        progress: (Int) -> Void = { _ in }
    ) throws -> Self {
        let cases = keys(family)
        var references: [Counts] = []
        var pack: [String: TrioAdapt.Readout] = [:]
        var name: String?
        for key in cases {
            try Task.checkCancellation()
            let trial = key.trial.referenceChoice
            if trial.resourceName != name {
                pack = try trial.validatedPack(archive(trial))
                name = trial.resourceName
            }
            guard let reference = pack["\(key.scenario.rawValue)-\(key.policy.rawValue)"] else {
                throw Failure.missingArchive
            }
            references.append(try Counts(reference, key: key))
        }

        var records: [Pair] = []
        for original in references {
            try Task.checkCancellation()
            let learned = try Counts(simulate(original.key.trial), key: original.key)
            try Task.checkCancellation()
            records.append(Pair(key: original.key, learned: learned, original: original))
            progress(records.count)
        }
        try Task.checkCancellation()
        return try Self(family, records: records)
    }

    static func bundled(_ trial: TrioAdapt.Replay) throws -> Data {
        guard let url = Bundle.main.url(forResource: trial.resourceName, withExtension: "json") else {
            throw Failure.missingArchive
        }
        return try Data(contentsOf: url)
    }

    enum Event: Sendable {
        case progress(Int)
        case result(TrioAdapt.Cohort)
    }

    static func events(_ family: Family) -> AsyncThrowingStream<Event, Error> {
        AsyncThrowingStream(bufferingPolicy: .bufferingNewest(1)) { output in
            let worker = Task.detached(priority: .utility) {
                do {
                    let result = try compute(family, archive: bundled, progress: { count in
                        output.yield(.progress(count))
                    })
                    try Task.checkCancellation()
                    output.yield(.result(result))
                    output.finish()
                } catch {
                    output.finish(throwing: error)
                }
            }
            output.onTermination = { @Sendable _ in worker.cancel() }
        }
    }
}

/// Results are intentionally memory-only. A stopped or superseded worker cannot publish.
@MainActor @Observable final class TrioAdaptCohorts {
    typealias Group = TrioAdapt.Cohort
    typealias Family = Group.Family

    private(set) var progress = 0
    private(set) var running: Family?
    private(set) var error: String?
    private(set) var results: [Family: Group] = [:]
    @ObservationIgnored private var work: Task<Void, Never>?
    @ObservationIgnored private var generation = 0

    func start(_ family: Family, events: AsyncThrowingStream<Group.Event, Error>? = nil) {
        stop()
        running = family
        let id = generation
        work = Task { [weak self] in
            do {
                for try await event in events ?? Group.events(family) {
                    try Task.checkCancellation()
                    guard let self, id == generation else { return }
                    switch event {
                    case let .progress(count): progress = count
                    case let .result(result):
                        guard result.family == family else { throw Group.Failure.mismatched }
                        results[family] = result
                        stop()
                        return
                    }
                }
                throw Group.Failure.incomplete
            } catch {
                guard let self, id == generation else { return }
                stop()
                if let failure = error as? Group.Failure, failure == .missingArchive {
                    self.error = "Für diese Gruppe fehlen vollständige Trio-Referenzen in der App."
                } else {
                    self.error = "Die Gruppe konnte nicht vollständig geprüft werden. Es werden keine Teilwerte angezeigt."
                }
            }
        }
    }

    func stop() {
        generation += 1
        work?.cancel()
        work = nil
        running = nil
        progress = 0
        error = nil
    }
}
