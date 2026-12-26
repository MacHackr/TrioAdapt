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
            let rescueSensor: Int?
            let tissue: Double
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

        var world: VirtualWorld<Metabolism> {
            VirtualWorld(
                initialPlant: Metabolism(subject),
                tape: stimuli(subject: subject.number, seed: seed, scenario: scenario),
                startTime: VirtualClock.baseline, policy: policy, allowRescue: allowRescue,
                profileAt: { BenchProfile(subject, scale: initialScale * $0, useQuestCF: useQuestCF) },
                perturbationAt: { elapsed in
                    let change = scenario.change(at: elapsed)
                    return Perturbation(
                        change.peripheral, hepatic: change.hepatic, absorption: change.absorption * absorptionScale
                    )
                }
            )
        }

        func run<C: VirtualController>(
            _ initial: C, steps: Int = length, progress: ((Int) -> Void)? = nil
        ) throws -> [Sample] {
            try world.run(initial, steps: steps, progress: progress)
        }
    }

    /// The plant, stimulus tape and hidden changes stay entirely outside the controller.
    protocol VirtualPlant: Sendable {
        var plasma: Double { get }
        var interstitial: Double { get }
        mutating func advance(unitsPerMinute: Double, newMeal: Double, perturbation: Perturbation) throws
    }

    enum VirtualClock {
        static let baseline = Date(timeIntervalSince1970: 1_767_222_000) // 2026-01-01 00:00 in Berlin
    }

    struct VirtualWorld<P: VirtualPlant>: Sendable {
        typealias Sample = Trial.Sample
        let initialPlant: P
        let tape: [Stimulus]
        let startTime: Date
        let policy: ReviewPolicy
        let allowRescue: Bool
        let profileAt: @Sendable(Double) -> BenchProfile
        let perturbationAt: @Sendable(Int) -> Perturbation

        #if TRIO_ALGORITHM_PACKAGE
            /// TA-06b diagnostic only. The app always uses a single synthetic channel.
            var alternateRescueTape: [Stimulus]?
        #endif

        /// One run owns the entire simulated world, including the controller and delivery state.
        /// The controller receives only an Observation. No future samples can be queried.
        func run<C: VirtualController>(
            _ initial: C,
            steps: Int = length,
            progress: ((Int) -> Void)? = nil
        ) throws -> [Sample] {
            guard (1 ... length).contains(steps), steps <= tape.count else { throw Metabolism.Failure.invalidInput }
            #if TRIO_ALGORITHM_PACKAGE
                if let alternateRescueTape, alternateRescueTape.count != tape.count {
                    throw Metabolism.Failure.invalidInput
                }
            #endif
            var plant = initialPlant
            var pump = VirtualPump()
            var controller = initial
            var reviewer = Reviewer()
            var profile = profileAt(1)
            var lastRescue: Int?
            var lowStreak = 0
            var samples: [Sample] = []
            samples.reserveCapacity(steps)
            for step in 0 ..< steps {
                try Task.checkCancellation()
                let event: ReviewEvent
                if policy.available(at: step) {
                    let readings = samples.suffix(day).compactMap(\.sensor)
                    event = reviewer.review(policy, at: step, readings: readings)
                    profile = profileAt(reviewer.scale)
                } else {
                    event = .none
                }
                let clock = startTime.addingTimeInterval(Double(step) * 300)
                let signal = tape[step]
                let before = plant.plasma
                let tissue = plant.interstitial
                let raw = min(400, max(39, (tissue + signal.noise).rounded()))
                let sensor = signal.missing ? nil : Int(raw)
                #if TRIO_ALGORITHM_PACKAGE
                    let rescueSensor: Int?
                    if let other = alternateRescueTape?[step] {
                        let parallel = min(400, max(39, (tissue + other.noise).rounded()))
                        rescueSensor = other.missing ? nil : Int(parallel)
                    } else {
                        rescueSensor = sensor
                    }
                #else
                    let rescueSensor = sensor
                #endif
                lowStreak = (rescueSensor ?? 400) < 65 ? lowStreak + 1 : 0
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
                let truth = perturbationAt(step - warmup)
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
                    step: step, sensor: sensor, rescueSensor: rescueSensor, tissue: tissue,
                    plasma: before, nadir: nadir, truth: truth, stimulus: signal,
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

extension TrioAdapt.Metabolism: TrioAdapt.VirtualPlant {}
