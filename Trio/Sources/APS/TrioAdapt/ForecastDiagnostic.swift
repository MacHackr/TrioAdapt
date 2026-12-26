#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    extension TrioAdapt {
        /// Receives only accumulated scores *after* each decision. Never provides inputs to the planner.
        final class ForecastDiagnostic {
            typealias Audit = ForecastCalibration.Audit

            struct Result: Codable {
                let minutes, observations: Int
                let baselineAbsolute, adjustedAbsolute: Double
                let baselineOver20, adjustedOver20: Int
            }

            private var tick = 0
            private var before: [Audit] = []
            private var previous: [Audit] = []

            func record(_ current: [Audit]) throws {
                guard current.count == ForecastCalibration.count, tick < length else {
                    throw Metabolism.Failure.invalidState
                }
                for (a, b) in zip(previous, current) {
                    guard a.observations <= b.observations, b.observations <= a.observations + 1,
                          a.baselineAbsolute <= b.baselineAbsolute, a.adjustedAbsolute <= b.adjustedAbsolute,
                          a.baselineOver20 <= b.baselineOver20, a.adjustedOver20 <= b.adjustedOver20
                    else { throw Metabolism.Failure.invalidState }
                }
                previous = current
                tick += 1
                if tick == warmup { before = current }
            }

            func result() throws -> [Result] {
                guard tick == length, before.count == previous.count else { throw Metabolism.Failure.invalidState }
                return try previous.indices.map { index in
                    let a = before[index]
                    let b = previous[index]
                    let n = b.observations - a.observations
                    guard (1 ... (length - warmup) / ForecastCalibration.stride).contains(n) else {
                        throw Metabolism.Failure.invalidState
                    }
                    return Result(
                        minutes: (index + 1) * 5 * ForecastCalibration.stride, observations: n,
                        baselineAbsolute: b.baselineAbsolute - a.baselineAbsolute,
                        adjustedAbsolute: b.adjustedAbsolute - a.adjustedAbsolute,
                        baselineOver20: b.baselineOver20 - a.baselineOver20,
                        adjustedOver20: b.adjustedOver20 - a.adjustedOver20
                    )
                }
            }

            struct Monitored: VirtualController {
                var policy: PredictiveController
                let sink: ForecastDiagnostic

                mutating func decide(_ input: Observation) throws -> BenchDecision {
                    let decision = try policy.decide(input)
                    try sink.record(policy.forecastAudit)
                    return decision
                }
            }
        }
    }
#endif
