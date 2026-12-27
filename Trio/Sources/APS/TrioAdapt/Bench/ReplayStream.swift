import Foundation

extension TrioAdapt.Replay {
    /// Precomputed reference output is display-only. Neither controller can access this object.
    private struct Pack: Decodable {
        let revision: String
        let subject: Int
        let seed: UInt64
        let cases: [String: TrioAdapt.Readout]
    }

    var archiveCode: String { policy == .spaced ? "TA‑05" : family.code }

    var resourceName: String {
        let series = policy == .spaced ? "TA05" : family.rawValue
        return "\(series)-\(subject)-\(seed)"
    }

    private func reference() throws -> TrioAdapt.Readout? {
        guard procedure != .gaps, !isStress, policy != .spaced || family == .validation else { return nil }
        guard let url = Bundle.main.url(forResource: resourceName, withExtension: "json") else { return nil }
        return try readPack(Data(contentsOf: url))
    }

    func readPack(_ data: Data) throws -> TrioAdapt.Readout? {
        guard procedure != .gaps else { throw Failure.invalidSample }
        let group = try JSONDecoder().decode(Pack.self, from: data)
        let expected = TrioAdapt.TransferTrial.scenarios.flatMap { item in
            let key = item.rawValue
            return policy == .spaced ? [key + "-spaced"] : [key + "-fixed", key + "-standard"]
        }
        guard policy != .spaced || family == .validation else { throw Failure.incomplete }
        guard group.revision == family.revision, family.subjects.contains(subject), family.seeds.contains(seed),
              group.subject == subject, group.seed == seed,
              Set(group.cases.keys) == Set(expected)
        else { throw Failure.incomplete }
        let result = group.cases["\(scenario.rawValue)-\(policy.rawValue)"]
        for (name, readout) in group.cases {
            try readout.validate()
            guard !readout.cgm.contains(nil), let suffix = name.split(separator: "-").last,
                  let schedule = TrioAdapt.ReviewPolicy(rawValue: String(suffix))
            else { throw Failure.invalidSample }
            _ = try readout.inspections(schedule)
        }
        return result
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
