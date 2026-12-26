#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    /// A narrow, synthetic-only entry point. The CLI has no input format for real traces or settings.
    public enum TrioAdaptStudy {
        private enum Usage: Error, CustomStringConvertible {
            case parameters

            var description: String {
                "Expected arm subject(1-10, 101-108, development 901-904) seed scenario review [steps] [nominal|quest|noRescue|development]"
            }
        }

        public static func writeRun(arguments: [String]) throws {
            if arguments.first == "forecast-search" {
                guard arguments.count == 3, let candidate = Int(arguments[1]), (-1 ... 512).contains(candidate),
                      let stage = Int(arguments[2]), (1 ... 2).contains(stage)
                else { throw Usage.parameters }
                return try TrioAdapt.ForecastSearch.run(index: candidate, stage: stage)
            }
            if arguments.first == "screen" {
                guard arguments.count == 3, let candidate = Int(arguments[1]), (0 ... 512).contains(candidate),
                      let stage = Int(arguments[2]), (1 ... 2).contains(stage)
                else { throw Usage.parameters }
                return try TrioAdapt.StudyScreen.run(index: candidate, stage: stage)
            }
            guard (5 ... 7).contains(arguments.count),
                  let subject = Int(arguments[1]),
                  let seed = UInt64(arguments[2]),
                  let scenario = TrioAdapt.Scenario(rawValue: arguments[3]),
                  let policy = TrioAdapt.ReviewPolicy(rawValue: arguments[4]),
                  let steps = arguments.count > 5 ? Int(arguments[5]) : TrioAdapt.length,
                  (1 ... TrioAdapt.length).contains(steps)
            else { throw Usage.parameters }
            let option = arguments.count > 6 ? arguments[6] : "nominal"
            guard policy != .spaced else { throw Usage.parameters }
            guard ["nominal", "quest", "noRescue", "development"].contains(option) else { throw Usage.parameters }
            func simulate<C: TrioAdapt.VirtualController>(_ controller: C) throws -> [TrioAdapt.Trial.Sample] {
                if option == "development" {
                    let training = try TrioAdapt.ForecastTraining(
                        number: subject, seed: seed, scenario: scenario, policy: policy
                    )
                    return try training.run(controller, steps: steps)
                }
                if let profile = TrioAdapt.Hovorka.Parameters.all.first(where: { $0.number == subject }) {
                    guard option == "nominal", ["trio", "adapt", "ablation"].contains(arguments[0])
                    else { throw Usage.parameters }
                    let transfer = TrioAdapt.TransferTrial(subject: profile, seed: seed, scenario: scenario, policy: policy)
                    return try transfer.world().run(controller, steps: steps)
                }
                guard (1 ... 10).contains(subject) else { throw Usage.parameters }
                let trial = TrioAdapt.Trial(
                    subject: TrioAdapt.VirtualAdult.all[subject - 1], seed: seed, scenario: scenario, policy: policy,
                    useQuestCF: option == "quest", allowRescue: option != "noRescue"
                )
                return try trial.run(controller, steps: steps)
            }
            let samples: [TrioAdapt.Trial.Sample]
            switch arguments[0] {
            case "trio": samples = try simulate(TrioAdapt.Reference())
            case "logarithmic",
                 "sigmoid":
                samples = try simulate(TrioAdapt.DynamicReference(sigmoid: arguments[0] == "sigmoid"))
            case "ablation",
                 "adapt":
                let learning = arguments[0] == "adapt"
                samples = try simulate(TrioAdapt.PredictiveController(learning: learning))
            case "calibrated",
                 "combined",
                 "reversible":
                guard option == "development", let mode = TrioAdapt.ForecastMode(rawValue: arguments[0]) else {
                    throw Usage.parameters
                }
                samples = try simulate(TrioAdapt.PredictiveController(experiment: mode, options: .init()))
            case "balance",
                 "bayes",
                 "daily",
                 "frozen",
                 "matched":
                guard let method = TrioAdapt.NeedEstimator.Method(rawValue: arguments[0]) else { throw Usage.parameters }
                samples = try simulate(TrioAdapt.PredictiveController(method))
            default: throw Usage.parameters
            }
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
