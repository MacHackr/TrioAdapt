#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    extension TrioAdapt {
        /// Closed, synthetic development and reserved follow-up sets. See REGIME_FEEDBACK.md.
        enum RegimeFeedback {
            static let start = 20 * hour
            static let selection: ClosedRange<UInt64> = 10576 ... 10639
            static let tests: ClosedRange<UInt64> = 10640 ... 10703
            static let pilot: ClosedRange<UInt64> = 9992 ... 9999

            struct Variant {
                let name: String
                let index: Int
                let method: RegimePosterior.Method?
                let response: RegimeResponse?

                init(_ name: String, _ index: Int) throws {
                    self.name = name
                    self.index = index
                    if name == "control", index == -1 {
                        method = nil
                        response = nil
                    } else {
                        guard let mode = RegimePosterior.Method(rawValue: name), let setting = RegimeResponse(index)
                        else { throw Metabolism.Failure.invalidInput }
                        method = mode
                        response = setting
                    }
                }

                func perform<P: VirtualPlant>(
                    _ world: VirtualWorld<P>, memory: Bool
                ) throws -> [Trial.Sample] {
                    guard let method, let response else {
                        return try (memory ? Coordination.memory : .combined).simulate(world)
                    }
                    return try RegimeLoop(
                        parameters: .selected, method: method, response: response, memory: memory
                    ).simulate(world)
                }
            }

            struct Profile: Codable, Equatable {
                let tenths: Int
                let scale, hourly, sensitivity, gramsPerUnit: Double

                init(_ p: BenchProfile, tenths: Int) {
                    self.tenths = tenths
                    scale = p.scale
                    hourly = p.hourly
                    sensitivity = p.sensitivity
                    gramsPerUnit = p.gramsPerUnit
                }
            }

            struct Row: Codable, Equatable {
                let subject: Int
                let seed: UInt64
                let arm: String
                let index: Int
                let meal, review: String
                var observed = 0
                var sensorIn = 0
                var sensorLow = 0
                var sensorVeryLow = 0
                var plasmaIn = 0
                var plasmaLow = 0
                var plasmaVeryLow = 0
                var rescues = 0
                var edits = 0
                var blocked = 0
                var minSensor = 401
                var minNadir = Double.greatestFiniteMagnitude
                var reductions = 0

                init(
                    _ samples: [Trial.Sample], trial: RegimeDevelopment, arm: Variant, memory: Bool,
                    policy: ReviewPolicy
                ) throws {
                    guard samples.count == length else { throw Metabolism.Failure.invalidState }
                    subject = trial.design.subject
                    seed = trial.design.seed
                    self.arm = arm.name
                    index = arm.index
                    meal = memory ? "memory" : "common"
                    review = policy.rawValue
                    for sample in samples[start...] {
                        if let value = sample.sensor {
                            observed += 1
                            minSensor = min(minSensor, value)
                            if (70 ... 180).contains(value) { sensorIn += 1 }
                            if value < 70 { sensorLow += 1 }
                            if value < 54 { sensorVeryLow += 1 }
                        }
                        if (70 ... 180).contains(sample.plasma) { plasmaIn += 1 }
                        if sample.plasma < 70 { plasmaLow += 1 }
                        if sample.plasma < 54 { plasmaVeryLow += 1 }
                        minNadir = min(minNadir, sample.nadir)
                        if sample.rescue > 0 { rescues += 1 }
                        if sample.review == .up || sample.review == .down { edits += 1 }
                        if sample.review == .blocked { blocked += 1 }
                        if sample.receipt.meal < sample.profileMeal { reductions += 1 }
                    }
                    guard observed > 0, minNadir.isFinite, minNadir > 0,
                          memory || reductions == 0, policy != .fixed || (edits == 0 && blocked == 0)
                    else { throw Metabolism.Failure.invalidState }
                }
            }

            struct Evidence: Codable, Equatable {
                let design: RegimeDevelopment.Design
                let profiles: [Profile]
                let rows: [Row]
            }

            struct Result {
                let evidence: Evidence
                let traces: [[Trial.Sample]]
            }

            static func run(subject: Int, seed: UInt64, single: Variant? = nil) throws -> Result {
                guard pilot.contains(seed) || selection.contains(seed) || (tests.contains(seed) && single != nil)
                else { throw Metabolism.Failure.invalidInput }
                if selection.contains(seed), let single, single.name != "control", single.name != "joint" {
                    throw Metabolism.Failure.invalidInput
                }
                let trial = try RegimeDevelopment(subject: subject, seed: seed)
                let variants: [Variant]
                if let single {
                    variants = [single]
                } else {
                    variants = try [Variant("control", -1)] + (0 ..< 36).map { try Variant("joint", $0) }
                }
                switch trial.world() {
                case let .original(world): return try evaluate(trial, world, variants, retain: single != nil)
                case let .additional(world): return try evaluate(trial, world, variants, retain: single != nil)
                }
            }

            private static func evaluate<P: VirtualPlant>(
                _ trial: RegimeDevelopment, _ base: VirtualWorld<P>, _ variants: [Variant], retain: Bool
            ) throws -> Result {
                let profiles = (7 ... 13).map { Profile(base.profileAt(Double($0) / 10), tenths: $0) }
                var rows: [Row] = []
                var traces: [[Trial.Sample]] = []
                for memory in [false, true] {
                    for policy in [ReviewPolicy.fixed, .standard] {
                        let world = VirtualWorld(
                            initialPlant: base.initialPlant, tape: base.tape, startTime: base.startTime,
                            policy: policy, allowRescue: true, profileAt: base.profileAt, perturbationAt: base.perturbationAt
                        )
                        for variant in variants {
                            let samples = try variant.perform(world, memory: memory)
                            rows.append(try Row(samples, trial: trial, arm: variant, memory: memory, policy: policy))
                            if retain { traces.append(samples) }
                        }
                    }
                }
                return Result(evidence: Evidence(design: trial.design, profiles: profiles, rows: rows), traces: traces)
            }
        }
    }
#endif
