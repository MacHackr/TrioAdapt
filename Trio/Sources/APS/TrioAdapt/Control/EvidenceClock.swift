import Foundation

extension TrioAdapt {
    /// TA-08. How to keep completed synthetic evidence when a scheduled measurement is absent.
    enum ObservationContinuity: String, CaseIterable, Sendable {
        case restart
        case join
        case whole
        case partial

        var timeAligned: Bool { self == .whole || self == .partial }
    }

    /// The timestamp of an estimation attempt is different from a visible change of its result.
    enum EvidenceEvent: UInt8, Sendable {
        case none = 0
        case integrated = 1
        case estimated = 2
        case discarded = 3
        case expired = 4
        case reset = 5
    }

    /// Counts only elapsed five-minute intervals. Never creates a glucose value or a simulated receipt.
    struct EvidenceClock: Sendable {
        enum Completion: Equatable {
            case open
            case accept
            case discard
            case expire
        }

        let policy: ObservationContinuity
        private(set) var started = false
        private(set) var disrupted = false
        private(set) var recovering = false
        private(set) var elapsed = 0
        private(set) var unsupported = 0

        init(_ policy: ObservationContinuity) {
            self.policy = policy
        }

        /// Called once per interval, including the three observations required to rebuild a signal.
        /// The unmodified policy resets before this method sees any missing interval.
        mutating func advance(valid: Bool, observed: Int) -> Completion {
            if valid {
                started = true
                recovering = false
            } else {
                guard started, policy != .restart else { return .open }
                disrupted = true
                recovering = true
            }
            unsupported += 1
            if !valid, policy == .join {
                elapsed = 0
            } else {
                elapsed += 1
            }
            let full = elapsed == hour
            if full { elapsed = 0 }
            if full, valid, observed >= (policy == .partial ? 8 : hour) {
                unsupported = 0
                return .accept
            }
            if disrupted, unsupported >= 6 * hour { return .expire }
            return full ? .discard : .open
        }
    }
}
