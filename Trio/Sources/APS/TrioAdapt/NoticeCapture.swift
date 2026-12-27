#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    extension TrioAdapt {
        /// TA-09. Export only the information needed to reconstruct five synthetic review opportunities.
        enum NoticeCapture {
            struct Record: Encodable {
                let readings: [Int?]
                let event: String
                let locked: Bool
                let features: [Int]
                let insufficient: Bool
            }

            struct Pair: Encodable {
                let subject: Int
                let seed: UInt64
                let scenario: String
                let combined: [Record]
                let memory: [Record]
            }

            static func capture(_ samples: [Trial.Sample]) throws -> [Record] {
                guard samples.count == length else { throw Metabolism.Failure.invalidInput }
                var evaluator = Reviewer()
                var locked = false
                var records: [Record] = []
                for number in 1 ... 5 {
                    let stop = warmup + number * day
                    let readings = samples[(stop - day) ..< stop].map(\.sensor)
                    let input = try NoticeInput(Array(readings.prefix(NoticeInput.size)), locked: locked)
                    let event = evaluator.review(.standard, at: stop, readings: readings.compactMap { $0 })
                    guard event != .none, event == samples[stop].review else {
                        throw Metabolism.Failure.invalidInput
                    }
                    records.append(Record(
                        readings: readings, event: event.rawValue, locked: locked,
                        features: input.features, insufficient: input.insufficient
                    ))
                    locked = event == .up || event == .down
                }
                return records
            }

            static func run(subject: Int, seed: UInt64, scenario: Scenario) throws -> Pair {
                guard (9067 ... 9099).contains(seed) else { throw Metabolism.Failure.invalidInput }
                let trial = try ForecastTraining(number: subject, seed: seed, scenario: scenario, policy: .standard)
                func execute<P: VirtualPlant>(_ world: VirtualWorld<P>) throws -> Pair {
                    let combined = try Coordination.combined.simulate(world)
                    let memory = try Coordination.memory.simulate(world)
                    guard combined.count == memory.count,
                          zip(combined, memory).allSatisfy({
                              $0.step == $1.step && $0.stimulus == $1.stimulus && $0.truth == $1.truth
                          })
                    else { throw Metabolism.Failure.invalidInput }
                    return try Pair(
                        subject: subject, seed: seed, scenario: scenario.rawValue,
                        combined: capture(combined), memory: capture(memory)
                    )
                }
                switch trial.world() {
                case let .original(world): return try execute(world)
                case let .additional(world): return try execute(world)
                }
            }
        }
    }
#endif
