#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    extension TrioAdapt {
        /// TA-06b separates the two uses of a synthetic sensor observation.
        /// Real CGM and pump objects are not inputs to this experiment.
        enum SensorTrial {
            enum Failure: Error { case input, unequalWorlds, prematureChange }

            enum Fault: String, CaseIterable {
                case pressure10
                case pressure24
                case pressure48
                case repeated55
                case driftHigh
                case driftLow
                case gap15

                private func pressure(elapsed: Int, clock: Int, height: Double, ticks: Int) -> Double {
                    let first = (26 - clock + day) % day
                    let k = elapsed - first - (elapsed >= first + 3 * day ? 3 * day : 0) + 1
                    guard (1 ... ticks).contains(k) else { return 0 }
                    let h = ticks / 2
                    let y = k <= h
                        ? (1 - exp(-Double(k) / 2)) / (1 - exp(-Double(h) / 2))
                        : exp(-Double(k - h) / 2)
                    return -height * y
                }

                /// nil denotes a missing measurement, never zero glucose.
                func distortion(_ elapsed: Int, clock: Int) -> Double? {
                    guard elapsed >= 0 else { return 0 }
                    let local = (elapsed + clock) % day
                    switch self {
                    case .pressure10: return pressure(elapsed: elapsed, clock: clock, height: 10, ticks: 6)
                    case .pressure24: return pressure(elapsed: elapsed, clock: clock, height: 24, ticks: 9)
                    case .pressure48: return pressure(elapsed: elapsed, clock: clock, height: 48, ticks: 14)
                    case .repeated55:
                        guard (30 ..< 39).contains(local) else { return 0 }
                        return -55 * sin(Double(local - 29) * .pi / 10)
                    case .driftHigh,
                         .driftLow:
                        let level = max(0, min(1, Double(elapsed + 1) / 6, Double(2 * day - elapsed) / 6))
                        return (self == .driftHigh ? 25 : -25) * level
                    case .gap15:
                        return (25 ..< 28).contains(local) || (169 ..< 172).contains(local) ? nil : 0
                    }
                }

                func apply(_ original: [Stimulus], clock: Int) -> [Stimulus] {
                    var copy = original
                    for i in warmup ..< original.count {
                        if let bias = distortion(i - warmup, clock: clock) {
                            copy[i].noise += bias
                        } else {
                            copy[i].missing = true
                        }
                    }
                    return copy
                }
            }

            struct Trace: Encodable {
                let fault, route: String
                let sensor, rescueSensor: [Int?]
                let tissue, plasma, factor, rescue: [Double]

                init(_ samples: [Trial.Sample], fault: String, route: String) {
                    self.fault = fault
                    self.route = route
                    sensor = samples.map(\.sensor)
                    rescueSensor = samples.map(\.rescueSensor)
                    tissue = samples.map(\.tissue)
                    plasma = samples.map(\.plasma)
                    factor = samples.map(\.decision.factor)
                    rescue = samples.map(\.rescue)
                }
            }

            struct Diagnostics: Encodable {
                let clock: Int
                let traces: [Trace]
            }

            struct Result {
                let samples: [Trial.Sample]
                let diagnostics: Diagnostics
            }

            static func run(arm: String, subject: Int, seed: UInt64, scenario: Scenario) throws -> Result {
                guard TransferTrial.scenarios.contains(scenario) else { throw Failure.input }
                let controller: PredictiveController
                switch arm {
                case "adapt": controller = PredictiveController(learning: true)
                case "combined": controller = PredictiveController(experiment: .combined, options: .selected)
                default: throw Failure.input
                }
                if (3 ... 10).contains(subject), (4101 ... 4104).contains(seed),
                   let adult = VirtualAdult.all.first(where: { $0.number == subject })
                {
                    let trial = Trial(subject: adult, seed: seed, scenario: scenario, policy: .fixed)
                    return try measure(trial.world, clock: 0, controller: controller)
                }
                if let profile = Hovorka.Parameters.all.first(where: { $0.number == subject }) {
                    let trial = TransferTrial(subject: profile, seed: seed, scenario: scenario, policy: .fixed)
                    return try measure(trial.world(), clock: trial.offsetHours * hour, controller: controller)
                }
                let trial = try ForecastTrial(number: subject, seed: seed, scenario: scenario, policy: .fixed)
                return try measure(trial.world(), clock: trial.startMinute / 5, controller: controller)
            }

            private static func check(_ x: [Trial.Sample], _ y: [Trial.Sample], until step: Int) throws {
                guard x.count == length, y.count == length, (warmup ... length).contains(step) else { throw Failure.input }
                for i in 0 ..< step {
                    let a = x[i], b = y[i]
                    guard a.sensor == b.sensor, a.rescueSensor == b.rescueSensor,
                          a.plasma == b.plasma, a.tissue == b.tissue, a.nadir == b.nadir,
                          a.receipt == b.receipt, a.decision == b.decision, a.review == b.review, a.rescue == b.rescue
                    else { throw step == length ? Failure.unequalWorlds : Failure.prematureChange }
                }
                if step != length {
                    guard x[step].plasma == y[step].plasma, x[step].tissue == y[step].tissue else {
                        throw Failure.prematureChange
                    }
                }
            }

            /// Every route is an independent closed world, starting from a fresh value copy of the controller.
            static func measure<P: VirtualPlant>(
                _ base: VirtualWorld<P>, clock: Int, controller: PredictiveController, faults: [Fault] = Fault.allCases
            ) throws -> Result {
                guard base.policy == .fixed, base.allowRescue, base.alternateRescueTape == nil,
                      base.tape.count == length, !base.tape.contains(where: \.missing), (0 ..< day).contains(clock),
                      !faults.isEmpty, Set(faults).count == faults.count
                else { throw Failure.input }
                let normal = try base.run(controller)
                var duplicate = base
                duplicate.alternateRescueTape = base.tape
                try check(normal, duplicate.run(controller), until: length)
                var traces = [Trace(normal, fault: "ordinary", route: "00")]
                for fault in faults {
                    let changed = fault.apply(base.tape, clock: clock)
                    guard let first = base.tape.indices.first(where: { base.tape[$0] != changed[$0] })
                    else { throw Failure.input }
                    let both = VirtualWorld(
                        initialPlant: base.initialPlant, tape: changed, startTime: base.startTime,
                        policy: base.policy, allowRescue: base.allowRescue, profileAt: base.profileAt,
                        perturbationAt: base.perturbationAt
                    )
                    for route in ["10", "01", "11"] {
                        var world = route == "01" ? base : both
                        world.alternateRescueTape = route == "10" ? base.tape : changed
                        let samples = try world.run(controller)
                        try check(normal, samples, until: first)
                        if route == "11" { try check(samples, both.run(controller), until: length) }
                        traces.append(Trace(samples, fault: fault.rawValue, route: route))
                    }
                }
                return Result(samples: normal, diagnostics: Diagnostics(clock: clock, traces: traces))
            }
        }
    }
#endif
