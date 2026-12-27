#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    /// A closed study entry point. The unmodified TA-01 exporter remains bound to the archived checks.
    public enum TrioAdaptDeferralStudy {
        private enum Usage: Error, CustomStringConvertible {
            case parameters

            var description: String {
                "Expected defer pilot|fit|select|test subject seed or defer repeat subject seed scenario."
            }
        }

        public static func writeRun(arguments: [String]) throws {
            guard arguments.count >= 3, let stage = TrioAdapt.DeferralStudy.Stage(rawValue: arguments[0]),
                  arguments.count == (stage == .replication ? 4 : 3),
                  let subject = Int(arguments[1]), let seed = UInt64(arguments[2]) else { throw Usage.parameters }
            let scenario = arguments.count == 4 ? TrioAdapt.Scenario(rawValue: arguments[3]) : nil
            let study = try TrioAdapt.DeferralStudy(stage: stage, subject: subject, seed: seed, scenario: scenario)
            let result = try study.run()
            let encoder = JSONEncoder()
            encoder.outputFormatting = .sortedKeys
            try FileHandle.standardError.write(contentsOf: encoder.encode(result.manifest))
            for trace in result.traces { try export(trace) }
        }

        // Intentionally identical to the frozen StudyExport.swift. Checked by the TA-14 runner.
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
