import Foundation

extension TrioAdapt {
    /// Receding-horizon research controller. Its sole action type is accepted by VirtualPump.
    struct PredictiveController: VirtualController, Sendable {
        private var model: DelayModel?
        private var scheduled: DelayModel?
        private var signal = SensorTrack()
        private var estimator: NeedEstimator
        private var previousGrams = 0.0
        private var previousProfile: BenchProfile?
        private var clock: Date?
        private var recentLow = 0
        private var extensionState: ForecastLearning?
        var forecastAudit: [ForecastCalibration.Audit] { extensionState?.calibration?.audit ?? [] }
        var evidenceEvent: EvidenceEvent { extensionState?.reversible?.lastEvent ?? .none }

        init(experiment: ForecastMode, options: ForecastOptions, continuity: ObservationContinuity = .restart) {
            self.init(learning: true)
            extensionState = ForecastLearning(
                experiment, options: options, tuning: estimator.parameters, continuity: continuity
            )
        }

        /// Fixed TA-01 pair. The ablation holds both estimate and uncertainty at their priors.
        init(learning: Bool) {
            self.init(learning ? .daily : .frozen, parameters: .selected)
        }

        init(_ method: NeedEstimator.Method, parameters: PredictiveParameters? = nil) {
            let selected = parameters ?? (method == .daily ? .daily : .original)
            estimator = NeedEstimator(method: method, parameters: selected)
        }

        mutating func decide(_ input: Observation) throws -> BenchDecision {
            try decide(input, inferred: nil)
        }

        mutating func decide(_ input: Observation, inferred: RegimeSignal?) throws -> BenchDecision {
            let profile = input.profile
            let previousLevel = signal.level
            let previousValid = signal.valid >= 3
            if let clock, input.time.timeIntervalSince(clock) != 300 {
                // Out-of-sequence data cannot be interpreted as a full new 5-minute receipt.
                guard input.time > clock else { return hold(input) }
                reset()
            }
            if previousProfile != nil, previousProfile != profile {
                // Retain already committed mass but never stack the old estimate on a manual edit.
                estimator.invalidate(longGap: true)
                extensionState?.interrupt(long: true)
            }
            if model == nil {
                model = DelayModel(hourly: profile.hourly)
                scheduled = model
            }
            var impact: DelayModel.Impact?
            if let received = input.previous, clock != nil {
                guard received.total.isFinite, received.total >= 0 else {
                    reset()
                    return hold(input)
                }
                impact = model?.advance(units: received.total, grams: previousGrams)
                let old = previousProfile ?? profile
                let nominal = old.hourly / 12 + previousGrams / old.gramsPerUnit
                impact?.scheduled = scheduled?.advance(units: nominal, grams: 0).insulin
            } else if clock != nil {
                reset()
                return hold(input)
            }
            previousGrams = input.announcedGrams + input.rescueGrams
            clock = input.time
            previousProfile = profile

            guard signal.update(input.sensor), let observed = input.sensor else {
                estimator.invalidate(longGap: signal.loss >= 24)
                extensionState?.interrupt(long: signal.loss >= 24, missing: input.sensor == nil, warming: signal.valid > 0)
                return hold(input)
            }
            if observed < 85 || input.rescueGrams > 0 { recentLow = hour }
            if recentLow > 0 { recentLow -= 1 }
            if inferred == nil, previousValid, let impact {
                if extensionState?.reversible == nil {
                    estimator.observe(from: previousLevel, to: signal.level, impact: impact, profile: profile)
                } else {
                    extensionState?.reversible?.observe(
                        from: previousLevel, to: signal.level, impact: impact, profile: profile,
                        event: input.announcedGrams + input.rescueGrams > 0
                    )
                }
            } else {
                extensionState?.reversible?.finishRecovery()
            }
            let factor = inferred?.factor ?? extensionState?.reversible?.factor ?? estimator.factor
            let uncertainty = inferred?.uncertainty ?? extensionState?.reversible?.uncertainty ?? estimator.uncertainty
            let effective = 1 + estimator.parameters.influence * (factor - 1)
            guard let model else { return hold(input) }
            let projected = extensionState?.project(
                input: input, signal: signal, model: model, impact: impact, factor: effective, tuning: estimator.parameters
            )
            let short = signal.level + 4 * min(0, signal.velocity)
            if observed < 88 || short < 85 || input.rescueGrams > 0 {
                return BenchDecision(
                    temporary: TemporaryRate(hourly: 0, minutes: 30),
                    factor: factor, state: .guarded, uncertainty: uncertainty
                )
            }
            let planned = Self.plan(
                input, model: model, signal: signal, impact: impact, factor: effective,
                uncertainty: uncertainty, parameters: estimator.parameters, projection: projected
            )
            guard planned.isFinite else {
                reset()
                return hold(input)
            }
            let ceiling = recentLow > 0 ? profile.hourly : VirtualPump.maxRate
            let amount = VirtualPump.rounded(min(ceiling, max(0, planned)))
            let state: BenchDecision.State = recentLow > 0 ? .guarded : abs(factor - 1) >= 0.05 ? .adapting : .tracking
            return BenchDecision(
                temporary: TemporaryRate(hourly: amount, minutes: 30),
                factor: factor, state: state, uncertainty: uncertainty
            )
        }

