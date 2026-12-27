import Foundation

extension TrioAdapt {
    enum DeferralController: String, Sendable, CaseIterable {
        case adapt
        case combined
        case memory

        var predictive: PredictiveController {
            if self == .adapt { return PredictiveController(learning: true) }
            return PredictiveController(experiment: .combined, options: .selected)
        }
    }

    struct DeferralLoop: Sendable {
        struct Evaluation: Sendable, Equatable, Encodable {
            let decision: DeferralRule.Decision
            let potential: String
            let actual: String
            var changed: Bool { actual == ReviewEvent.up.rawValue || actual == ReviewEvent.down.rawValue }
        }

        struct Outcome: Sendable {
            let samples: [Trial.Sample]
            let reviews: [Evaluation]
        }

        let controller: DeferralController
        let rule: DeferralRule

        func simulate<P: VirtualPlant>(
            _ world: VirtualWorld<P>, progress: ((Int) -> Void)? = nil
        ) throws -> Outcome {
            guard world.policy == .standard else { throw Metabolism.Failure.invalidInput }
            if controller == .memory {
                var policy = try MealCoordinator(.memory, forest: MealForest.compiled.get(), index: MealForest.selectedIndex)
                return try run(world, meals: &policy, progress: progress)
            }
            var policy = ProfileMeals()
            return try run(world, meals: &policy, progress: progress)
        }

        private func run<P: VirtualPlant, M: MealPolicy>(
            _ world: VirtualWorld<P>, meals: inout M, progress: ((Int) -> Void)?
        ) throws -> Outcome {
            var state = try VirtualWorld<P>.Evolution(world, initial: controller.predictive)
            var planner = DeferralRule.Planner(rule)
            var pending: DeferralRule.Decision?
            var samples: [Trial.Sample] = []
            samples.reserveCapacity(length)
            var records: [Evaluation] = []
            var prior = Reviewer()
            while state.step < length {
                let t = state.step
                let number = records.count + 1
                let end = warmup + number * day
                let begin = end - day
                if number <= 5, t == end - 2 {
                    guard pending == nil else { throw Metabolism.Failure.invalidInput }
                    // Called BEFORE the measurement of this time step. Never inspect a completed
                    // day or the trial's hidden scenario when making the scheduling decision.
                    pending = try planner.reserve(
                        number: number, prefix: samples[begin ..< t].map(\.sensor), locked: records.last?.changed == true
                    )
                }
                if t == end {
                    guard let decision = pending, decision.number == number else {
                        throw Metabolism.Failure.invalidInput
                    }
                    let sample = try state.next(meals: &meals, allowReview: decision.scheduled)
                    // The independent reviewer verifies the offer after consumption. Its copy
                    // advances only when this run actually offered the review.
                    var copy = prior
                    let potential = copy.review(.standard, at: t, readings: samples[begin ..< t].compactMap(\.sensor))
                    if decision.scheduled { prior = copy }
                    guard sample.review == (decision.scheduled ? potential : .none),
                          sample.scale == world.profileAt(prior.scale).scale,
                          potential != .down || decision.scheduled,
                          potential != .up || decision.scheduled || decision.deferred
                    else { throw Metabolism.Failure.invalidInput }
                    records.append(Evaluation(
                        decision: decision, potential: potential.rawValue, actual: sample.review.rawValue
                    ))
                    pending = nil
                    samples.append(sample)
                } else {
                    samples.append(try state.next(meals: &meals, allowReview: false))
                }
                if state.step.isMultiple(of: hour) { progress?(state.step) }
            }
            guard records.count == 5, pending == nil, planner.next == 6 else { throw Metabolism.Failure.invalidInput }
            return Outcome(samples: samples, reviews: records)
        }
    }
}
