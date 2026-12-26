import Foundation

extension TrioAdapt {
    struct Trial: Sendable {
        let subject: VirtualAdult
        let seed: UInt64
        let scenario: Scenario
        let policy: ReviewPolicy
        var useQuestCF = false
        var allowRescue = true
        // Nuisance variation for development-only robustness checks.
        var initialScale = 1.0
        var absorptionScale = 1.0

        struct Sample: Sendable {
            let step: Int
            let sensor: Int?
            let plasma: Double
            let nadir: Double
            let truth: Perturbation
            let stimulus: Stimulus
            let review: ReviewEvent
            let scale: Double
            let rescue: Double
            let decision: BenchDecision
            let receipt: Receipt
        }

        /// One run owns the entire simulated world, including the controller and delivery state.
        /// The controller receives only an Observation. No future samples can be queried.
        func run<C: VirtualController>(
            _ initial: C,
            steps: Int = length,
            progress: ((Int) -> Void)? = nil
        ) throws -> [Sample] {
            guard (1 ... length).contains(steps) else { throw Metabolism.Failure.invalidInput }
            let tape = stimuli(subject: subject.number, seed: seed, scenario: scenario)
            let startTime = Date(timeIntervalSince1970: 1_767_222_000) // 2026-01-01 00:00 in Berlin
            var plant = Metabolism(subject)
            var pump = VirtualPump()
            var controller = initial
            var reviewer = Reviewer()
            var profile = BenchProfile(subject, scale: initialScale, useQuestCF: useQuestCF)
            var lastRescue: Int?
            var lowStreak = 0
            var samples: [Sample] = []
            samples.reserveCapacity(steps)
            for step in 0 ..< steps {
                try Task.checkCancellation()
                let event: ReviewEvent
                if step > warmup, step.isMultiple(of: day) {
                    let readings = samples.suffix(day).compactMap(\.sensor)
                    event = reviewer.review(policy, at: step, readings: readings)
                    profile = BenchProfile(subject, scale: initialScale * reviewer.scale, useQuestCF: useQuestCF)
                } else {
                    event = .none
                }
                let clock = startTime.addingTimeInterval(Double(step) * 300)
                let signal = tape[step]
                let before = plant.plasma
                let raw = min(400, max(39, (plant.interstitial + signal.noise).rounded()))
                let sensor = signal.missing ? nil : Int(raw)
                lowStreak = (sensor ?? 400) < 65 ? lowStreak + 1 : 0
                var rescue = 0.0
                if allowRescue, lowStreak >= 2, step - (lastRescue ?? -6) >= 6 {
                    rescue = 15
                    lastRescue = step
                    lowStreak = 0
                }

                let meal = profile.mealInput(announcedGrams: signal.reported)
                let observed = Observation(
                    time: clock, sensor: sensor, announcedGrams: signal.reported, rescueGrams: rescue,
                    mealUnits: meal, profile: profile, active: pump.active, previous: pump.receipt
                )
                let decision = try controller.decide(observed)
                let receipt = try pump.accept(decision, profile: profile, meal: meal)
                let change = scenario.change(at: step - warmup)
                let truth = Perturbation(
                    change.peripheral, hepatic: change.hepatic, absorption: change.absorption * absorptionScale
                )
                var nadir = before
                for minute in 0 ..< 5 {
                    try plant.advance(
                        unitsPerMinute: receipt.total / 5,
                        newMeal: minute == 0 ? signal.meal + rescue : 0,
                        perturbation: truth
                    )
                    nadir = min(nadir, plant.plasma)
                }
                samples.append(Sample(
                    step: step, sensor: sensor, plasma: before, nadir: nadir, truth: truth, stimulus: signal,
                    review: event, scale: profile.scale, rescue: rescue, decision: decision, receipt: receipt
                ))
                if (step + 1).isMultiple(of: hour) || step + 1 == steps {
                    progress?(step + 1)
                }
            }
            return samples
        }
    }
}