        private mutating func reset() {
            if let state = extensionState {
                self = Self(
                    experiment: state.mode, options: state.options,
                    continuity: state.reversible?.clock.policy ?? .restart
                )
            } else {
                self = Self(estimator.method, parameters: estimator.parameters)
            }
        }

        private func hold(_ input: Observation) -> BenchDecision {
            // Cancel an outstanding high temp, but let a protective reduction expire.
            let cancel = (input.active?.hourly ?? 0) > input.profile.hourly
            return BenchDecision(
                temporary: cancel ? TemporaryRate(hourly: 0, minutes: 0) : nil,
                factor: extensionState?.reversible?.factor ?? estimator.factor, state: .waiting,
                uncertainty: extensionState?.reversible?.uncertainty ?? estimator.uncertainty
            )
        }

        private static let horizon = 42

        /// Unit step response of the delay model to 30 minutes at one additional rate unit.
        /// Precomputing the linear term allows exact search of the pump grid at low cost.
        private static func response(reversion: Double) -> [Double] {
            var model = DelayModel(hourly: 0)
            var effect = 0.0
            return (0 ..< horizon).map { tick in
                let flux = model.advance(units: tick < 6 ? 1.0 / 12 : 0, grams: 0)
                effect = (1 - reversion) * effect + flux.insulin
                return effect
            }
        }

        private static let baseResponse = response(reversion: NeedEstimator.reversion)

        private struct Prediction {
            let center: Double
            let lower: Double
            let response: Double
        }

        private static func plan(
            _ input: Observation, model: DelayModel, signal: SensorTrack, impact: DelayModel.Impact?,
            factor: Double, uncertainty: Double, parameters tuning: PredictiveParameters,
            projection: ForecastCalibration.Projection?
        ) -> Double {
            let p = input.profile
            let basal = p.hourly * factor
            let sensitivity = p.sensitivity * tuning.gain
            let effectiveISF = sensitivity / factor
            let resting = tuning.resting
            let reversion = 1 - exp(-5 / tuning.reversionMinutes)
            let effects = tuning.reversionMinutes == 230 ? baseResponse : response(reversion: reversion)
            var predicted = signal.level + 1.3 * signal.velocity
            var discrepancy = signal.velocity
            if let impact {
                let modeled = sensitivity * (p.hourly / 12 + tuning.carbGain * impact.carbs / p.gramsPerUnit) - effectiveISF *
                    impact.insulin
                discrepancy -= modeled - reversion * (signal.level - resting)
            }
            discrepancy = min(3, max(-4, discrepancy)) * tuning.slopeWeight
            var future = model
            var postMeal = 0.0
            var points: [Prediction] = []
            points.reserveCapacity(horizon / 3)
            for k in 0 ..< horizon {
                let flux = future.advance(
                    units: basal / 12 + (k == 0 ? input.mealUnits : 0),
                    grams: k == 0 ? input.announcedGrams + input.rescueGrams : 0
                )
                let glucoseFromMeal = sensitivity * tuning.carbGain * flux.carbs / p.gramsPerUnit
                postMeal = postMeal * (1 - reversion) + glucoseFromMeal
                predicted += (resting - predicted) * reversion + glucoseFromMeal
                predicted += sensitivity * p.hourly / 12 - effectiveISF * flux.insulin + discrepancy
                discrepancy *= tuning.persistence
                if k % 3 == 2 {
                    let spread = min(1.0, Double(k + 1) / 18) * (7 + 34 * uncertainty) + tuning.reserve * postMeal
                    if let projection {
                        // Each correction is an error at one specific horizon, never an incremental
                        // disturbance. Do not feed it back into the open-loop propagation.
                        let correction = projection.at(k + 1)
                        let center = predicted + correction.bias
                        let extra = projection.tailWeight * max(0, correction.tail - spread)
                        points
                            .append(Prediction(
                                center: center,
                                lower: center - spread - extra,
                                response: effects[k] * effectiveISF
                            ))
                    } else {
                        points
                            .append(Prediction(center: predicted, lower: predicted - spread, response: effects[k] * effectiveISF))
                    }
                }
            }

            // The profile ceiling and pending insulin limit constrain the feasible candidates.
            let pending = model.pendingInsulin + input.mealUnits - (p.hourly / 12 * DelayModel.carry)
            let permitted = pending > 6 ? p.hourly : min(VirtualPump.maxRate, 3 * p.hourly)
            let last = input.previous?.hourly ?? p.hourly
            var best = Double.infinity
            var answer = 0.0
            for index in 0 ... Int((permitted * VirtualPump.increments).rounded()) {
                let candidate = Double(index) / VirtualPump.increments
                let deviation = candidate - basal
                var cost = tuning.inertia * (42 * deviation * deviation + 22 * (candidate - last) * (candidate - last))
                for (j, point) in points.enumerated() {
                    let drop = deviation * point.response
                    let error = point.center - drop - p.target
                    let danger = max(0, tuning.constraint - point.lower + drop)
                    let loss = (error < 0 ? 1.5 : 1) * error * error + 7 * danger * danger
                    cost += j >= 8 ? tuning.lateWeight * loss : loss
                }
                if cost < best {
                    best = cost
                    answer = candidate
                }
            }
            return answer
        }
    }
}
