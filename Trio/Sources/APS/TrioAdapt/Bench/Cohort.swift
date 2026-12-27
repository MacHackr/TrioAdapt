import Foundation

extension TrioAdapt {
    /// Local, complete groups from the same five plans as the paired reports. Every item has
    /// exactly 1,728 readings in this subset, so raw count differences give the exact signs.
    struct Cohort: Sendable {
        typealias Family = Replay.Family

        enum Failure: Error, Equatable { case incomplete, mismatched, missingArchive }

        struct Key: Hashable, Sendable {
            let subject: Int
            let seed: UInt64
            let scenario: Scenario
            let policy: ReviewPolicy

            var trial: Replay {
                var value = Replay(subject: subject, seed: seed, scenario: scenario, policy: policy)
                value.procedure = value.family.cohortProcedure
                return value
            }
        }

        static func keys(_ family: Family) -> [Key] {
            family.subjects.flatMap { subject in
                family.seeds.flatMap { seed in
                    TransferTrial.scenarios.flatMap { scenario in
                        [ReviewPolicy.fixed, .standard].map { policy in
                            Key(subject: subject, seed: seed, scenario: scenario, policy: policy)
                        }
                    }
                }
            }
        }

        struct Counts: Equatable, Sendable {
            let key: Key
            let summary: Readout.Summary
            let response, recovery: Int?
            let falseShift: Bool
            private let prior: Double
            private let range: ClosedRange<Double>

            init(_ trace: Readout, key: Key) throws {
                try trace.validate()
                _ = try trace.inspections(key.policy)
                let result = trace.summary
                guard result.measured == Readout.count else { throw Failure.incomplete }
                self.key = key
                guard let low = trace.factors.min(), let high = trace.factors.max() else { throw Failure.incomplete }
                prior = trace.preFactor
                range = low ... high
                summary = result
                response = trace.responseMinutes(key.scenario)
                recovery = trace.returnMinutes(key.scenario)
                falseShift = key.scenario == .stable && trace.falseShift
            }

            func validScale(_ arm: Arm) -> Bool {
                guard let limits = FactorClock.bounds(arm) else { return false }
                return limits.contains(prior) && limits.contains(range.lowerBound) && limits.contains(range.upperBound)
            }

            func accessible(_ arm: Arm) -> Bool {
                guard let clock = FactorClock(key.scenario), let limits = FactorClock.bounds(arm) else { return false }
                return clock.permits(prior, in: limits)
            }
        }

        struct Pair: Sendable {
            let key: Key
            let learned, original: Counts
        }

        enum Measure: CaseIterable, Sendable {
            case tir
            case below70
            case below54
            case changes
            case rescues
            case by24
            case by48
            case return24
            case falseShift

            var higherIsBetter: Bool { self == .tir || self == .by24 || self == .by48 || self == .return24 }
            var isTime: Bool { self == .tir || self == .below70 || self == .below54 }
            var isHit: Bool { self == .by24 || self == .by48 || self == .return24 || self == .falseShift }

            func applicable(to scenario: Scenario, policy: ReviewPolicy) -> Bool {
                guard TransferTrial.scenarios.contains(scenario), policy == .fixed || policy == .standard else { return false }
                switch self {
                case .changes: return policy == .standard
                case .by24: return policy == .fixed && scenario != .stable
                case .by48: return policy == .fixed && (scenario == .up || scenario == .down)
                case .return24: return policy == .fixed && (scenario == .pulseUp || scenario == .pulseDown)
                case .falseShift: return policy == .fixed && scenario == .stable
                case .below54,
                     .below70,
                     .rescues,
                     .tir: return true
                }
            }

            func value(_ counts: Counts) -> Int {
                switch self {
                case .tir: return counts.summary.inRange
                case .below70: return counts.summary.below70
                case .below54: return counts.summary.below54
                case .changes: return counts.summary.changes
                case .rescues: return counts.summary.rescues
                case .by24,
                     .by48:
                    guard let minute = counts.response else { return 0 }
                    return minute <= (self == .by24 ? 24 : 48) * 60 ? 1 : 0
                case .return24:
                    guard let minute = counts.recovery else { return 0 }
                    return minute <= 24 * 60 ? 1 : 0
                case .falseShift: return counts.falseShift ? 1 : 0
                }
            }
        }

