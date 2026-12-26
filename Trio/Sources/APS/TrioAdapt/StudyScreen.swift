#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    extension TrioAdapt {
        /// Closed, deterministic search design, compiled only into the development harness.
        /// This function cannot select a held-out subject or a custom set of device parameters.
        enum StudyScreen {
            static func candidate(_ index: Int) -> PredictiveParameters {
                if index == 0 { return .daily }
                func value(_ base: Int, _ low: Double, _ high: Double) -> Double {
                    var n = index
                    var fraction = 1.0
                    var point = 0.0
                    while n > 0 {
                        fraction /= Double(base)
                        point += fraction * Double(n % base)
                        n /= base
                    }
                    return low + point * (high - low)
                }
                return PredictiveParameters(
                    pressure: value(2, 0.08, 0.42),
                    anchorWeight: value(3, 0.15, 0.85),
                    acceleration: value(5, 0.05, 0.38),
                    deadband: value(7, 0, 0.05),
                    influence: value(11, 0.50, 1),
                    gain: value(13, 0.68, 1.30),
                    carbGain: value(17, 0.82, 1.14),
                    slopeWeight: value(19, 0.45, 1.5),
                    persistence: value(23, 0.62, 0.91),
                    reserve: value(29, 0.025, 0.16),
                    constraint: value(31, 86, 108),
                    inertia: value(37, 0.35, 3.2),
                    lateWeight: value(41, 0.35, 2.3),
                    reversionMinutes: value(43, 125, 365),
                    resting: value(47, 122, 145)
                )
            }

            struct Row: Encodable {
                let subject: Int
                let seed: Int
                let scenario: String
                let notInRange, low, veryLow, plasmaLow, rescues: Int
                let factorError: Double
                let falseShift: Bool
            }

            struct Result: Encodable {
                let index: Int
                let stage: Int
                let parameters: PredictiveParameters
                let rows: [Row]
            }

            static func score(_ samples: [Trial.Sample], trial: Trial) throws -> Row {
                let prior = samples[(warmup - day) ..< warmup].map(\.decision.factor).sorted()
                let anchor = (prior[day / 2 - 1] + prior[day / 2]) * 0.5
                var outside = 0, low = 0, veryLow = 0, plasmaLow = 0, rescues = 0
                var error = 0.0
                var positive = 0, negative = 0
                var falseShift = false
                for i in warmup ..< length {
                    let s = samples[i]
                    guard let cgm = s.sensor else { throw Metabolism.Failure.invalidState }
                    if cgm < 70 || cgm > 180 { outside += 1 }
                    if cgm < 70 { low += 1 }
                    if cgm < 54 { veryLow += 1 }
                    if s.plasma < 70 { plasmaLow += 1 }
                    if s.rescue > 0 { rescues += 1 }
                    let ratio = s.decision.factor / anchor
                    error += abs(ratio - s.truth.peripheral)
                    if trial.scenario == .stable {
                        if ratio >= 1.125 { positive += 1 }
                        if ratio <= 0.875 { negative += 1 }
                        if i >= warmup + 6 * hour {
                            let old = samples[i - 6 * hour].decision.factor / anchor
                            if old >= 1.125 { positive -= 1 }
                            if old <= 0.875 { negative -= 1 }
                        }
                        if max(positive, negative) * 5 >= 4 * 6 * hour { falseShift = true }
                    }
                }
                return Row(
                    subject: trial.subject.number, seed: Int(trial.seed), scenario: trial.scenario.rawValue,
                    notInRange: outside, low: low, veryLow: veryLow, plasmaLow: plasmaLow, rescues: rescues,
                    factorError: error / Double(length - warmup), falseShift: falseShift
                )
            }

            static func run(index: Int, stage: Int) throws {
                let parameters = candidate(index)
                var rows: [Row] = []
                let seeds = stage == 1 ? 211 ... 212 : 301 ... 306
                var scenarios: [Scenario] = [.stable, .up, .down, .pulseUp, .pulseDown]
                if stage == 2 { scenarios.append(contentsOf: [.reverse, .unannounced, .slowAbsorption]) }
                for subject in VirtualAdult.all.prefix(2) {
                    for seed in seeds {
                        for scenario in scenarios {
                            var trial = Trial(subject: subject, seed: UInt64(seed), scenario: scenario, policy: .fixed)
                            if stage == 2 {
                                trial.initialScale = [0.85, 0.90, 1, 1, 1.10, 1.15][seed - 301]
                                trial.absorptionScale = [1.12, 0.83, 1, 1.20, 1, 0.90][seed - 301]
                            }
                            let trace = try trial.run(PredictiveController(.daily, parameters: parameters))
                            rows.append(try score(trace, trial: trial))
                        }
                    }
                }
                let output = Result(index: index, stage: stage, parameters: parameters, rows: rows)
                let encoder = JSONEncoder()
                encoder.outputFormatting = .sortedKeys
                try FileHandle.standardOutput.write(contentsOf: encoder.encode(output))
            }
        }
    }
#endif
