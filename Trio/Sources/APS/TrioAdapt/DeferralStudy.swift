#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    extension TrioAdapt {
        /// Closed TA-14 stimulus generator and experiment matrix. No arbitrary tapes, profiles or scheduling weights.
        struct DeferralStudy {
            enum Stage: String {
                case pilot
                case fit
                case select
                case test
                case replication = "repeat"

                var needsChoice: Bool { self == .test || self == .replication }

                var seeds: ClosedRange<UInt64>? {
                    switch self {
                    case .pilot: return 10992 ... 10999
                    case .fit: return 11000 ... 11127
                    case .select: return 11128 ... 11191
                    case .test: return 11192 ... 11287
                    case .replication: return nil
                    }
                }
            }

            struct Record: Encodable {
                let controller: String
                let policy: String
                let reviews: [DeferralLoop.Evaluation]
            }

            struct Manifest: Encodable {
                let stage: String
                let subject: Int
                let seed: UInt64
                let scenario: String
                let phase: Int?
                let initial: Double?
                let adaptive: Int
                let combined: Int
                let memory: Int
                let profiles: [RegimeFeedback.Profile]
                let runs: [Record]
            }

            struct Result {
                let manifest: Manifest
                let traces: [[Trial.Sample]]
            }

            static let sequence: [Scenario] = [
                .up, .down, .pulseUp, .pulseDown, .stable, .reverse, .rampUp, .rampDown,
                .strongUp, .strongDown, .mildUp, .briefUp, .bias, .compression, .unannounced, .gap
            ]

            let stage: Stage
            let subject: Int
            let seed: UInt64
            let scenario: Scenario
            let phase: Int?
            let initial: Double?

            init(stage: Stage, subject: Int, seed: UInt64, scenario: Scenario? = nil) throws {
                self.stage = stage
                self.subject = subject
                self.seed = seed
                if let range = stage.seeds {
                    guard range.contains(seed), scenario == nil, let i = ForecastTraining.subjects.firstIndex(of: subject)
                    else { throw Metabolism.Failure.invalidInput }
                    let j = Int(seed) - (stage == .pilot ? 10992 : 11000)
                    self.scenario = Self.sequence[j % Self.sequence.count]
                    phase = (43 * i + 103 * j) % day
                    initial = [0.85, 0.93, 1, 1.08, 1.15][(i + j) % 5]
                } else {
                    guard let scenario, TransferTrial.scenarios.contains(scenario) else { throw Metabolism.Failure.invalidInput }
                    self.scenario = scenario
                    phase = nil
                    initial = nil
                }
            }

            func run() throws -> Result {
                let choice = stage.needsChoice ? DeferralScore.selected : nil
                guard !stage.needsChoice || choice != nil else { throw Metabolism.Failure.invalidInput }
                if stage == .replication { return try repeatStudy(choice) }
                guard let phase, let initial else { throw Metabolism.Failure.invalidInput }
                let raw = stimuli(subject: subject, seed: seed, scenario: scenario)
                let tape = TransferTrial.rotateMeals(raw, by: phase)
                func create<P: VirtualPlant>(_ base: VirtualWorld<P>) throws -> Result {
                    let trial = VirtualWorld(
                        initialPlant: base.initialPlant, tape: tape,
                        startTime: VirtualClock.baseline.addingTimeInterval(Double(phase) * 300),
                        policy: .standard, allowRescue: true, profileAt: { base.profileAt($0 * initial) },
                        perturbationAt: { scenario.change(at: $0) }
                    )
                    return try simulate(trial, choice)
                }
                if let model = ForecastTraining.additional.first(where: { $0.number == subject }) {
                    return try create(TransferTrial.makeWorld(
                        subject: model, tape: tape, minutes: phase * 5, policy: .standard, scenario: scenario
                    ))
                }
                guard (1 ... 2).contains(subject) else { throw Metabolism.Failure.invalidInput }
                let trial = Trial(subject: VirtualAdult.all[subject - 1], seed: seed, scenario: scenario, policy: .standard)
                return try create(trial.world)
            }

            private func repeatStudy(_ choice: DeferralScore?) throws -> Result {
                if (401 ... 404).contains(subject) {
                    let trial = try OffsetTrial(number: subject, seed: seed, scenario: scenario, policy: .standard)
                    guard trial.condition != .neutral else { throw Metabolism.Failure.invalidInput }
                    return try simulate(trial.world(), choice)
                }
                let task = try RegimeEvaluation(
                    subject: subject, seed: seed, scenario: scenario, policy: .standard, option: "nominal"
                )
                switch task.plan {
                case .transfer:
                    guard let model = Hovorka.Parameters.all.first(where: { $0.number == subject })
                    else { throw Metabolism.Failure.invalidInput }
                    let trial = TransferTrial(subject: model, seed: seed, scenario: scenario, policy: .standard)
                    return try simulate(trial.world(), choice)
                case .validation:
                    let trial = try ForecastTrial(number: subject, seed: seed, scenario: scenario, policy: .standard)
                    return try simulate(trial.world(), choice)
                case .coordination:
                    let trial = try MealTrial(number: subject, seed: seed, scenario: scenario, policy: .standard)
                    return try simulate(trial.world(), choice)
                case .primary:
                    let trial = Trial(subject: VirtualAdult.all[subject - 1], seed: seed, scenario: scenario, policy: .standard)
                    return try simulate(trial.world, choice)
                case .model,
                     .settings,
                     .stress:
                    throw Metabolism.Failure.invalidInput
                }
            }

            private func simulate<P: VirtualPlant>(_ world: VirtualWorld<P>, _ choice: DeferralScore?) throws -> Result {
                var runs: [Record] = []
                var traces: [[Trial.Sample]] = []
                for controller in DeferralController.allCases {
                    if controller == .adapt, (301 ... 308).contains(subject) { continue }
                    func evaluate(_ name: String, _ rule: DeferralRule) throws -> DeferralLoop.Outcome {
                        let outcome = try DeferralLoop(controller: controller, rule: rule).simulate(world)
                        runs.append(Record(controller: controller.rawValue, policy: name, reviews: outcome.reviews))
                        traces.append(outcome.samples)
                        return outcome
                    }
                    _ = try evaluate("daily", .daily)
                    let first = try evaluate("first", .firstOpportunity)
                    if let choice {
                        let bound = try evaluate("bound", .reachable)
                        let learned = try evaluate("learned", .learned(choice))
                        let witness = learned.reviews.contains { $0.decision.deferred } ? first : bound
                        guard learned.samples == witness.samples,
                              learned.reviews.map(\.actual) == witness.reviews.map(\.actual),
                              learned.reviews.map(\.potential) == witness.reviews.map(\.potential),
                              learned.reviews.map(\.decision.scheduled) == witness.reviews.map(\.decision.scheduled)
                        else { throw Metabolism.Failure.invalidInput }
                    }
                }
                let profiles = (7 ... 13).map { RegimeFeedback.Profile(world.profileAt(Double($0) / 10), tenths: $0) }
                let manifest = Manifest(
                    stage: stage.rawValue, subject: subject, seed: seed, scenario: scenario.rawValue,
                    phase: phase, initial: initial, adaptive: PredictiveParameters.selectedIndex,
                    combined: ForecastOptions.selectedIndex, memory: MealForest.selectedIndex,
                    profiles: profiles, runs: runs
                )
                return Result(manifest: manifest, traces: traces)
            }
        }
    }
#endif
