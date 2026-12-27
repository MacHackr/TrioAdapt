#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    extension TrioAdapt {
        /// TA-10. Development only, with disjoint seed ranges for fitting and subsequent checks.
        /// This module never compiles into the iPhone app.
        struct RegimeDevelopment: Sendable {
            enum Shape: String, CaseIterable, Sendable {
                case stable
                case sustained
                case pulse
                case reversal
                case gradual
                case separated
                case oscillation
                case second
            }

            enum Signal: String, CaseIterable, Sendable {
                case ordinary
                case partialReports
                case drift
                case pressure
                case scattered
                case periodic
            }

            enum History: String, CaseIterable, Sendable {
                case ablation
                case adapt
                case combined
                case memory
            }

            /// Fixed integer sampling avoids platform-dependent conversion of a floating time to a slot.
            private struct Draws {
                var state: UInt64

                mutating func next() -> UInt64 {
                    state &+= 0x9E37_79B9_7F4A_7C15
                    var word = state
                    word = (word ^ (word >> 30)) &* 0xBF58_476D_1CE4_E5B9
                    word = (word ^ (word >> 27)) &* 0x94D0_49BB_1331_11EB
                    return word ^ (word >> 31)
                }

                mutating func integer(_ low: Int, _ high: Int) -> Int {
                    low + Int(next() % UInt64(1 + high - low))
                }

                mutating func direction() -> Int {
                    next().isMultiple(of: 2) ? 1 : -1
                }
            }

            struct Design: Sendable, Codable, Equatable {
                let subject: Int
                let seed: UInt64
                let shape, history, signal: String
                let phase, onset, duration, duration2, separation, ramp: Int
                let change, secondary, profileOffset, digestion: Int
                let sensorStart, sensorLength, sensorBias, gapOffset: Int
            }

            let design: Design
            let shape: Shape
            let history: History
            let signal: Signal
            private let nonce: UInt64

            init(subject: Int, seed: UInt64) throws {
                guard let id = ForecastTraining.subjects.firstIndex(of: subject), (9992 ... 10703).contains(seed)
                else { throw Metabolism.Failure.invalidInput }
                let index = seed < 10000 ? Int(seed - 9992) : Int(seed - 10000)
                let variant = index % 8
                let source = seed < 10000 ? id % 4 : index / 8 % 4
                let sensor = (id + index / 32 + variant + source) % 6
                shape = Shape.allCases[variant]
                history = History.allCases[source]
                signal = Signal.allCases[sensor]
                nonce = seed ^ (UInt64(subject) &* 0x5899_65CC_7537_4CC3) ^ 0x1C69_B3F7_4AC4_AE35
                var rng = Draws(state: nonce)
                design = Design(
                    subject: subject, seed: seed, shape: shape.rawValue, history: history.rawValue,
                    signal: signal.rawValue, phase: rng.integer(0, day - 1), onset: rng.integer(20 * hour, 75 * hour),
                    duration: rng.integer(5 * hour, 36 * hour), duration2: rng.integer(6 * hour, 30 * hour),
                    separation: rng.integer(8 * hour, 24 * hour), ramp: rng.integer(6 * hour, 54 * hour),
                    change: rng.direction() * rng.integer(100, 370), secondary: rng.direction() * rng.integer(100, 370),
                    profileOffset: rng.integer(-140, 140), digestion: rng.integer(850, 1170),
                    sensorStart: rng.integer(day, 5 * day), sensorLength: rng.integer(day, 2 * day),
                    sensorBias: rng.direction() * rng.integer(15, 30), gapOffset: rng.integer(0, hour - 1)
                )
            }

            func hiddenLog(at tick: Int) -> Double {
                let d = design
                let age = tick - d.onset
                guard age >= 0 else { return 0 }
                let first = Double(d.change) / 1000
                let second = Double(d.secondary) / 1000
                switch shape {
                case .stable: return 0
                case .sustained: return first
                case .pulse: return age < d.duration ? first : 0
                case .reversal: return age < day + d.duration ? first : -first
                case .gradual: return first * min(1, Double(age) / Double(d.ramp))
                case .separated:
                    let start = d.duration + d.separation
                    if age < d.duration { return first }
                    return (start ..< start + d.duration2).contains(age) ? second : 0
                case .oscillation:
                    return first * sin(2 * Double.pi * Double(age % day) / Double(day))
                case .second: return age < day + d.duration ? first : second
                }
            }

            func events() -> [Stimulus] {
                let d = design
                let raw = stimuli(subject: d.subject, seed: d.seed, scenario: .stable)
                var tape = TransferTrial.rotateMeals(raw, by: d.phase)
                var meals = Draws(state: nonce ^ 0x72A7_8AC5_8ACD_2616)
                var gaps = Draws(state: nonce ^ 0x1434_1CAD_E2BB_8AB7)
                for step in tape.indices {
                    if tape[step].meal > 0 {
                        let miss = meals.integer(1, 100)
                        let reporting = meals.integer(88, 112)
                        if miss <= (signal == .partialReports ? 25 : 4) {
                            tape[step].reported = 0
                        } else {
                            tape[step].reported = (tape[step].reported * Double(reporting) / 100).rounded()
                        }
                    }
                    let local = (step + d.phase) % day
                    let age = step - d.sensorStart
                    switch signal {
                    case .ordinary,
                         .partialReports: break
                    case .drift:
                        if (0 ..< d.sensorLength).contains(age) {
                            let weight = min(1, Double(min(age, d.sensorLength - age)) / Double(6 * hour))
                            tape[step].noise += Double(d.sensorBias) * weight
                        }
                    case .pressure:
                        if (30 ..< 39).contains(local) {
                            tape[step].noise -= 55 * sin(Double(local - 29) * .pi / 10)
                        }
                    case .scattered: tape[step].missing = gaps.integer(1, 100) <= 9
                    case .periodic: tape[step].missing = (step + d.gapOffset) % hour < 2
                    }
                }
                return tape
            }

            private func perturbed<P: VirtualPlant>(_ base: VirtualWorld<P>, digestion: Double) -> VirtualWorld<P> {
                let scale = exp(Double(design.profileOffset) / 1000)
                return VirtualWorld(
                    initialPlant: base.initialPlant, tape: events(),
                    startTime: VirtualClock.baseline.addingTimeInterval(Double(design.phase) * 300),
                    policy: .fixed, allowRescue: true, profileAt: { base.profileAt($0 * scale) },
                    perturbationAt: { elapsed in
                        Perturbation(exp(hiddenLog(at: elapsed + warmup)), absorption: digestion)
                    }
                )
            }

            func world() -> ForecastTraining.World {
                let d = design
                if let profile = ForecastTraining.additional.first(where: { $0.number == d.subject }) {
                    let base = TransferTrial.makeWorld(
                        subject: profile, tape: [], minutes: 0, policy: .fixed, scenario: .stable
                    )
                    return .additional(perturbed(base, digestion: 1))
                }
                let base = Trial(subject: VirtualAdult.all[d.subject - 1], seed: d.seed, scenario: .stable, policy: .fixed)
                return .original(perturbed(base.world, digestion: Double(d.digestion) / 1000))
            }
        }
    }
#endif
