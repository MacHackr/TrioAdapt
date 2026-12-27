import Foundation

extension TrioAdapt {
    /// TA-23 is retrospective and read-only. No rule here participates in a live observer,
    /// simulation step or device operation. Only the complete fixed and standard worlds enter.
    enum ReviewSensitivity {
        typealias Zones = DisplayDay.Zones

        struct Rule: Hashable, Sendable {
            var low = 12
            var veryLow = 3
            var high = 73
            var maximumLow = 2

            static let baseline = Rule()
            static let all: [Self] = {
                var rules: [Self] = []
                for low in 11 ... 13 {
                    for veryLow in 2 ... 4 {
                        for high in 72 ... 74 {
                            for maximumLow in 1 ... 3 {
                                rules.append(Rule(low: low, veryLow: veryLow, high: high, maximumLow: maximumLow))
                            }
                        }
                    }
                }
                return rules
            }()

            var code: String { [low, veryLow, high, maximumLow].map(String.init).joined(separator: "_") }

            var shifts: Int {
                [low != 12, veryLow != 3, high != 73, maximumLow != 2].filter { $0 }.count
            }

            func action(_ zones: Zones, locked: Bool) -> Int {
                if locked { return 0 }
                if zones.low >= low || zones.veryLow >= veryLow { return -1 }
                if zones.low <= maximumLow, zones.valid - zones.inRange - zones.low >= high { return 1 }
                return 0
            }
        }

        struct Tape: Equatable, Sendable {
            let days: [Zones]
            let actions: [Int]

            init(days: [Zones], actions: [Int]) {
                self.days = days
                self.actions = actions
            }

            init(_ trace: Readout, reviews: [DisplayReview]) {
                days = (0 ..< 6).map { DisplayDay($0, startMinute: 0).zones(trace) }
                if reviews.isEmpty {
                    actions = Array(repeating: 0, count: 5)
                } else {
                    actions = reviews.map { $0.changed ? ($0.event == .up ? 1 : -1) : 0 }
                }
            }

            var complete: Bool {
                days.count == 6 && actions.count == 5 && days.allSatisfy {
                    $0.valid == day && $0.veryLow >= 0 && $0.veryLow <= $0.low && $0.inRange >= 0 &&
                        $0.inRange + $0.low <= day
                }
            }
        }

        struct Bound: Equatable, Sendable {
            let lower, upper: Int
            let observedDays: Int
            let firstChange: Int

            var complete: Bool { observedDays == 6 }
        }

        struct History: Sendable {
            let fixed, daily: Tape

            init?(fixed: Tape, daily: Tape) {
                guard fixed.complete, daily.complete, fixed.actions.allSatisfy({ $0 == 0 }) else { return nil }
                // Validate every shared day, including the final one when there was no edit.
                var same = true
                var locked = false
                for i in 0 ..< 6 {
                    if same, fixed.days[i] != daily.days[i] { return nil }
                    if i < 5 {
                        let action = Rule.baseline.action(daily.days[i], locked: locked)
                        guard daily.actions[i] == action else { return nil }
                        locked = action != 0
                        if locked { same = false }
                    }
                }
                self.fixed = fixed
                self.daily = daily
            }

            func evaluate(_ rule: Rule) -> Bound {
                var canUseFixed = true
                var canUseDaily = true
                var locked = false
                var edits = 0
                var first = 0
                for i in 0 ..< 5 {
                    let zones = canUseDaily ? daily.days[i] : fixed.days[i]
                    let action = rule.action(zones, locked: locked)
                    locked = action != 0
                    if locked {
                        edits += 1
                        canUseFixed = false
                    }
                    if canUseDaily, action != daily.actions[i] {
                        canUseDaily = false
                        first = i + 1
                    }
                    if !canUseFixed, !canUseDaily {
                        // Five opportunities, with no adjacent edits, allow at most three moves
                        // from 10 tenths. The [7, 13] limits cannot constrain any legal prefix.
                        let free = max(0, 4 - i - (locked ? 1 : 0))
                        return Bound(lower: edits, upper: edits + (free + 1) / 2, observedDays: i + 1, firstChange: first)
                    }
                }
                return Bound(lower: edits, upper: edits, observedDays: 6, firstChange: first)
            }
        }

