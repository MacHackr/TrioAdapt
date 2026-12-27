#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    /// No arbitrary measurements, dates, model settings or live devices. The two searches and
    /// control each simulate a complete virtual world. Original exports remain unmodified.
    public enum TrioAdaptBands {
        private typealias Study = TrioAdapt.BandStudy
        private enum Failure: Error { case arguments, unavailable }

        private struct Profile: Encodable {
            let start: Int
            let scale, hourly, sensitivity: Double
        }

        private struct Evidence: Encodable {
            let report: Study.Report
            let proposals: [Int]
            let profiles: [Profile]

            init<P: TrioAdapt.VirtualPlant>(_ study: Study.Result, _ world: TrioAdapt.VirtualWorld<P>) {
                report = study.report
                proposals = study.proposals
                var rows: [Profile] = []
                for item in study.samples where item.scale != rows.last?.scale {
                    let p = world.profileAt(item.scale)
                    rows.append(Profile(start: item.step, scale: item.scale, hourly: p.hourly, sensitivity: p.sensitivity))
                }
                profiles = rows
            }
        }

        public static func writeRun(arguments: [String]) throws {
            guard arguments.count == 5,
                  let subject = Int(arguments[1]), let seed = UInt64(arguments[2]),
                  let scenario = TrioAdapt.Scenario(rawValue: arguments[3]),
                  let policy = TrioAdapt.ReviewPolicy(rawValue: arguments[4]), policy == .fixed || policy == .standard
            else { throw Failure.arguments }
            let plan = arguments[0]
            if plan == "stress" {
                guard TrioAdapt.MealEvaluation.stress.contains(scenario), policy == .fixed else { throw Failure.arguments }
            } else {
                guard TrioAdapt.TransferTrial.scenarios.contains(scenario) else { throw Failure.arguments }
            }

            func execute<P: TrioAdapt.VirtualPlant>(_ world: TrioAdapt.VirtualWorld<P>) throws {
                let historical = try world.run(TrioAdapt.PredictiveController(learning: true))
                let learned = try Study.run(world, method: .onlineBand)
                let fixed = try Study.run(world, method: .staticBand)
                let encoder = JSONEncoder()
                encoder.outputFormatting = .sortedKeys
                let record = ["onlineBand": Evidence(learned, world), "staticBand": Evidence(fixed, world)]
                try FileHandle.standardError.write(contentsOf: encoder.encode(record))
                try export(historical)
                try export(learned.samples)
                try export(fixed.samples)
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
            case "stress" where (3 ... 10).contains(subject) && (5101 ... 5102).contains(seed):
                return try execute(primary().world)
            case "transfer" where (101 ... 108).contains(subject) && TrioAdapt.TransferTrial.seeds.contains(seed):
                guard let model = TrioAdapt.Hovorka.Parameters.all.first(where: { $0.number == subject })
                else { throw Failure.unavailable }
                let task = TrioAdapt.TransferTrial(subject: model, seed: seed, scenario: scenario, policy: policy)
                return try execute(task.world())
            default: break
            }

            guard (14101 ... 14108).contains(seed) else { throw Failure.arguments }
            let hours = 3 * Int(seed - 14101)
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
