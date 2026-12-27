import Foundation

extension TrioAdapt {
    /// Evidence created by the selected synthetic simulation. Never decoded from a reference pack or a device.
    enum ReviewSchedule: Equatable, Sendable {
        case first(NoticePlan, [NoticePlan.Evaluation])
        case timed(ReviewTiming, [ReviewTiming.Evaluation])
        case deferral(DeferralRule, [DeferralLoop.Evaluation])

        static func simulate<P: VirtualPlant>(
            _ arm: Arm, world: VirtualWorld<P>, controller: Coordination, progress: ((Int) -> Void)?
        ) throws -> (samples: [Trial.Sample], log: Self) {
            let plan: NoticePlan
            switch arm {
            case .adapt,
                 .bound:
                let mode: ReviewTiming = arm == .adapt ? .hybrid : .bound
                let result = try mode.simulate(world, controller: controller, progress: progress)
                return (result.samples, .timed(mode, result.reviews))
            case .daily: plan = .daily
            case .unlocked: plan = .unlocked
            case .noticeOnly: plan = .notice
            case .late: plan = .late
            case .spacedControl: plan = .spaced
            default: throw Replay.Failure.invalidSample
            }
            let result = try plan.simulate(world, controller: controller, model: .selected, progress: progress)
            return (result.samples, .first(plan, result.reviews))
        }

        /// Re-derive the actual offer from the two causal prefixes. The observer remains an independent check.
        func verify(day number: Int, tape: ArraySlice<Int?>, locked: Bool, potential: ReviewEvent) throws -> NoticePlan
            .Invitation
        {
            guard (1 ... 5).contains(number), tape.count == day else { throw Replay.Failure.invalidSample }
            let offer: NoticePlan.Invitation
            let observed: String
            switch self {
            case let .first(plan, records):
                guard records.count == 5 else { throw Replay.Failure.incomplete }
                let actual = records[number - 1]
                let reservation = try plan.reserve(
                    number: number, prefix: Array(tape.prefix(NoticeInput.size)), locked: locked, model: .selected
                )
                offer = try reservation.resolve(Array(tape.suffix(6 * hour)))
                guard actual.reservation == reservation, actual.invitation == offer, actual.potential == potential.rawValue
                else { throw Replay.Failure.invalidSample }
                observed = actual.actual
            case let .timed(mode, records):
                guard records.count == 5 else { throw Replay.Failure.incomplete }
                let actual = records[number - 1]
                let proposal = try mode.plan(
                    number: number, prefix: Array(tape.prefix(NoticeInput.size)), locked: locked
                )
                let result = try proposal.close(prefix: Array(tape.dropLast(2)))
                guard result == actual.decision, actual.potential == potential.rawValue,
                      result.scheduled || (potential != .up && potential != .down)
                else { throw Replay.Failure.invalidSample }
                offer = result.invitation
                observed = actual.actual
            case let .deferral(rule, records):
                guard records.count == 5 else { throw Replay.Failure.incomplete }
                let record = records[number - 1]
                let choice = record.decision
                guard choice.number == number, choice.locked == locked, record.potential == potential.rawValue,
                      choice.scheduled || potential != .down,
                      choice.scheduled || potential != .up || choice.deferred
                else { throw Replay.Failure.invalidSample }
                offer = choice.scheduled ? (rule == .daily ? .calendar : .short) : .omitted
                observed = record.actual
            }
            let expected: ReviewEvent = offer == .omitted ? .none : potential
            guard expected.rawValue == observed else { throw Replay.Failure.invalidSample }
            return offer
        }
    }
}