        enum Verdict: String, Sendable {
            case guaranteed
            case excluded
            case undetermined

            static func both(_ up: Self, _ down: Self) -> Self {
                if up == .excluded || down == .excluded { return .excluded }
                return up == .guaranteed && down == .guaranteed ? .guaranteed : .undetermined
            }
        }

        struct Total: Equatable, Sendable {
            private(set) var lower = 0
            private(set) var upper = 0
            private(set) var complete = 0
            private(set) var exact = 0
            private(set) var changed = 0

            mutating func add(_ bound: Bound) {
                lower += bound.lower
                upper += bound.upper
                if bound.complete { complete += 1 }
                if bound.lower == bound.upper { exact += 1 }
                if bound.firstChange != 0 { changed += 1 }
            }
        }

        /// First pair in the predetermined profile order with a different action.
        /// Opening it always shows the actual daily comparison, never a fabricated trajectory.
        struct Example: Equatable, Sendable {
            let key: Cohort.Key
            let learned, original: Bound
        }

        struct Difference: Equatable, Sendable {
            private(set) var learned = Total()
            private(set) var original = Total()
            private(set) var pairs = 0
            private(set) var bothComplete = 0

            private(set) var example: Example?

            mutating func add(_ left: Bound, _ right: Bound, key: Cohort.Key) {
                if example == nil, left.firstChange != 0 || right.firstChange != 0 {
                    example = Example(key: key, learned: left, original: right)
                }
                learned.add(left)
                original.add(right)
                pairs += 1
                if left.complete, right.complete { bothComplete += 1 }
            }

            var lower: Int { learned.lower - original.upper }
            var upper: Int { learned.upper - original.lower }

            var verdict: Verdict {
                if upper < 0 { return .guaranteed }
                return lower >= 0 ? .excluded : .undetermined
            }
        }

        struct Record: Sendable {
            let rule: Rule
            let results: [Scenario: Difference]
            let joint: Verdict
        }

        struct Grid: Sendable {
            let seed: UInt64?
            let records: [Record]

            func count(_ outcome: Verdict, single: Bool = false) -> Int {
                records.filter { (!single || $0.rule.shifts == 1) && $0.joint == outcome }.count
            }

            subscript(_ rule: Rule) -> Record? {
                records.first { $0.rule == rule }
            }
        }

        /// Pairing order and completeness of both controllers are checked by Cohort.init.
        static func grids(_ family: Replay.Family, pairs: [Cohort.Pair]) -> [Grid]? {
            guard pairs.map(\.key) == Cohort.keys(family), pairs.count.isMultiple(of: 2) else { return nil }
            let split: [UInt64?] = family == .offset ? family.seeds.map { $0 } : [nil]
            var output: [Grid] = []
            for seed in split {
                var rows = Array(repeating: [Scenario: Difference](), count: Rule.all.count)
                for i in stride(from: 0, to: pairs.count, by: 2) {
                    let fixed = pairs[i]
                    let daily = pairs[i + 1]
                    if let seed, seed != fixed.key.seed { continue }
                    guard let left = History(fixed: fixed.learned.tape, daily: daily.learned.tape),
                          let right = History(fixed: fixed.original.tape, daily: daily.original.tape)
                    else { return nil }
                    for (n, rule) in Rule.all.enumerated() {
                        rows[n][fixed.key.scenario, default: Difference()].add(
                            left.evaluate(rule), right.evaluate(rule), key: daily.key
                        )
                    }
                }
                var records: [Record] = []
                for (rule, results) in zip(Rule.all, rows) {
                    guard let up = results[.up], let down = results[.down],
                          TransferTrial.scenarios.allSatisfy({ results[$0]?.pairs == up.pairs })
                    else { return nil }
                    records.append(Record(rule: rule, results: results, joint: .both(up.verdict, down.verdict)))
                }
                output.append(Grid(seed: seed, records: records))
            }
            return output
        }
    }
}
