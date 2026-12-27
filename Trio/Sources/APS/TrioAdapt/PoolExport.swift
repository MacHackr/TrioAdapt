#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    /// No arbitrary measurements, dates, model settings or live devices. The pool and
    /// control each simulate a complete virtual world. Original exports remain unmodified.
    public enum TrioAdaptPooling {
        private typealias Study = TrioAdapt.PoolStudy
        private enum Failure: Error { case arguments, unavailable }

        private struct Evidence: Encodable {
            let step, segment, block: Int
            let inputs, weights: [Double]
            let forecast, unweighted, value, weight, bound: Double
            let basal, meal, activity, change, sensitivity: Double
            let next: [Double]
            let raw, factor, uncertainty: Double

            init(_ item: Study.Entry) {
                let x = item.update
                let t = x.score.ticket
                step = item.step
                segment = x.segment
                block = t.hour
                inputs = t.inputs
                weights = t.weights
                forecast = t.forecast
                unweighted = t.unweighted
                value = x.score.label.value
                weight = x.score.label.weight
                bound = x.score.bound
                basal = x.basal
                meal = x.meal
                activity = x.activity
                change = x.change
                sensitivity = x.sensitivity
                next = x.next.inputs
                raw = x.next.factor
                factor = x.signal.factor
                uncertainty = x.signal.uncertainty
            }
        }

        public static func writeRun(arguments: [String]) throws {
            guard arguments.count == 5,
                  let subject = Int(arguments[1]), let seed = UInt64(arguments[2]),
                  let scenario = TrioAdapt.Scenario(rawValue: arguments[3]), TrioAdapt.TransferTrial.scenarios.contains(scenario),
                  let policy = TrioAdapt.ReviewPolicy(rawValue: arguments[4]), policy == .fixed || policy == .standard
            else { throw Failure.arguments }
            let plan = arguments[0]

            func execute<P: TrioAdapt.VirtualPlant>(_ world: TrioAdapt.VirtualWorld<P>) throws {
                let historical = try world.run(TrioAdapt.PredictiveController(learning: true))
                let pool = try Study.run(world, method: .pool)
                let equal = try Study.run(world, method: .equal)
                let encoder = JSONEncoder()
                encoder.outputFormatting = .sortedKeys
                let record = ["pool": pool.entries.map(Evidence.init), "equal": equal.entries.map(Evidence.init)]
                try FileHandle.standardError.write(contentsOf: encoder.encode(record))
                try export(historical)
                try export(pool.samples)
                try export(equal.samples)
            }

            func primary() throws -> TrioAdapt.Trial {
                guard let adult = TrioAdapt.VirtualAdult.all.first(where: { $0.number == subject })
                else { throw Failure.unavailable }
                return TrioAdapt.Trial(subject: adult, seed: seed, scenario: scenario, policy: policy)
            }

            switch plan {
            case "pilot" where (1 ... 2).contains(subject) && seed == 101:
                return try execute(primary().world)
            case "primary" where (3 ... 10).contains(subject) && (4101 ... 4104).contains(seed):
                return try execute(primary().world)
            case "transfer" where (101 ... 108).contains(subject):
                guard let model = TrioAdapt.Hovorka.Parameters.all.first(where: { $0.number == subject })
                else { throw Failure.unavailable }
                let task = TrioAdapt.TransferTrial(subject: model, seed: seed, scenario: scenario, policy: policy)
                return try execute(task.world())
            default: break
            }

            guard (13101 ... 13108).contains(seed) else { throw Failure.arguments }
            let hours = 3 * Int(seed - 13101)
            let inputs = TrioAdapt.stimuli(subject: subject, seed: seed, scenario: scenario)
            let tape = TrioAdapt.TransferTrial.rotateMeals(inputs, by: hours * TrioAdapt.hour)
            if plan == "freshS", (1 ... 2).contains(subject) {
                let base = try primary().world
                let shifted = TrioAdapt.VirtualWorld(
                    initialPlant: base.initialPlant, tape: tape,
                    startTime: base.startTime.addingTimeInterval(Double(hours) * 3600),
                    policy: policy, allowRescue: base.allowRescue, profileAt: base.profileAt,
                    perturbationAt: base.perturbationAt
                )
                return try execute(shifted)
            }
            guard plan == "freshH",
                  let model = TrioAdapt.ForecastTraining.additional.first(where: { $0.number == subject })
            else { throw Failure.arguments }
            return try execute(TrioAdapt.TransferTrial.makeWorld(
                subject: model, tape: tape, minutes: hours * 60, policy: policy, scenario: scenario
            ))
        }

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
