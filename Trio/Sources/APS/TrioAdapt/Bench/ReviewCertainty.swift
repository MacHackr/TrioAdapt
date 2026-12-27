extension TrioAdapt {
    /// TA-18 is a retrospective information display for the synthetic daily observer only.
    /// No appointments are sent and an early answer never moves the actual action forward.
    struct ReviewCertainty: Equatable, Sendable {
        enum Lead: Int, Sendable, CaseIterable {
            case sixHours = 360
            case coverage = 140
            case twoHours = 120
            case hour = 60
            case half = 30
            case quarter = 15
            case ten = 10
            case five = 5
            case end = 0

            var index: Int { TrioAdapt.day - rawValue / 5 }
        }

        struct Options: Equatable, Sendable {
            let down: Bool
            let up: Bool
            let keep: Bool

            var offer: Bool { down || up }
            var certain: Bool { !offer || !keep && (down != up) }

            func permits(_ next: Self) -> Bool {
                (down || !next.down) && (up || !next.up) && (keep || !next.keep)
            }
        }

        /// Future readings can be missing. Each observed in-range class is a single lattice count.
        struct Prefix: Sendable {
            private(set) var steps = 0
            private var valid = 0
            private var low = 0
            private var very = 0
            private var high = 0

            mutating func record(_ sample: Int?) throws {
                guard steps < day else { throw Replay.Failure.invalidSample }
                if let sample {
                    guard (39 ... 400).contains(sample) else { throw Replay.Failure.invalidSample }
                    valid += 1
                    if sample < 70 { low += 1 }
                    if sample < 54 { very += 1 }
                    if sample > 180 { high += 1 }
                }
                steps += 1
            }

            func outcomes(locked: Bool) -> Options {
                let left = day - steps
                let total = valid + left
                guard !locked, total * 10 >= 9 * day else {
                    return Options(down: false, up: false, keep: true)
                }
                let changesDown = low * 100 > total * 4 || very * 100 > total
                let changesUp = high * 100 > total * 25 && low + left <= 2
                return Options(
                    down: (low + left) * 100 > total * 4 || (very + left) * 100 > total,
                    up: (high + left) * 100 > total * 25 && low * 100 < total,
                    keep: valid * 10 < 9 * day || !(changesDown || changesUp)
                )
            }
        }

        struct Entry: Identifiable, Equatable, Sendable {
            let id: Int
            let locked: Bool
            let changed: Bool
            let certainMinutes: Int
            let directionMinutes: Int?
            private let history: [Options]

            init(_ check: DisplayReview, values: ArraySlice<Int?>) throws {
                guard check.scheduled, check.invitation == nil, values.count == day,
                      values.allSatisfy({ $0 != nil }), (1 ... 5).contains(check.id),
                      check.event == .stable || check.event == .blocked || check.changed
                else { throw Replay.Failure.invalidSample }
                var prefix = Prefix()
                var previous = prefix.outcomes(locked: check.locked)
                var states = [previous]
                states.reserveCapacity(day + 1)
                for value in values {
                    try prefix.record(value)
                    let now = prefix.outcomes(locked: check.locked)
                    guard previous.permits(now), now.offer || now.keep else { throw Replay.Failure.invalidSample }
                    states.append(now)
                    previous = now
                }
                guard previous.certain, previous.offer == check.changed, previous.down == (check.event == .down),
                      previous.up == (check.event == .up), let resolved = states.firstIndex(where: \.certain)
                else { throw Replay.Failure.invalidSample }
                id = check.id
                locked = check.locked
                changed = check.changed
                certainMinutes = 5 * (day - resolved)
                if check.changed {
                    guard let known = states.firstIndex(where: { $0.down != $0.up }), known <= resolved,
                          certainMinutes <= (check.event == .up ? 10 : 140)
                    else { throw Replay.Failure.invalidSample }
                    directionMinutes = 5 * (day - known)
                } else {
                    guard check.locked ? resolved == 0 : certainMinutes <= 10 else { throw Replay.Failure.invalidSample }
                    directionMinutes = nil
                }
                history = states
            }

            func options(_ lead: Lead) -> Options { history[lead.index] }
        }

        let entries: [Entry]
        var edits: Int { entries.filter(\.changed).count }
        func offers(_ lead: Lead) -> Int { entries.filter { $0.options(lead).offer }.count }

        init(_ record: Readout, policy: ReviewPolicy) throws {
            guard policy == .standard, record.appointments == nil, record.cgm.count == Readout.count,
                  record.cgm.allSatisfy({ $0 != nil }) else { throw Replay.Failure.invalidSample }
            let checks = try record.inspections(policy)
            guard checks.count == 5 else { throw Replay.Failure.incomplete }
            entries = try checks.map { check in
                let end = check.id * day
                return try Entry(check, values: record.cgm[(end - day) ..< end])
            }
        }
    }
}

extension TrioAdapt.Replay {
    /// Restrict comparisons to the five nominal conditions and the actual daily arms used by TA-18.
    func supportsCertainty(with other: TrioAdapt.Arm) -> Bool {
        guard policy == .standard, policy(for: other) == .standard, !isStress else { return false }
        switch procedure {
        case .combined,
             .first,
             .memory,
             .regime,
             .regimeMemory:
            switch other {
            case .ablation,
                 .combined,
                 .commonRegime,
                 .memory,
                 .original,
                 .trio: return true
            default: return false
            }
        default: return false
        }
    }
}
