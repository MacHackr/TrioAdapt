import Foundation

extension TrioAdapt {
    /// TA-15. All six glucose conditions and the actual profile edits of one simulated profile and seed.
    /// The phone does not project the metabolic model's plasma. Its result is the primary CGM check only.
    struct JointOutcome: Equatable, Sendable {
        struct Glucose: Equatable, Sendable {
            let inRange, low, veryLow: Int
            var meets: Bool { inRange >= 0 && low <= 0 && veryLow <= 0 }

            init(_ first: ArraySlice<Int>, _ second: ArraySlice<Int>) {
                let x = PairedGlucose.Zones(first)
                let y = PairedGlucose.Zones(second)
                inRange = (x.inRange - y.inRange) * 5
                low = (x.low - y.low) * 5
                veryLow = (x.veryLow - y.veryLow) * 5
            }
        }

        struct Pair: Equatable, Sendable {
            let glucose: Glucose
            let days: [Glucose]
            let edits, referenceEdits: Int
            let rescueDifference: Int
            let response, referenceResponse: Int?
            let recovery, referenceRecovery: Int?

            init(_ x: Readout, _ y: Readout, scenario: Scenario, policy: ReviewPolicy) throws {
                try x.validate()
                try y.validate()
                _ = try x.inspections(policy)
                _ = try y.inspections(policy)
                let first = x.cgm.compactMap { $0 }
                let second = y.cgm.compactMap { $0 }
                guard first.count == Readout.count, second.count == first.count,
                      x.appointments == nil, y.appointments == nil,
                      policy == .standard || policy == .fixed else { throw Replay.Failure.invalidSample }
                glucose = Glucose(first[...], second[...])
                days = stride(from: 0, to: Readout.count, by: day).map { start in
                    let range = start ..< (start + day)
                    return Glucose(first[range], second[range])
                }
                edits = x.edits.count
                referenceEdits = y.edits.count
                rescueDifference = x.rescueCount - y.rescueCount
                response = x.responseMinutes(scenario)
                referenceResponse = y.responseMinutes(scenario)
                recovery = x.returnMinutes(scenario)
                referenceRecovery = y.returnMinutes(scenario)
            }
        }

        struct Direction: Equatable, Sendable {
            let scenario: Scenario
            let fixed, reviewed: Pair
            var fewer: Bool { reviewed.edits < reviewed.referenceEdits }
            var meets: Bool { fewer && fixed.glucose.meets && reviewed.glucose.meets }
            var failuresByDay: [Int] {
                fixed.days.indices.compactMap { fixed.days[$0].meets && reviewed.days[$0].meets ? nil : $0 + 1 }
            }

            init(scenario: Scenario, fixed: (Readout, Readout), reviewed: (Readout, Readout)) throws {
                self.scenario = scenario
                self.fixed = try Pair(fixed.0, fixed.1, scenario: scenario, policy: .fixed)
                self.reviewed = try Pair(reviewed.0, reviewed.1, scenario: scenario, policy: .standard)
                for (initial, changed) in [(fixed.0, reviewed.0), (fixed.1, reviewed.1)] {
                    let end = changed.edits.first ?? Readout.count
                    guard initial.preFactor == changed.preFactor,
                          initial.cgm.prefix(end) == changed.cgm.prefix(end),
                          initial.factors.prefix(end) == changed.factors.prefix(end),
                          end < Readout.count || initial.rescueCount == changed.rescueCount
                    else { throw Replay.Failure.invalidSample }
                }
            }
        }

        let other: Arm
        let archived: Bool
        let rise, fall: Direction
        var meets: Bool { rise.meets && fall.meets }

        enum Event: Sendable { case progress(Int), result(JointOutcome) }
        static let work = 8 * length
    }
}

extension TrioAdapt.Replay {
    /// Only the specified procedure pairs, the five nominal groups and a matched duration.
    func jointScenarios(with other: TrioAdapt.Arm) -> [TrioAdapt.Scenario] {
        guard families.contains(family), family.subjects.contains(subject), family.seeds.contains(seed),
              policy == .fixed || policy == .standard, !dailyTrio, comparators.contains(other)
        else { return [] }
        let allowed: [TrioAdapt.Arm]
        switch procedure {
        case .first: allowed = [.trio, .ablation]
        case .combined: allowed = [.trio, .original]
        case .memory: allowed = [.trio, .combined]
        case .regime: allowed = [.trio, .combined]
        case .regimeMemory: allowed = [.trio, .memory, .commonRegime]
        default: return []
        }
        guard allowed.contains(other) else { return [] }
        switch scenario {
        case .down,
             .up: return [.up, .down]
        case .pulseDown,
             .pulseUp: return [.pulseUp, .pulseDown]
        default: return []
        }
    }

    /// The caller chooses one reference source for all four worlds. Publish no partial result.
    func joint(
        with other: TrioAdapt.Arm, archived: Bool,
        progress: ((Int) -> Void)? = nil
    ) throws -> TrioAdapt.JointOutcome {
        let directions = jointScenarios(with: other)
        guard directions.count == 2, !archived || other == .trio else { throw Failure.invalidSample }
        var done = 0
        func trajectory(_ trial: Self, _ arm: TrioAdapt.Arm) throws -> TrioAdapt.Readout {
            try Task.checkCancellation()
            let data: TrioAdapt.Readout
            if arm == .trio, archived {
                guard let original = try trial.referenceChoice.reference() else { throw Failure.incomplete }
                data = original
            } else {
                let choice = arm == .trio ? trial.referenceChoice : trial
                data = try choice.run(arm) { tick in progress?(done + tick) }
            }
            try Task.checkCancellation()
            done += TrioAdapt.length
            progress?(done)
            return data
        }
        func direction(_ scenario: TrioAdapt.Scenario) throws -> TrioAdapt.JointOutcome.Direction {
            var trial = self
            trial.scenario = scenario
            trial.policy = .fixed
            let fixed = try (trajectory(trial, .adapt), trajectory(trial, other))
            trial.policy = .standard
            let reviewed = try (trajectory(trial, .adapt), trajectory(trial, other))
            return try TrioAdapt.JointOutcome.Direction(scenario: scenario, fixed: fixed, reviewed: reviewed)
        }
        let rise = try direction(directions[0])
        let fall = try direction(directions[1])
        try Task.checkCancellation()
        return TrioAdapt.JointOutcome(other: other, archived: archived, rise: rise, fall: fall)
    }

    func jointEvents(
        with other: TrioAdapt.Arm, archived: Bool
    ) -> AsyncThrowingStream<TrioAdapt.JointOutcome.Event, Error> {
        AsyncThrowingStream { stream in
            let worker = Task.detached(priority: .userInitiated) {
                do {
                    let report = try joint(with: other, archived: archived) { stream.yield(.progress($0)) }
                    try Task.checkCancellation()
                    stream.yield(.result(report))
                    stream.finish()
                } catch {
                    stream.finish(throwing: error)
                }
            }
            stream.onTermination = { @Sendable _ in worker.cancel() }
        }
    }
}
