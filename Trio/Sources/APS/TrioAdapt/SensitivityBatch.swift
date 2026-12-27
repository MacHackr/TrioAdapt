#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    extension TrioAdapt {
        /// Two TA-01 sensitivity series with exact sharing of common reference histories.
        /// One profile, start time, rescue rule, and upstream configuration per invocation.
        struct SensitivityBatch {
            enum Series: String {
                case stress
                case settings

                var cells: [(Scenario, ReviewPolicy)] {
                    switch self {
                    case .stress: return MealEvaluation.stress.map { ($0, .fixed) }
                    case .settings: return [(.up, .strict), (.up, .lenient), (.down, .strict), (.down, .lenient)]
                    }
                }

                var seeds: ClosedRange<UInt64> {
                    switch self {
                    case .stress: return 5101 ... 5102
                    case .settings: return 6101 ... 6102
                    }
                }
            }

            let series: Series
            let subject: Int
            let seed: UInt64

            init(series: Series, subject: Int, seed: UInt64) throws {
                guard (3 ... 10).contains(subject), series.seeds.contains(seed) else {
                    throw Metabolism.Failure.invalidInput
                }
                self.series = series
                self.subject = subject
                self.seed = seed
            }

            func worlds() -> [VirtualWorld<Metabolism>] {
                series.cells.map { scenario, policy in
                    Trial(subject: VirtualAdult.all[subject - 1], seed: seed, scenario: scenario, policy: policy).world
                }
            }

            func run() throws -> ReferenceBatch.Result {
                try evaluate(Reference(), name: "trio")
            }

            /// Internal generic entry for direct equivalence tests. No batch state outlives this call.
            func evaluate<C: VirtualController>(_ initial: C, name: String) throws -> ReferenceBatch.Result {
                let cells = series.cells
                let pool = try PrefixPool(initial, width: cells.count)
                var states = try worlds().map { try VirtualWorld<Metabolism>.Evolution($0, initial: pool.cursor()) }
                var meals = Array(repeating: ProfileMeals(), count: states.count)
                var traces = Array(repeating: [Trial.Sample](), count: states.count)
                var histories = [[Int]]()
                var calls = 0
                for _ in 0 ..< length {
                    for i in states.indices {
                        traces[i].append(try states[i].next(meals: &meals[i]))
                    }
                    let groups = try pool.finish()
                    histories.append(groups)
                    calls += Set(groups).count
                }
                let evidence = ReferenceBatch.Evidence(
                    subject: subject, seed: seed, arm: name,
                    scenarios: cells.map(\.0.rawValue), policies: cells.map(\.1.rawValue),
                    classes: histories, calls: calls
                )
                return ReferenceBatch.Result(evidence: evidence, traces: traces)
            }
        }
    }

    /// The public command fixes the original controller and always exports complete eight-day traces.
    public enum TrioAdaptSensitivityStudy {
        public static func writeRun(arguments: [String]) throws {
            guard arguments.count == 3, let series = TrioAdapt.SensitivityBatch.Series(rawValue: arguments[0]),
                  let subject = Int(arguments[1]), let seed = UInt64(arguments[2])
            else {
                throw TrioAdapt.Metabolism.Failure.invalidInput
            }
            let batch = try TrioAdapt.SensitivityBatch(series: series, subject: subject, seed: seed)
            let result = try batch.run()
            let encoder = JSONEncoder()
            encoder.outputFormatting = .sortedKeys
            try FileHandle.standardError.write(contentsOf: encoder.encode(result.evidence))
            for trace in result.traces { try export(trace) }
        }

        // Intentionally identical to the frozen StudyExport.swift. Checked by the history verifier.
        private static func export(_ samples: [TrioAdapt.Trial.Sample]) throws {
            var output = "step,cgm,plasma,nadir,peripheral,hepatic,absorption,grams,reported,noise,review,scale,rescue,"
            output += "factor,uncertainty,state,temp,minutes,rate,micro,meal,total\n"
            for s in samples {
                let physiology = [s.plasma, s.nadir, s.truth.peripheral, s.truth.hepatic, s.truth.absorption]
                let stimulus = [s.stimulus.meal, s.stimulus.reported, s.stimulus.noise]
                let values = [s.scale, s.rescue, s.decision.factor, s.decision.uncertainty]
                let receipt = [s.receipt.hourly, s.receipt.micro, s.receipt.meal, s.receipt.total]
                var fields = [String(s.step), s.sensor.map { String($0) } ?? ""]
                fields += (physiology + stimulus).map { String($0) }
                fields.append(s.review.rawValue)
                fields += values.map { String($0) }
                fields.append(s.decision.state.rawValue)
                fields.append(s.decision.temporary.map { String($0.hourly) } ?? "")
                fields.append(s.decision.temporary.map { String($0.minutes) } ?? "")
                fields += receipt.map { String($0) }
                output += fields.joined(separator: ",") + "\n"
            }
            try FileHandle.standardOutput.write(contentsOf: Data(output.utf8))
        }
    }
#endif
