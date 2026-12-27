#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    /// A narrow, synthetic-only entry point. The CLI has no input format for real traces or settings.
    public enum TrioAdaptStudy {
        private enum Usage: Error, CustomStringConvertible {
            case parameters

            var description: String {
                "Expected a registered study command or arm subject(1-10, 101-108, 201-208, 301-308, 401-404, development 901-904) seed scenario review [steps] [nominal|quest|noRescue|development]"
            }
        }

        public static func writeRun(arguments: [String]) throws {
            if let command = arguments.first,
               ["regime-reference", "offset-evaluate", "schedule-search"].contains(command)
            {
                return try writeEvaluation(command, arguments)
            }
            if arguments.first == "regime-feedback" || arguments.first == "regime-audit" {
                let audit = arguments.first == "regime-audit"
                guard arguments.count == (audit ? 5 : 3),
                      let number = Int(arguments[1]), let seed = UInt64(arguments[2]) else { throw Usage.parameters }
                let variant: TrioAdapt.RegimeFeedback.Variant?
                if audit {
                    guard let index = Int(arguments[4]) else { throw Usage.parameters }
                    variant = try TrioAdapt.RegimeFeedback.Variant(arguments[3], index)
                } else {
                    variant = nil
                }
                let result = try TrioAdapt.RegimeFeedback.run(subject: number, seed: seed, single: variant)
                let encoder = JSONEncoder()
                encoder.outputFormatting = .sortedKeys
                let channel = audit ? FileHandle.standardError : FileHandle.standardOutput
                try channel.write(contentsOf: encoder.encode(result.evidence))
                for trace in result.traces { try export(trace) }
                return
            }
            if arguments.first == "regime-training" {
                guard arguments.count == 3, let number = Int(arguments[1]), let seed = UInt64(arguments[2])
                else { throw Usage.parameters }
                let (evidence, samples) = try TrioAdapt.RegimeCapture.run(subject: number, seed: seed)
                let encoder = JSONEncoder()
                encoder.outputFormatting = .sortedKeys
                try FileHandle.standardError.write(contentsOf: encoder.encode(evidence))
                return try export(samples)
            }
            if arguments.first == "notice-training" {
                guard arguments.count == 4, let subject = Int(arguments[1]), let seed = UInt64(arguments[2]),
                      let scenario = TrioAdapt.Scenario(rawValue: arguments[3]) else { throw Usage.parameters }
                let pair = try TrioAdapt.NoticeCapture.run(subject: subject, seed: seed, scenario: scenario)
                let encoder = JSONEncoder()
                encoder.outputFormatting = .sortedKeys
                try FileHandle.standardOutput.write(contentsOf: encoder.encode(pair))
                return
            }
            if arguments.first == "timing-trial" {
                guard arguments.count == 5, let controller = TrioAdapt.Coordination(rawValue: arguments[1]),
                      let number = Int(arguments[2]), let seed = UInt64(arguments[3]),
                      let scenario = TrioAdapt.Scenario(rawValue: arguments[4]) else { throw Usage.parameters }
                let result = try TrioAdapt.TimingTrial.run(
                    controller: controller, subject: number, seed: seed, scenario: scenario
                )
                let encoder = JSONEncoder()
                encoder.outputFormatting = .sortedKeys
                try FileHandle.standardError.write(contentsOf: encoder.encode(result.evidence))
                for trace in result.samples { try export(trace) }
                return
            }
            if arguments.first == "notice-trial" {
                guard arguments.count == 5, let controller = TrioAdapt.Coordination(rawValue: arguments[1]),
                      let number = Int(arguments[2]), let seed = UInt64(arguments[3]),
                      let scenario = TrioAdapt.Scenario(rawValue: arguments[4]) else { throw Usage.parameters }
                let result = try TrioAdapt.NoticeTrial.run(
                    controller: controller, subject: number, seed: seed, scenario: scenario
                )
                let encoder = JSONEncoder()
                encoder.outputFormatting = .sortedKeys
                try FileHandle.standardError.write(contentsOf: encoder.encode(result.evidence))
                for trace in result.samples { try export(trace) }
                return
            }
            if arguments.first == "coordinated" {
                guard arguments.count == 5, let number = Int(arguments[1]), let seed = UInt64(arguments[2]),
                      let scenario = TrioAdapt.Scenario(rawValue: arguments[3]),
                      let policy = TrioAdapt.ReviewPolicy(rawValue: arguments[4]) else { throw Usage.parameters }
                let result = try TrioAdapt.MealEvaluation.run(subject: number, seed: seed, scenario: scenario, policy: policy)
                let encoder = JSONEncoder()
                encoder.outputFormatting = .sortedKeys
                try FileHandle.standardError.write(contentsOf: encoder.encode(result.evidence))
                for trace in result.samples { try export(trace) }
                return
            }
            if arguments.first == "gaps" {
                guard arguments.count == 5, let number = Int(arguments[1]), let seed = UInt64(arguments[2]),
                      let scenario = TrioAdapt.Scenario(rawValue: arguments[3]),
                      let policy = TrioAdapt.ReviewPolicy(rawValue: arguments[4]) else { throw Usage.parameters }
                let result = try TrioAdapt.GapTrial.run(subject: number, seed: seed, scenario: scenario, policy: policy)
                let encoder = JSONEncoder()
                encoder.outputFormatting = .sortedKeys
                try FileHandle.standardError.write(contentsOf: encoder.encode(result.evidence))
                for trace in result.samples { try export(trace) }
                return
            }
            if arguments.first == "meal-search" || arguments.first == "meal-audit" {
                guard arguments.count >= 3, let index = Int(arguments[2]) else { throw Usage.parameters }
                let candidate = try TrioAdapt.MealSearch.Candidate(arguments[1], index: index)
                let encoder = JSONEncoder()
                encoder.outputFormatting = .sortedKeys
                if arguments.first == "meal-search" {
                    guard arguments.count == 3 else { throw Usage.parameters }
                    let result = try TrioAdapt.MealSearch.run(candidate)
                    return try FileHandle.standardOutput.write(contentsOf: encoder.encode(result))
                }
                guard arguments.count == 7, let number = Int(arguments[3]), let seed = UInt64(arguments[4]),
                      let scenario = TrioAdapt.Scenario(rawValue: arguments[5]),
                      let policy = TrioAdapt.ReviewPolicy(rawValue: arguments[6])
                else { throw Usage.parameters }
                let trial = try TrioAdapt.ForecastTraining(number: number, seed: seed, scenario: scenario, policy: policy)
                let forest = try TrioAdapt.MealForest(TrioAdapt.MealForest.archive)
                let samples = try candidate.perform(trial, forest: forest)
                let evidence = TrioAdapt.MealSearch.evidence(samples)
                try FileHandle.standardError.write(contentsOf: encoder.encode(evidence))
                return try export(samples)
            }
            if arguments.first == "prefix" {
                guard arguments.count == 4, let subject = Int(arguments[2]), let seed = UInt64(arguments[3])
                else { throw Usage.parameters }
                let result: TrioAdapt.ReferenceBatch.Result
                if (401 ... 404).contains(subject) {
                    guard arguments[1] == "trio", (9301 ... 9302).contains(seed) else { throw Usage.parameters }
                    let worlds = try TrioAdapt.ReferenceBatch.cells.map { scenario, policy in
                        try TrioAdapt.OffsetTrial(number: subject, seed: seed, scenario: scenario, policy: policy).world()
                    }
                    result = try TrioAdapt.ReferenceBatch.simulate(
                        worlds, controller: TrioAdapt.Reference(), arm: "trio", subject: subject, seed: seed
                    )
                } else {
                    result = try TrioAdapt.ReferenceBatch.run(arm: arguments[1], subject: subject, seed: seed)
                }
                let encoder = JSONEncoder()
                encoder.outputFormatting = .sortedKeys
                try FileHandle.standardError.write(contentsOf: encoder.encode(result.evidence))
                for trace in result.traces { try export(trace) }
                return
            }
            if arguments.first == "forks" {
                guard arguments.count == 4, let subject = Int(arguments[1]), let seed = UInt64(arguments[2]),
                      let scenario = TrioAdapt.Scenario(rawValue: arguments[3]) else { throw Usage.parameters }
                let result = try TrioAdapt.MealForks.run(subject: subject, seed: seed, scenario: scenario)
                let encoder = JSONEncoder()
                encoder.outputFormatting = .sortedKeys
                try FileHandle.standardError.write(contentsOf: encoder.encode(result.evidence))
                return try export(result.samples)
            }
            if arguments.first == "sensor" {
                guard arguments.count == 5, let subject = Int(arguments[2]), let seed = UInt64(arguments[3]),
                      let scenario = TrioAdapt.Scenario(rawValue: arguments[4]) else { throw Usage.parameters }
                let result = try TrioAdapt.SensorTrial.run(arm: arguments[1], subject: subject, seed: seed, scenario: scenario)
                let encoder = JSONEncoder()
                encoder.outputFormatting = .sortedKeys
                try FileHandle.standardError.write(contentsOf: encoder.encode(result.diagnostics))
                return try export(result.samples)
            }
            if arguments.first == "ambiguity" {
                guard arguments.count == 5, let subject = Int(arguments[2]), let seed = UInt64(arguments[3]),
                      let scenario = TrioAdapt.Scenario(rawValue: arguments[4]) else { throw Usage.parameters }
                let result = try TrioAdapt.AmbiguityTrial.run(arm: arguments[1], subject: subject, seed: seed, source: scenario)
                let encoder = JSONEncoder()
                encoder.outputFormatting = .sortedKeys
                try FileHandle.standardError.write(contentsOf: encoder.encode(result.pairs))
                return try export(result.samples)
            }
            if arguments.first == "forecast-diagnostic" {
                guard arguments.count == 4, let mode = TrioAdapt.ForecastMode(rawValue: arguments[1]),
                      mode != .reversible, let number = Int(arguments[2]),
                      let scenario = TrioAdapt.Scenario(rawValue: arguments[3])
                else { throw Usage.parameters }
                let trial = try TrioAdapt.ForecastTrial(
                    number: number, seed: TrioAdapt.ForecastTrial.seed, scenario: scenario, policy: .fixed
                )
                let audit = TrioAdapt.ForecastDiagnostic()
                let monitored = TrioAdapt.ForecastDiagnostic.Monitored(
                    policy: .init(experiment: mode, options: .selected), sink: audit
                )
                let samples = try trial.world().run(monitored)
                try FileHandle.standardError.write(contentsOf: JSONEncoder().encode(audit.result()))
                return try export(samples)
            }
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
            guard ["nominal", "quest", "noRescue", "development"].contains(option) else { throw Usage.parameters }
            let current = ["trio", "adapt", "ablation", "reversible", "calibrated", "combined"]
            if policy == .spaced {
                guard option == "nominal", ["trio", "adapt", "ablation", "combined"].contains(arguments[0]),
                      TrioAdapt.TransferTrial.scenarios.contains(scenario)
                else { throw Usage.parameters }
            }
            func simulate<C: TrioAdapt.VirtualController>(_ controller: C) throws -> [TrioAdapt.Trial.Sample] {
                if (401 ... 404).contains(subject) {
                    guard option == "nominal", arguments[0] == "trio", (9301 ... 9302).contains(seed)
                    else { throw Usage.parameters }
                    return try TrioAdapt.OffsetTrial(
                        number: subject, seed: seed, scenario: scenario, policy: policy
                    ).world().run(controller, steps: steps)
                }
                if option == "development" {
                    let training = try TrioAdapt.ForecastTraining(
                        number: subject, seed: seed, scenario: scenario, policy: policy
                    )
                    return try training.run(controller, steps: steps)
                }
                if (301 ... 308).contains(subject) {
                    guard option == "nominal", ["trio", "combined"].contains(arguments[0])
                    else { throw Usage.parameters }
                    return try TrioAdapt.MealTrial(
                        number: subject, seed: seed, scenario: scenario, policy: policy
                    ).world().run(controller, steps: steps)
                }
                if (201 ... 208).contains(subject) {
                    guard option == "nominal", current.contains(arguments[0]) else { throw Usage.parameters }
                    return try TrioAdapt.ForecastTrial(
                        number: subject, seed: seed, scenario: scenario, policy: policy
                    ).world().run(controller, steps: steps)
                }
                if let profile = TrioAdapt.Hovorka.Parameters.all.first(where: { $0.number == subject }) {
                    guard option == "nominal", current.contains(arguments[0])
                    else { throw Usage.parameters }
                    let transfer = TrioAdapt.TransferTrial(subject: profile, seed: seed, scenario: scenario, policy: policy)
                    return try transfer.world().run(controller, steps: steps)
                }
                guard (1 ... 10).contains(subject) else { throw Usage.parameters }
                if policy == .spaced {
                    guard (3 ... 10).contains(subject), (4101 ... 4104).contains(seed) else { throw Usage.parameters }
                }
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
                guard let mode = TrioAdapt.ForecastMode(rawValue: arguments[0]) else { throw Usage.parameters }
                let options: TrioAdapt.ForecastOptions = option == "development" ? .init() : .selected
                samples = try simulate(TrioAdapt.PredictiveController(experiment: mode, options: options))
            case "balance",
                 "bayes",
                 "daily",
                 "frozen",
                 "matched":
                guard let method = TrioAdapt.NeedEstimator.Method(rawValue: arguments[0]) else { throw Usage.parameters }
                samples = try simulate(TrioAdapt.PredictiveController(method))
            default: throw Usage.parameters
            }
            try export(samples)
        }

        private static func writeEvaluation(_ command: String, _ arguments: [String]) throws {
            guard arguments.count == (command == "offset-evaluate" ? 5 : 6),
                  let subject = Int(arguments[1]), let seed = UInt64(arguments[2]),
                  let scenario = TrioAdapt.Scenario(rawValue: arguments[3]),
                  let response = TrioAdapt.RegimeResponse(TrioAdapt.RegimeResponse.selectedIndex)
            else { throw Usage.parameters }
            func write<T: Encodable>(_ manifest: T, _ traces: [[TrioAdapt.Trial.Sample]]) throws {
                let encoder = JSONEncoder()
                encoder.outputFormatting = .sortedKeys
                try FileHandle.standardError.write(contentsOf: encoder.encode(manifest))
                for trace in traces { try export(trace) }
            }
            if command == "schedule-search" {
                guard let arm = TrioAdapt.ScheduleSearch.Arm(rawValue: arguments[4]),
                      let mode = TrioAdapt.ScheduleStudy.Mode(rawValue: arguments[5]) else { throw Usage.parameters }
                let study = TrioAdapt.ScheduleStudy(subject: subject, seed: seed, scenario: scenario, arm: arm, mode: mode)
                let offset = try (401 ... 404).contains(subject)
                    ? TrioAdapt.OffsetTrial(number: subject, seed: seed, scenario: scenario, policy: .standard) : nil
                let result = try study.run(response: response, offset: offset)
                return try write(result.evidence, result.traces)
            }
            guard let policy = TrioAdapt.ReviewPolicy(rawValue: arguments[4]) else { throw Usage.parameters }
            if command == "offset-evaluate" {
                let trial = try TrioAdapt.OffsetTrial(number: subject, seed: seed, scenario: scenario, policy: policy)
                let result = try TrioAdapt.OffsetEvaluation.evaluate(trial, response: response)
                return try write(result.evidence, result.traces)
            }
            let study = try TrioAdapt.RegimeEvaluation(
                subject: subject, seed: seed, scenario: scenario, policy: policy, option: arguments[5]
            )
            let result = try study.run(response: response)
            try write(result.evidence, result.traces)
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