        struct Item: Identifiable, Equatable, Sendable {
            let id: Key
            let left, right: Int
            let leftOpen, rightOpen: Bool
            var delta: Int { left - right }
        }

        struct Balance: Equatable, Sendable {
            let lower, equal, higher: Int
            init(_ values: [Int]) {
                lower = values.filter { $0 < 0 }.count
                equal = values.filter { $0 == 0 }.count
                higher = values.filter { $0 > 0 }.count
            }
        }

        struct Contrast: Sendable {
            let measure: Measure
            let items: [Item]
            var left: Int { items.reduce(0) { $0 + $1.left } }
            var right: Int { items.reduce(0) { $0 + $1.right } }
            var delta: Int { left - right }
            var pairs: Balance { Balance(items.map(\.delta)) }
            /// A descriptive subset only. Do not remove inaccessible cases from the original denominator.
            var common: [Item]? {
                guard measure == .by24 || measure == .by48 else { return nil }
                return items.filter { $0.leftOpen && $0.rightOpen }
            }

            var profiles: Balance {
                let groups = Dictionary(grouping: items) { $0.id.subject }
                // Complete groups have the same number of seeds per subject.
                return Balance(groups.values.map { $0.reduce(0) { $0 + $1.delta } })
            }

            /// Raw signs only, never the displayed percentages.
            var meets: Bool {
                if measure == .changes { return delta < 0 }
                return measure.higherIsBetter ? delta >= 0 : delta <= 0
            }
        }

        struct Check: Sendable {
            let scenario: Scenario
            let policy: ReviewPolicy
            let contrast: Contrast
        }

        let family: Family
        private let records: [Pair]

        init(_ family: Family, records: [Pair]) throws {
            let expected = Self.keys(family)
            guard expected.count == records.count else { throw Failure.incomplete }
            guard records.map(\.key) == expected,
                  records.allSatisfy({
                      $0.learned.key == $0.key && $0.original.key == $0.key &&
                          $0.learned.validScale(.adapt) && $0.original.validScale(.trio)
                  })
            else { throw Failure.mismatched }
            self.family = family
            self.records = records
        }

        func contrast(
            _ measure: Measure, scenario: Scenario, policy: ReviewPolicy, subject: Int? = nil
        ) -> Contrast? {
            guard measure.applicable(to: scenario, policy: policy) else { return nil }
            let selected = records.filter { pair in
                pair.key.scenario == scenario && pair.key.policy == policy && (subject == nil || subject == pair.key.subject)
            }
            guard !selected.isEmpty else { return nil }
            let items = selected.map { pair in
                Item(
                    id: pair.key, left: measure.value(pair.learned), right: measure.value(pair.original),
                    leftOpen: pair.learned.accessible(.adapt), rightOpen: pair.original.accessible(.trio)
                )
            }.sorted { a, b in
                if a.delta != b.delta { return measure.higherIsBetter ? a.delta < b.delta : a.delta > b.delta }
                if a.id.subject != b.id.subject { return a.id.subject < b.id.subject }
                return a.id.seed < b.id.seed
            }
            return Contrast(measure: measure, items: items)
        }

        /// Point criteria only. The profile bootstrap is reported separately in the research tables.
        func checks(subject: Int? = nil) -> [Check] {
            var results: [Check] = []
            for scenario in [Scenario.up, .down] {
                for policy in [ReviewPolicy.fixed, .standard] {
                    for measure in [Measure.tir, .below70, .below54, .changes] {
                        if let value = contrast(measure, scenario: scenario, policy: policy, subject: subject) {
                            results.append(Check(scenario: scenario, policy: policy, contrast: value))
                        }
                    }
                }
            }
            return results
        }
    }
}

extension TrioAdapt.Replay.Family {
    /// A fixed comparison per group. No selection using any of its observed outcomes.
    var cohortProcedure: TrioAdapt.Replay.Procedure {
        switch self {
        case .primary,
             .transfer: return .first
        case .validation: return .combined
        case .coordination: return .memory
        case .offset: return .regime
        }
    }
}
