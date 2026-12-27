import Foundation

extension TrioAdapt {
    /// TA-09. A scheduling intervention in a synthetic world. This type has no notification or storage API.
    enum NoticePlan: String, Sendable, CaseIterable, Encodable {
        case daily
        case unlocked
        case spaced
        case notice
        case late

        enum Invitation: String, Sendable, Encodable {
            case calendar
            case advance
            case short
            case omitted
        }

        /// Available at hour 18, before the next six hours are simulated. No profile value is an input.
        struct Reservation: Equatable, Sendable, Encodable {
            let number: Int
            let plan: NoticePlan
            let locked: Bool
            let insufficient: Bool
            let up: Int64
            let down: Int64
            let forecast: Bool
            let advance: Invitation

            /// Only the separate short-notice experiment may read this block for planning.
            func resolve(_ tail: @autoclosure () -> [Int?]) throws -> Invitation {
                guard plan == .late, advance == .omitted, !locked else { return advance }
                let more = tail()
                let expected = 6 * hour
                guard more.count == expected, more.allSatisfy({ $0.map { (39 ... 400).contains($0) } ?? true })
                else { throw Metabolism.Failure.invalidInput }
                let seen = more.compactMap { $0 }
                return seen.count * 10 < expected * 9 || seen.contains(where: { $0 < 70 }) ? .short : .omitted
            }
        }

        func reserve(number: Int, prefix: [Int?], locked: Bool, model: NoticeModel) throws -> Reservation {
            guard (1 ... 5).contains(number) else { throw Metabolism.Failure.invalidInput }
            let input = try NoticeInput(prefix, locked: locked)
            let forecast = try model.invite(input)
            let advance: Invitation
            switch self {
            case .daily: advance = .calendar
            case .unlocked: advance = locked ? .omitted : .calendar
            case .spaced: advance = number.isMultiple(of: 2) ? .calendar : .omitted
            case .late,
                 .notice: advance = forecast ? .advance : .omitted
            }
            return try Reservation(
                number: number, plan: self, locked: locked, insufficient: input.insufficient,
                up: model.up.value(input), down: model.down.value(input), forecast: forecast, advance: advance
            )
        }

        struct Evaluation: Equatable, Sendable, Encodable {
            let reservation: Reservation
            let invitation: Invitation
            let potential: String
            let actual: String

            var scheduled: Bool { invitation != .omitted }
        }

        struct Outcome: Sendable {
            let samples: [Trial.Sample]
            let reviews: [Evaluation]
        }

        func simulate<P: VirtualPlant>(
            _ world: VirtualWorld<P>, controller: Coordination, model: NoticeModel, progress: ((Int) -> Void)? = nil
        ) throws -> Outcome {
            guard world.policy == .standard else { throw Metabolism.Failure.invalidInput }
            switch controller {
            case .combined:
                var meals = ProfileMeals()
                return try run(world, meals: &meals, model: model, progress: progress)
            case .memory:
                var meals = try MealCoordinator(.memory, forest: MealForest.compiled.get(), index: MealForest.selectedIndex)
                return try run(world, meals: &meals, model: model, progress: progress)
            case .constant,
                 .current:
                throw Metabolism.Failure.invalidInput
            }
        }

        private func run<P: VirtualPlant, M: MealPolicy>(
            _ world: VirtualWorld<P>, meals: inout M, model: NoticeModel, progress: ((Int) -> Void)?
        ) throws -> Outcome {
            let prediction = PredictiveController(experiment: .combined, options: .selected)
            var state = try VirtualWorld<P>.Evolution(world, initial: prediction)
            var samples: [Trial.Sample] = []
            samples.reserveCapacity(length)
            var reviews: [Evaluation] = []
            var reservation: Reservation?
            var locked = false
            var observer = Reviewer()

            while state.step < length {
                let t = state.step
                let number = reviews.count + 1
                let stop = warmup + number * day
                let begin = stop - day
                if number <= 5, t == begin + NoticeInput.size {
                    reservation = try reserve(
                        number: number, prefix: samples[begin ..< t].map(\.sensor), locked: locked, model: model
                    )
                }

                if t == stop {
                    guard let prior = reservation, prior.number == number else { throw Metabolism.Failure.invalidInput }
                    let invitation = try prior.resolve(samples[(t - 6 * hour) ..< t].map(\.sensor))
                    let allowed = invitation != .omitted
                    // A non-invited review happens only in the audit copy; it cannot change the active world.
                    var copy = observer
                    let potential = copy.review(.standard, at: t, readings: samples[begin ..< t].compactMap(\.sensor))
                    let sample = try state.next(meals: &meals, allowReview: allowed)
                    guard sample.review == (allowed ? potential : ReviewEvent.none) else {
                        throw Metabolism.Failure.invalidInput
                    }
                    if allowed { observer = copy }
                    locked = sample.review == .up || sample.review == .down
                    reviews.append(Evaluation(
                        reservation: prior, invitation: invitation, potential: potential.rawValue, actual: sample.review.rawValue
                    ))
                    reservation = nil
                    samples.append(sample)
                } else {
                    samples.append(try state.next(meals: &meals, allowReview: false))
                }
                if state.step.isMultiple(of: hour) { progress?(state.step) }
            }
            guard reviews.count == 5, reservation == nil, samples.count == length else {
                throw Metabolism.Failure.invalidInput
            }
            return Outcome(samples: samples, reviews: reviews)
        }
    }
}
