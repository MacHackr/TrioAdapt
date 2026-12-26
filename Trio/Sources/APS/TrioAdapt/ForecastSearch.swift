#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    extension TrioAdapt {
        /// Closed TA-04 development matrix. Candidate selection and the loss live outside the controller.
        enum ForecastSearch {
            static let short: [Scenario] = [.up, .down, .pulseUp, .pulseDown, .stable, .reverse, .unannounced]

            static func candidate(_ index: Int) throws -> ForecastOptions {
                guard (0 ... 512).contains(index) else { throw Metabolism.Failure.invalidInput }
                if index == 0 { return .init() }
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
                return ForecastOptions(
                    change: ReturnSettings(
                        pressure: value(2, 0.10, 0.42),
                        span: Int(value(3, 3, 11)),
                        anchorWeight: value(5, 0.2, 0.95),
                        forward: value(7, 0.04, 0.75),
                        reversal: value(11, 0.35, 2.10),
                        ambiguity: value(13, 0.30, 1),
                        deadband: value(17, 0, 0.05),
                        riseWeight: value(19, 0.60, 1.15),
                        fallWeight: value(23, 0.72, 1.25)
                    ),
                    prediction: CalibrationSettings(
                        gain: value(29, 0.08, 0.95),
                        tailWeight: value(31, 0.02, 1),
                        halfLife: value(37, 12, 90),
                        ridge: value(41, 1.5, 18),
                        clip: value(43, 20, 70)
                    )
                )
            }

            struct Row: Codable, Equatable {
                let subject, seed: Int
                let scenario, policy: String
                var tape = ""
                var observed = 0, outside = 0, low = 0, veryLow = 0
                var modelLow = 0, modelVeryLow = 0
                var dayTwo = 0, dayTwoOutside = 0
                var rescues = 0, edits = 0, prevented = 0
                var reactionSteps = 0, returnSteps = 0, falseShift = 0
            }

            struct Result: Encodable {
                let index: Int
                let stage: Int
                let parameters: ForecastOptions?
                let rows: [Row]
            }

            static func matrix(stage: Int) throws -> [ForecastTraining] {
                guard (1 ... 2).contains(stage) else { throw Metabolism.Failure.invalidInput }
                let seeds = stage == 1 ? [9011] : [9021, 9022, 9023]
                let scenarios = stage == 1 ? short : ForecastTraining.scenarios
                let policies: [ReviewPolicy] = stage == 1 ? [.fixed] : [.fixed, .standard]
                var trials: [ForecastTraining] = []
                for number in ForecastTraining.subjects {
                    for seed in seeds {
                        for scenario in scenarios {
                            for policy in policies {
                                trials.append(try ForecastTraining(
                                    number: number, seed: UInt64(seed), scenario: scenario, policy: policy
                                ))
                            }
                        }
                    }
                }
                return trials
            }

            /// Integer timing is measured through the END of the first qualifying 6-hour interval.
            static func first(_ ratios: ArraySlice<Double>, matching qualifies: (Double) -> Bool) -> Int? {
                let window = 6 * hour
                var count = 0
                for i in ratios.indices {
                    if qualifies(ratios[i]) { count += 1 }
                    let n = i - ratios.startIndex + 1
                    if n > window, qualifies(ratios[i - window]) { count -= 1 }
                    if n >= window, count * 5 >= window * 4 { return n }
                }
                return nil
            }

            static func timing(_ row: inout Row, ratios: [Double], scenario: Scenario) throws {
                let pulse = scenario == .pulseUp || scenario == .pulseDown
                let brief = scenario == .briefUp || scenario == .briefDown
                let end = pulse ? day : brief ? 6 * hour : scenario == .reverse ? 3 * day : ratios.count
                guard ratios.count == 6 * day else { throw Metabolism.Failure.invalidInput }
                let up = first(ratios[..<end]) { $0 >= 1.125 }
                let down = first(ratios[..<end]) { $0 <= 0.875 }
                switch scenario {
                case .up, .pulseUp, .rampUp, .reverse: row.reactionSteps = up ?? end
                case .down, .pulseDown, .rampDown: row.reactionSteps = down ?? end
                case .briefUp, .briefDown: break
                case .stable, .unannounced, .compression, .gap, .bias:
                    row.falseShift = up != nil || down != nil ? 1 : 0
                default: throw Metabolism.Failure.invalidInput
                }
                if pulse || brief {
                    let recovery = ratios[end...]
                    row.returnSteps = first(recovery) { abs($0 - 1) <= 0.10 + 1E-12 } ?? recovery.count
                }
            }

            static func score(_ samples: [Trial.Sample], trial: ForecastTraining) throws -> Row {
                guard samples.count == length else { throw Metabolism.Failure.invalidInput }
                var row = Row(
                    subject: trial.number, seed: Int(trial.seed),
                    scenario: trial.scenario.rawValue, policy: trial.policy.rawValue
                )
                // Rolling checksum over the paired external inputs, including the two run-in days.
                // This is an equality check. The complete held-out series uses SHA-256 on full CSV traces.
                var checksum = UInt64(0xCBF2_9CE4_8422_2325)
                func mix(_ value: UInt64) { checksum = (checksum ^ value) &* 0x0100_0000_01B3 }
                for (i, sample) in samples.enumerated() {
                    guard sample.step == i, sample.plasma.isFinite, sample.plasma > 0,
                          sample.decision.factor.isFinite, sample.decision.factor > 0,
                          (sample.sensor == nil) == sample.stimulus.missing
                    else { throw Metabolism.Failure.invalidState }
                    mix(sample.truth.peripheral.bitPattern)
                    mix(sample.truth.hepatic.bitPattern)
                    mix(sample.truth.absorption.bitPattern)
                    mix(sample.stimulus.meal.bitPattern)
                    mix(sample.stimulus.reported.bitPattern)
                    mix(sample.stimulus.noise.bitPattern)
                    mix(sample.stimulus.missing ? 1 : 0)
                    guard i >= warmup else { continue }
                    if let sensor = sample.sensor {
                        let outside = (70 ... 180).contains(sensor) ? 0 : 1
                        row.observed += 1
                        row.outside += outside
                        if sensor < 70 { row.low += 1 }
                        if sensor < 54 { row.veryLow += 1 }
                        if i >= warmup + day, i < warmup + 2 * day {
                            row.dayTwo += 1
                            row.dayTwoOutside += outside
                        }
                    }
                    if sample.plasma < 70 { row.modelLow += 1 }
                    if sample.plasma < 54 { row.modelVeryLow += 1 }
                    if sample.rescue > 0 { row.rescues += 1 }
                    switch sample.review {
                    case .up, .down: row.edits += 1
                    case .blocked, .limit: row.prevented += 1
                    case .stable, .none, .inadequate: break
                    }
                }
                guard row.dayTwo > 0 else { throw Metabolism.Failure.invalidState }
                row.tape = String(checksum, radix: 16)
                if trial.policy == .fixed {
                    let prior = samples[(warmup - day) ..< warmup].map(\.decision.factor).sorted()
                    let anchor = (prior[day / 2 - 1] + prior[day / 2]) * 0.5
                    let ratios = samples[warmup...].map { $0.decision.factor / anchor }
                    try timing(&row, ratios: ratios, scenario: trial.scenario)
                }
                return row
            }

            static func run(index: Int, stage: Int) throws {
                let options = index == -1 ? nil : try candidate(index)
                let controller = options.map { PredictiveController(experiment: .combined, options: $0) }
                    ?? PredictiveController(learning: true)
                let rows = try matrix(stage: stage).map { trial in
                    try score(trial.run(controller), trial: trial)
                }
                let output = Result(index: index, stage: stage, parameters: options, rows: rows)
                let encoder = JSONEncoder()
                encoder.outputFormatting = .sortedKeys
                try FileHandle.standardOutput.write(contentsOf: encoder.encode(output))
            }
        }
    }
#endif
