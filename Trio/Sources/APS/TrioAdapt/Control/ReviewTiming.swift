import Foundation

extension TrioAdapt {
    /// TA-09b. Reachability of a change by the synthetic five-day observer only.
    /// No assumption about sensor velocity, probability or how a person would act.
    struct ReviewBound: Equatable, Sendable {
        let down: Bool
        let up: Bool

        var bits: Int { (down ? 1 : 0) + (up ? 2 : 0) }
        var possible: Bool { down || up }

        init(prefix: [Int?], remaining: Int, locked: Bool) throws {
            guard (0 ... day).contains(remaining), prefix.count == day - remaining,
                  prefix.allSatisfy({ $0.map { (39 ... 400).contains($0) } ?? true })
            else { throw Metabolism.Failure.invalidInput }
            let values = prefix.compactMap { $0 }
            let total = values.count + remaining
            guard !locked, total * 10 >= 9 * day else {
                down = false
                up = false
                return
            }
            let low = values.filter { $0 < 70 }.count
            let very = values.filter { $0 < 54 }.count
            let high = values.filter { $0 > 180 }.count
            // Witnesses are completions with only 39s or only 400s. A missing value cannot improve either extremum.
            down = 100 * (low + remaining) > 4 * total || 100 * (very + remaining) > total
            up = 100 * (high + remaining) > 25 * total && 100 * low < total
        }
    }

    /// The early calculation may add advance appointments. It cannot suppress the last check.
    enum ReviewTiming: String, Sendable, CaseIterable, Encodable {
        case bound
        case hybrid

        struct Proposal: Equatable, Sendable, Encodable {
            let number: Int
            let mode: ReviewTiming
            let locked: Bool
            let prior: NoticePlan.Reservation?

            /// Called before the last two measurements exist. A prior invitation is irrevocable.
            func close(prefix: [Int?]) throws -> Decision {
                let bound = try ReviewBound(prefix: prefix, remaining: 2, locked: locked)
                let book: NoticePlan.Invitation
                if prior?.advance == .advance {
                    book = .advance
                } else {
                    book = bound.possible ? .short : .omitted
                }
                return Decision(proposal: self, directions: bound.bits, invitation: book)
            }
        }

        struct Decision: Equatable, Sendable, Encodable {
            let proposal: Proposal
            let directions: Int
            let invitation: NoticePlan.Invitation
            var scheduled: Bool { invitation != .omitted }
        }

        struct Evaluation: Equatable, Sendable, Encodable {
            let decision: Decision
            let potential: String
            let actual: String
        }

        struct Outcome: Sendable {
            let samples: [Trial.Sample]
            let reviews: [Evaluation]
        }

        func plan(number: Int, prefix: @autoclosure () -> [Int?], locked: Bool) throws -> Proposal {
            guard (1 ... 5).contains(number) else { throw Metabolism.Failure.invalidInput }
            let early: NoticePlan.Reservation?
            switch self {
            case .bound: early = nil
            case .hybrid:
                early = try NoticePlan.notice.reserve(number: number, prefix: prefix(), locked: locked, model: .priority)
            }
            return Proposal(number: number, mode: self, locked: locked, prior: early)
        }

        func simulate<P: VirtualPlant>(
            _ world: VirtualWorld<P>, controller: Coordination, progress: ((Int) -> Void)? = nil
        ) throws -> Outcome {
            guard world.policy == .standard else { throw Metabolism.Failure.invalidInput }
            switch controller {
            case .combined:
                var meals = ProfileMeals()
                return try run(world, meals: &meals, progress: progress)
            case .memory:
                var meals = try MealCoordinator(.memory, forest: MealForest.compiled.get(), index: MealForest.selectedIndex)
                return try run(world, meals: &meals, progress: progress)
            case .constant,
                 .current:
                throw Metabolism.Failure.invalidInput
            }
        }

        private func run<P: VirtualPlant, M: MealPolicy>(
            _ world: VirtualWorld<P>, meals: inout M, progress: ((Int) -> Void)?
        ) throws -> Outcome {
            let predictive = PredictiveController(experiment: .combined, options: .selected)
            var state = try VirtualWorld<P>.Evolution(world, initial: predictive)
            var samples: [Trial.Sample] = []
            samples.reserveCapacity(length)
            var reviews: [Evaluation] = []
            var prior: Proposal?
            var final: Decision?
            var locked = false
            // The daily observer is an audit copy. Its event must never determine whether a review is scheduled.
            var daily = Reviewer()

            while state.step < length {
                let t = state.step
                let number = reviews.count + 1
                let stop = warmup + number * day
                let begin = stop - day
                if number <= 5, t == begin + NoticeInput.size {
                    prior = try plan(number: number, prefix: samples[begin ..< t].map(\.sensor), locked: locked)
                }
                if number <= 5, t == stop - 2 {
                    guard let prior, prior.number == number else { throw Metabolism.Failure.invalidInput }
                    final = try prior.close(prefix: samples[begin ..< t].map(\.sensor))
                }
                if t == stop {
                    guard let finalDecision = final, finalDecision.proposal.number == number else {
                        throw Metabolism.Failure.invalidInput
                    }
                    let sample = try state.next(meals: &meals, allowReview: finalDecision.scheduled)
                    let event = daily.review(.standard, at: t, readings: samples[begin ..< t].compactMap(\.sensor))
                    let change = event == .up || event == .down
                    guard sample.review == (finalDecision.scheduled ? event : .none),
                          !change || finalDecision.scheduled, sample.scale == daily.scale
                    else { throw Metabolism.Failure.invalidInput }
                    reviews.append(Evaluation(decision: finalDecision, potential: event.rawValue, actual: sample.review.rawValue))
                    locked = sample.review == .up || sample.review == .down
                    prior = nil
                    final = nil
                    samples.append(sample)
                } else {
                    samples.append(try state.next(meals: &meals, allowReview: false))
                }
                if state.step.isMultiple(of: hour) { progress?(state.step) }
            }
            guard reviews.count == 5, prior == nil, final == nil, samples.count == length else {
                throw Metabolism.Failure.invalidInput
            }
            return Outcome(samples: samples, reviews: reviews)
        }
    }
}
