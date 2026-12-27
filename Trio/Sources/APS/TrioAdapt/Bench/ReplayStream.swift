import Foundation

extension TrioAdapt.Replay {
    /// Precomputed reference output is display-only. Neither controller can access this object.
    private struct Pack: Decodable {
        let revision: String
        let subject: Int
        let seed: UInt64
        let cases: [String: TrioAdapt.Readout]
    }

    var archiveCode: String {
        if isStress { return "TA‑01 · Belastung" }
        return policy == .spaced ? "TA‑05" : family.code
    }

    var archiveRevision: String {
        isStress ? "7c408bf463f7cc1ee4555cd7ea96012b1351b482" : family.revision
    }

    var resourceName: String {
        let series = policy == .spaced ? "TA05" : family.rawValue
        return "\(series)-\(subject)-\(seed)"
    }

    func reference() throws -> TrioAdapt.Readout? {
        guard procedure != .gaps, policy != .spaced || family == .validation else { return nil }
        guard let url = Bundle.main.url(forResource: resourceName, withExtension: "json") else { return nil }
        let companion = Bundle.main.url(forResource: resourceName + "-zones", withExtension: "json")
        return try readPack(Data(contentsOf: url), plasma: companion.map { try Data(contentsOf: $0) })
    }

    var archivedKeys: Set<String> {
        if isStress {
            let core = TrioAdapt.TransferTrial.scenarios
            let tasks = TrioAdapt.Scenario.phoneChoices.filter { !core.contains($0) }
            return Set(tasks.map { $0.rawValue + "-fixed" })
        }
        return Set(TrioAdapt.TransferTrial.scenarios.flatMap { item in
            let key = item.rawValue
            return policy == .spaced ? [key + "-spaced"] : [key + "-fixed", key + "-standard"]
        })
    }

    func readPack(_ data: Data, plasma: Data? = nil) throws -> TrioAdapt.Readout? {
        let cases = try validatedPack(data)
        let key = "\(scenario.rawValue)-\(policy.rawValue)"
        guard var result = cases[key] else { return nil }
        if let plasma {
            let supplements = try TrioAdapt.PlasmaZones.unpack(plasma, binding: data, trial: self)
            guard let zones = supplements[key] else { throw Failure.incomplete }
            result.modelZones = zones
        }
        return result
    }

    /// Validate every member once before using a pack for a complete paired group.
    func validatedPack(_ data: Data) throws -> [String: TrioAdapt.Readout] {
        guard procedure != .gaps else { throw Failure.invalidSample }
        let group = try JSONDecoder().decode(Pack.self, from: data)
        guard policy != .spaced || family == .validation, !isStress || policy == .fixed else { throw Failure.incomplete }
        guard group.revision == archiveRevision, family.subjects.contains(subject), availableSeeds.contains(seed),
              group.subject == subject, group.seed == seed,
              Set(group.cases.keys) == archivedKeys
        else { throw Failure.incomplete }
        for (name, readout) in group.cases {
            try readout.validate()
            guard let suffix = name.split(separator: "-").last,
                  let schedule = TrioAdapt.ReviewPolicy(rawValue: String(suffix))
            else { throw Failure.invalidSample }
            if name == "gap-fixed" {
                let expected = TrioAdapt.stimuli(subject: subject, seed: seed, scenario: .gap).dropFirst(TrioAdapt.warmup)
                guard zip(readout.cgm, expected).allSatisfy({ ($0 == nil) == $1.missing }) else {
                    throw Failure.invalidSample
                }
            } else if readout.cgm.contains(nil) {
                throw Failure.invalidSample
            }
            _ = try readout.inspections(schedule)
        }
        return group.cases
    }

    enum Event: Sendable {
        case progress(TrioAdapt.Arm, Int)
        case result(TrioAdapt.Arm, TrioAdapt.Readout, archived: Bool)
    }

    /// The consumer owns cancellation. At most one synthetic world runs at a time.
    /// No device source, persistent controller state or remote service is involved.
    func events(recomputeReference: Bool = false) -> AsyncThrowingStream<Event, Error> {
        AsyncThrowingStream { stream in
            let worker = Task.detached(priority: .userInitiated) {
                do {
                    if recomputeReference {
                        let report = try referenceChoice.run(.trio) { step in
                            stream.yield(.progress(.trio, step))
                        }
                        try Task.checkCancellation()
                        stream.yield(.result(.trio, report, archived: false))
                    } else {
                        for arm in predictiveArms {
                            try Task.checkCancellation()
                            let report = try run(arm)
                            try Task.checkCancellation()
                            stream.yield(.result(arm, report, archived: false))
                        }
                        if let prior = try referenceChoice.reference() {
                            stream.yield(.result(.trio, prior, archived: true))
                        }
                    }
                    stream.finish()
                } catch {
                    stream.finish(throwing: error)
                }
            }
            stream.onTermination = { @Sendable _ in worker.cancel() }
        }
    }
}
