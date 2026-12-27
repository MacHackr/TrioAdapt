#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    extension TrioAdapt {
        /// Only development IDs can be constructed here. The reserved profiles have no path into selection.
        struct ForecastTraining: Sendable {
            static let additional: [Hovorka.Parameters] = [
                .init(901, 73, 0.95, 1.15, 0.72, 68, 33, 8, 1.03),
                .init(902, 89, 0.72, 0.62, 0.94, 49, 51, 14, 0.95),
                .init(903, 67, 1.08, 0.98, 1.11, 57, 44, 12, 1),
                .init(904, 81, 0.69, 0.83, 0.78, 77, 28, 11, 1.06)
            ]
            static let subjects = [1, 2] + additional.map(\.number)
            static let scenarios: [Scenario] = [
                .up, .down, .stable, .pulseUp, .pulseDown, .briefUp, .briefDown, .reverse,
                .rampUp, .rampDown, .bias, .compression, .gap, .unannounced
            ]
            let number: Int
            let seed: UInt64
            let scenario: Scenario
            let policy: ReviewPolicy

            init(number: Int, seed: UInt64, scenario: Scenario, policy: ReviewPolicy) throws {
                guard Self.subjects.contains(number), (9001 ... 9099).contains(seed),
                      Self.scenarios.contains(scenario), policy == .fixed || policy == .standard
                else { throw Metabolism.Failure.invalidInput }
                self.number = number
                self.seed = seed
                self.scenario = scenario
                self.policy = policy
            }

            var startMinute: Int {
                let phases = [0, 130, 350, 515, 660, 875, 1030, 1260]
                return phases[(number + Int(seed) * 3) % phases.count]
            }

            func run<C: VirtualController>(_ controller: C, steps: Int = length) throws -> [Trial.Sample] {
                switch world() {
                case let .original(model): return try model.run(controller, steps: steps)
                case let .additional(model): return try model.run(controller, steps: steps)
                }
            }

            enum World {
                case original(VirtualWorld<Metabolism>)
                case additional(VirtualWorld<Hovorka>)
            }

            /// Dither only the two original development profiles. The four additional models
            /// already carry distinct profile errors and absorption delays.
            func world() -> World {
                let raw = stimuli(subject: number, seed: seed, scenario: scenario)
                let tape = TransferTrial.rotateMeals(raw, by: startMinute / 5)
                if let profile = Self.additional.first(where: { $0.number == number }) {
                    let world = TransferTrial.makeWorld(
                        subject: profile, tape: tape, minutes: startMinute, policy: policy, scenario: scenario
                    )
                    return .additional(world)
                }
                let index = (number + Int(seed)) % 6
                let subject = VirtualAdult.all[number - 1]
                let scale = [1, 0.9, 1.12, 1, 1.05, 0.93][index]
                let absorption = [1, 0.85, 1.16, 0.93, 1.05, 1.2][index]
                let world = VirtualWorld(
                    initialPlant: Metabolism(subject), tape: tape,
                    startTime: VirtualClock.baseline.addingTimeInterval(Double(startMinute) * 60),
                    policy: policy, allowRescue: true, profileAt: { BenchProfile(subject, scale: scale * $0) },
                    perturbationAt: { elapsed in
                        let d = scenario.change(at: elapsed)
                        return Perturbation(d.peripheral, hepatic: d.hepatic, absorption: absorption)
                    }
                )
                return .original(world)
            }
        }
    }
#endif
