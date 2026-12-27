import Foundation

extension TrioAdapt {
    /// Durations only. A successful timing call says nothing about delivery or glucose effect.
    struct BenchTiming: Equatable, Sendable {
        enum Limit: Equatable, Sendable { case sensor, callback, both }

        /// Shared by expiration, the live readout and the retrospective tick summary.
        /// A strictly negative balance means the inclusive window has closed.
        struct Balance: Equatable, Sendable {
            let remaining: TimeInterval
            let limiting: Limit

            init(sensor: TimeInterval, callback: TimeInterval) {
                remaining = min(sensor, callback)
                limiting = sensor == callback ? .both : (sensor < callback ? .sensor : .callback)
            }
        }

        struct Intervals: Equatable, Sendable {
            let atAdmission: TimeInterval
            let untilClaim: TimeInterval
            let untilReply: TimeInterval
            let untilAPS: TimeInterval
            let elapsed: TimeInterval
            let remaining: TimeInterval
            let limiting: Limit

            init?(
                measured: Date, admitted: Date, claimed: Date, confirmed: Date, advanced: Date,
                maximumAge: TimeInterval, responseTimeout: TimeInterval
            ) {
                guard maximumAge.isFinite, responseTimeout.isFinite, maximumAge > 0, responseTimeout > 0,
                      measured <= admitted, admitted <= claimed, claimed <= confirmed, confirmed <= advanced else { return nil }
                let age = advanced.timeIntervalSince(measured)
                let delay = advanced.timeIntervalSince(admitted)
                guard age.isFinite, delay.isFinite, age <= maximumAge, delay <= responseTimeout else { return nil }
                atAdmission = admitted.timeIntervalSince(measured)
                untilClaim = claimed.timeIntervalSince(admitted)
                untilReply = confirmed.timeIntervalSince(claimed)
                untilAPS = advanced.timeIntervalSince(confirmed)
                elapsed = delay
                let balance = Balance(sensor: maximumAge - age, callback: responseTimeout - delay)
                remaining = balance.remaining
                limiting = balance.limiting
            }
        }

        struct Tick: Equatable, Sendable {
            let number: Int
            let intervals: Intervals
        }

        /// Only the latest tick and the one with least headroom since the last deliberate start.
        private(set) var latest: Tick?
        private(set) var tightest: Tick?

        mutating func record(_ sample: Intervals) {
            let tick = Tick(number: (latest?.number ?? 0) + 1, intervals: sample)
            latest = tick
            if let tightest, tightest.intervals.remaining <= sample.remaining { return }
            tightest = tick
        }
    }
}
