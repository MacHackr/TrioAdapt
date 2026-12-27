import Foundation

extension TrioAdapt {
    enum ForecastMode: String, Sendable, CaseIterable {
        case reversible
        case calibrated
        case combined
    }

    struct ForecastOptions: Codable, Equatable, Sendable {
        var change = ReturnSettings()
        var prediction = CalibrationSettings()
    }

    /// The two additional mechanisms can be ablated independently. Only the closed virtual
    /// endpoint can ever consume the planner output, including in the iPhone comparison.
    struct ForecastLearning: Sendable {
        let options: ForecastOptions
        let mode: ForecastMode
        var reversible: ReversibleEstimate?
        var calibration: ForecastCalibration?

        init(
            _ mode: ForecastMode, options: ForecastOptions, tuning: PredictiveParameters,
            continuity: ObservationContinuity = .restart
        ) {
            self.mode = mode
            self.options = options
            if mode != .calibrated { reversible = ReversibleEstimate(options.change, continuity: continuity) }
            if mode != .reversible { calibration = ForecastCalibration(settings: options.prediction, tuning: tuning) }
        }

        mutating func interrupt(long: Bool, missing: Bool = false, warming: Bool = false) {
            reversible?.interrupt(long: long, missing: missing, warming: warming)
            calibration?.interrupt(clearFits: long)
        }

        /// Express each interval in the same internal units as the existing prediction.
        /// Pending mass includes the just-announced event. No future inputs or simulator state.
        mutating func project(
            input: Observation, signal: SensorTrack, model: DelayModel, impact: DelayModel.Impact?,
            factor: Double, tuning: PredictiveParameters
        ) -> ForecastCalibration.Projection? {
            guard calibration != nil, let impact else { return nil }
            let p = input.profile
            let sensitivity = p.sensitivity * tuning.gain
            let source = sensitivity * (p.hourly / 12 + tuning.carbGain * impact.carbs / p.gramsPerUnit)
            let exposure = sensitivity * impact.insulin
            let reversion = 1 - exp(-5 / tuning.reversionMinutes)
            let modeled = source - sensitivity / factor * impact.insulin
            let residual = signal.velocity - (modeled - reversion * (signal.level - tuning.resting))
            let disturbance = min(3, max(-4, residual)) * tuning.slopeWeight
            let added = input.announcedGrams + input.rescueGrams
            let excess = model.pendingInsulin + input.mealUnits - (p.hourly / 12 * DelayModel.carry)
            let basal = max(0.1, p.hourly)
            func bounded(_ value: Double) -> Double { min(2, max(-2, value)) }
            let x = ForecastCalibration.Features(
                1, bounded((signal.level - p.target) / 60), bounded(signal.velocity / 4),
                bounded(excess / (5 * basal)), bounded((model.pendingCarbs + added) / 70),
                bounded((impact.insulin * 12 / basal - 1) / 2),
                bounded(impact.carbs * 12 / (3 * basal * p.gramsPerUnit)), bounded((factor - 1) * 4)
            )
            return calibration?.update(.init(
                level: signal.level, extrapolation: signal.level + 1.3 * signal.velocity,
                disturbance: disturbance, factor: factor, features: x,
                source: source, exposure: exposure, event: added > 0
            ))
        }
    }
}
