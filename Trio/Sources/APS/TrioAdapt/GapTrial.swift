#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    extension TrioAdapt {
        enum GapTrial {
            enum Failure: Error {
                case design
                case beforeFirstLoss
                case longGap
                case interrupted
            }

            struct Trace: Encodable {
                let pattern: String
                let mode: String
                let events: [UInt8]
            }

            struct Evidence: Encodable {
                let subject, clock: Int
                let seed: UInt64
                let scenario: String
                let policy: String
                let traces: [Trace]
            }

            struct Result {
                let evidence: Evidence
                let samples: [[Trial.Sample]]
            }

            private final class Log {
                var events: [UInt8] = []
            }

            private struct Measured: VirtualController {
                var model: PredictiveController
                let sink: Log

                mutating func decide(_ input: Observation) throws -> BenchDecision {
                    let result = try model.decide(input)
                    sink.events.append(model.evidenceEvent.rawValue)
                    return result
                }
            }

            static func run(subject: Int, seed: UInt64, scenario: Scenario, policy: ReviewPolicy) throws -> Result {
                guard TransferTrial.scenarios.contains(scenario) else { throw Failure.design }
                if (3 ... 10).contains(subject), (4101 ... 4104).contains(seed), policy == .fixed {
                    let trial = Trial(subject: VirtualAdult.all[subject - 1], seed: seed, scenario: scenario, policy: policy)
                    return try measure(trial.world, subject: subject, seed: seed, scenario: scenario, clock: 0)
                }
                if let profile = Hovorka.Parameters.all.first(where: { $0.number == subject }), policy == .fixed {
                    let trial = TransferTrial(subject: profile, seed: seed, scenario: scenario, policy: policy)
                    return try measure(
                        trial.world(), subject: subject, seed: seed, scenario: scenario, clock: trial.offsetHours * hour
                    )
                }
                let trial = try ForecastTrial(number: subject, seed: seed, scenario: scenario, policy: policy)
                return try measure(trial.world(), subject: subject, seed: seed, scenario: scenario, clock: trial.startMinute / 5)
            }

            static func measure<P>(
                _ base: VirtualWorld<P>, subject: Int, seed: UInt64, scenario: Scenario,
                clock: Int, schedules: [GapSchedule] = GapSchedule.allCases
            ) throws -> Result {
                guard schedules.first == .clean, Set(schedules).count == schedules.count else { throw Failure.design }
                var samples: [[Trial.Sample]] = []
                var traces: [Trace] = []
                for schedule in schedules {
                    let world = try schedule.applying(to: base, subject: subject, seed: seed, clock: clock)
                    let onset = world.tape.firstIndex(where: \.missing) ?? length
                    let start = samples.count
                    for mode in ObservationContinuity.allCases {
                        let model = PredictiveController(experiment: .combined, options: .selected, continuity: mode)
                        let log = Log()
                        let rows = try world.run(Measured(model: model, sink: log))
                        guard rows.count == length, log.events.count == length else { throw Failure.interrupted }
                        if let ordinary = samples.first {
                            guard rows[..<onset] == ordinary[..<onset],
                                  onset == length || (
                                      rows[onset].plasma == ordinary[onset].plasma &&
                                          rows[onset].tissue == ordinary[onset].tissue
                                  )
                            else { throw Failure.beforeFirstLoss }
                        }
                        if mode != .restart, schedule == .once120 || schedule == .once240 {
                            guard rows == samples[start] else { throw Failure.longGap }
                        }
                        samples.append(rows)
                        traces.append(Trace(pattern: schedule.rawValue, mode: mode.rawValue, events: log.events))
                    }
                }
                let data = Evidence(
                    subject: subject, clock: clock, seed: seed, scenario: scenario.rawValue,
                    policy: base.policy.rawValue, traces: traces
                )
                return Result(evidence: data, samples: samples)
            }
        }
    }
#endif
