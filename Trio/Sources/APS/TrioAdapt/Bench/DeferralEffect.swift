import Foundation

extension TrioAdapt {
    /// Phone-only readout of an already completed pair. Never consulted by either scheduling loop.
    struct DeferralEffect: Sendable, Equatable {
        enum Outcome: Sendable, Equatable { case ineligible, kept, noChange, skippedChange }

        struct Difference: Equatable, Sendable {
            let inRangeMinutes, lowMinutes, veryLowMinutes: Int

            init(_ observed: ArraySlice<Int>, _ comparison: ArraySlice<Int>) {
                let left = PairedGlucose.Zones(observed)
                let right = PairedGlucose.Zones(comparison)
                inRangeMinutes = (left.inRange - right.inRange) * 5
                lowMinutes = (left.low - right.low) * 5
                veryLowMinutes = (left.veryLow - right.veryLow) * 5
            }
        }

        let outcome: Outcome
        let opportunity: Int?
        let score: Int?
        let threshold: Int
        let offered, executed, rescues: Int
        let overall: Difference
        let nextDay: Difference?

        /// Require two genuine, independently closed simulations of the scheduling experiment.
        /// Like a phone projection, this check covers visible data, not the unprojected plasma or the stimulus tape.
        init(learned: Readout, reachable: Readout) throws {
            guard case let .deferral(.learned(model), actual)? = learned.appointments,
                  case let .deferral(.reachable, control)? = reachable.appointments
            else { throw Replay.Failure.invalidSample }
            try learned.validate()
            try reachable.validate()
            let left = try learned.inspections(.standard)
            let right = try reachable.inspections(.standard)
            let x = learned.cgm.compactMap { $0 }
            let y = reachable.cgm.compactMap { $0 }
            let a = actual.first { $0.decision.features != nil }?.decision
            let b = control.first { $0.decision.features != nil }?.decision
            guard x.count == Readout.count, y.count == x.count, learned.preFactor == reachable.preFactor,
                  a?.number == b?.number, a?.features == b?.features
            else { throw Replay.Failure.invalidSample }
            opportunity = a?.number
            score = a?.score
            threshold = model.threshold
            let end: Int
            if let a {
                let slot = a.number - 1
                guard a.score != nil, right[slot].scheduled,
                      left[slot].event == right[slot].event, a.deferred == !left[slot].scheduled
                else { throw Replay.Failure.invalidSample }
                outcome = !a.deferred ? .kept : left[slot].missed ? .skippedChange : .noChange
                let t = day * a.number
                let span = t ..< (t + day)
                nextDay = Difference(x[span], y[span])
                end = outcome == .skippedChange ? t : x.count
            } else {
                outcome = .ineligible
                nextDay = nil
                end = x.count
            }
            guard x.prefix(end) == y.prefix(end),
                  learned.factors.prefix(end) == reachable.factors.prefix(end),
                  learned.edits.filter({ $0 < end }) == reachable.edits.filter({ $0 < end }),
                  end != x.count || learned.rescueCount == reachable.rescueCount
            else { throw Replay.Failure.invalidSample }
            offered = left.filter(\.scheduled).count - right.filter(\.scheduled).count
            executed = left.filter(\.changed).count - right.filter(\.changed).count
            rescues = learned.rescueCount - reachable.rescueCount
            overall = Difference(x[...], y[...])
        }
    }
}
