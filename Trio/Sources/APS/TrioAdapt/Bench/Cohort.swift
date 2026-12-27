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
            let tape: ReviewSensitivity.Tape
            let response, recovery: Int?
            let falseShift: Bool
            let offers: Offers?
            private let prior: Double
            private let range: ClosedRange<Double>

            init(_ trace: Readout, key: Key) throws {
                try trace.validate()
                let reviews = try trace.inspections(key.policy)
                let result = trace.summary
                guard result.measured == Readout.count else { throw Failure.incomplete }
                self.key = key
                tape = ReviewSensitivity.Tape(trace, reviews: reviews)
                guard let low = trace.factors.min(), let high = trace.factors.max() else { throw Failure.incomplete }
                prior = trace.preFactor
                range = low ... high
                summary = result
                offers = key.policy == .standard ? try Offers(trace) : nil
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
        let rules: [ReviewSensitivity.Grid]?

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
            rules = ReviewSensitivity.grids(family, pairs: records)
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

extension TrioAdapt.Cohort {
    /// Count invitations at the same nine deadlines for the two daily worlds. The 289 states
    /// per day and the raw traces can be discarded after one pass over each verified record.
    struct Offers: Equatable, Sendable {
        typealias Lead = TrioAdapt.ReviewCertainty.Lead
        private let counts: [Lead: Int]

        init(_ record: TrioAdapt.Readout) throws {
            let rule = try TrioAdapt.ReviewCertainty(record, policy: .standard)
            counts = Dictionary(uniqueKeysWithValues: Lead.allCases.map { ($0, rule.offers($0)) })
        }

        subscript(_ lead: Lead) -> Int? { counts[lead] }
    }

    struct Deadline: Equatable, Sendable {
        let cases: Int
        var daily: Int { cases * 5 }
        let offers, referenceOffers: Int
        let edits, referenceEdits: Int
        let fewer, same, more: Int
        let both, withCGM: Int
        var timingDelta: Int { referenceOffers - daily }
        var sameRuleDelta: Int { offers - referenceOffers }

        init?(_ pairs: [Pair], at lead: Offers.Lead) {
            guard !pairs.isEmpty else { return nil }
            var left = 0, right = 0, leftEdits = 0, rightEdits = 0
            var fewer = 0, more = 0, both = 0, cgm = 0
            for pair in pairs {
                guard pair.key.policy == .standard,
                      let a = pair.learned.offers?[lead], let b = pair.original.offers?[lead] else { return nil }
                let x = pair.learned.summary
                let y = pair.original.summary
                guard (x.changes ... 5).contains(a), (y.changes ... 5).contains(b) else { return nil }
                left += a
                right += b
                leftEdits += x.changes
                rightEdits += y.changes
                if a < b { fewer += 1 }
                if a > b { more += 1 }
                if a < b, x.changes < y.changes {
                    both += 1
                    if x.inRange >= y.inRange, x.below70 <= y.below70, x.below54 <= y.below54 {
                        cgm += 1
                    }
                }
            }
            cases = pairs.count
            offers = left
            referenceOffers = right
            edits = leftEdits
            referenceEdits = rightEdits
            self.fewer = fewer
            self.more = more
            same = cases - fewer - more
            self.both = both
            withCGM = cgm
        }
    }

    func deadline(
        _ lead: Offers.Lead, scenario: TrioAdapt.Scenario? = nil, subject: Int? = nil
    ) -> Deadline? {
        let subset = records.filter { pair in
            pair.key.policy == .standard && (scenario == nil || pair.key.scenario == scenario)
                && (subject == nil || pair.key.subject == subject)
        }
        return Deadline(subset, at: lead)
    }
}

extension TrioAdapt.Cohort {
    /// TA-15. Pair exactly the same profile and seed in both directions. Counts are integers
    /// because the denominator is identical across all four complete worlds per controller.
    struct Overlap: Equatable, Sendable {
        let cases: Int
        let upOnly, downOnly, both, neither: Int
        let referenceBoth: Int

        init?(_ records: [Pair], pulse: Bool) {
            let up: TrioAdapt.Scenario = pulse ? .pulseUp : .up
            let down: TrioAdapt.Scenario = pulse ? .pulseDown : .down
            let pairs = Dictionary(grouping: records) { $0.key }
            guard !records.isEmpty, pairs.count == records.count else { return nil }
            let starts = records.filter { $0.key.scenario == up && $0.key.policy == .fixed }
            guard starts.count * 4 == records.count else { return nil }

            func glucose(_ pair: Pair) -> Bool {
                let x = pair.learned.summary
                let y = pair.original.summary
                return x.inRange >= y.inRange && x.below70 <= y.below70 && x.below54 <= y.below54
            }

            func fewer(_ pair: Pair) -> Bool {
                pair.learned.summary.changes < pair.original.summary.changes
            }

            var rise = 0, fall = 0, shared = 0, active = 0
            for origin in starts {
                func record(_ scenario: TrioAdapt.Scenario, _ policy: TrioAdapt.ReviewPolicy) -> Pair? {
                    let key = Key(subject: origin.key.subject, seed: origin.key.seed, scenario: scenario, policy: policy)
                    return pairs[key]?.first
                }
                guard let upDaily = record(up, .standard), let downFixed = record(down, .fixed),
                      let downDaily = record(down, .standard) else { return nil }

                let a = glucose(origin) && glucose(upDaily) && fewer(upDaily)
                let b = glucose(downFixed) && glucose(downDaily) && fewer(downDaily)
                if a, b { shared += 1 }
                else if a { rise += 1 }
                else if b { fall += 1 }
                if upDaily.original.summary.changes > 0, downDaily.original.summary.changes > 0 { active += 1 }
            }
            cases = starts.count
            both = shared
            upOnly = rise
            downOnly = fall
            neither = starts.count - shared - rise - fall
            referenceBoth = active
        }
    }

    func overlap(pulse: Bool, subject: Int? = nil) -> Overlap? {
        let scenarios: [TrioAdapt.Scenario] = pulse ? [.pulseUp, .pulseDown] : [.up, .down]
        let subset = records.filter { pair in
            scenarios.contains(pair.key.scenario) && (subject == nil || subject == pair.key.subject)
        }
        return Overlap(subset, pulse: pulse)
    }
}
