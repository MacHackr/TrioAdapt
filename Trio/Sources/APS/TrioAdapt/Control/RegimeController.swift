import Foundation

extension TrioAdapt {
    /// Fixed TA-10b family of 36 experiments. These weights are dimensionless model controls.
    struct RegimeResponse: Equatable, Sendable {
        let index: Int
        let baseline, caution, rise, fall: Double

        init?(_ index: Int) {
            guard (0 ..< 36).contains(index) else { return nil }
            self.index = index
            baseline = [0.0, 0.5, 1][index / 12]
            caution = [0.0, 0.35][index / 6 % 2]
            rise = [0.62, 0.92, 1.22][index / 2 % 3]
            fall = [0.84, 1.14][index % 2]
        }

        func update(
            _ old: Double, estimate: RegimePosterior.Estimate, edit: Double, minimum: Int
        ) -> Double {
            let effect = estimate.change + baseline * estimate.bias - edit
            let reduced = max(0, abs(effect) - caution * estimate.spread)
            let proposed = exp((effect < 0 ? -fall : rise) * reduced)
            let allowance = minimum < 94 ? 0.0 : 0.055
            let advanced = old + min(allowance, max(-0.08, proposed - old))
            return min(minimum < 78 ? 1 : 1.45, max(0.65, advanced))
        }
    }

    /// The original planner can consume this bounded, virtual research signal.
    /// No information from the plant or future decision is used here.
    struct RegimeSignal: Equatable, Sendable {
        fileprivate(set) var factor = 1.0
        fileprivate(set) var uncertainty = 0.15
    }

    struct RegimeTracker: Sendable {
        private var window = RegimeWindow()
        private let classifier: RegimeEvidence
        private let response: RegimeResponse
        private var posterior: RegimePosterior
        private var firstScale: Double?
        private var priorProfile: BenchProfile?
        private(set) var signal = RegimeSignal()
        private(set) var supported = 0
        private(set) var lastBlock: RegimeBlock?
        var estimate: RegimePosterior.Estimate { posterior.estimate }
        var missing: Int { posterior.unsupported }

        init(classifier: RegimeEvidence, posterior: RegimePosterior, response: RegimeResponse) {
            self.classifier = classifier
            self.posterior = posterior
            self.response = response
        }

        mutating func ingest(_ input: Observation) throws {
            let p = input.profile
            guard p.scale.isFinite, p.scale > 0 else { throw RegimePosterior.Failure.invalidObservation }
            lastBlock = nil
            let origin = firstScale ?? p.scale
            let prior = priorProfile ?? p
            let edit = log(prior.scale / origin)
            firstScale = origin
            priorProfile = p
            switch window.ingest(input) {
            case .open: break
            case .interrupted:
                posterior.reset()
                firstScale = p.scale
                signal = RegimeSignal()
                supported = 0
            case let .closed(block):
                lastBlock = block
                try process(block, edit: edit)
            }
            if prior != p {
                // A manual change owns the new profile. Retain the causal evidence but
                // require three newly supported blocks before changing the planner signal.
                signal = RegimeSignal()
                supported = 0
            }
        }

        private mutating func process(_ block: RegimeBlock, edit: Double) throws {
            guard block.eligible, let minimum = block.minimum else {
                try posterior.observe(logits: nil, count: block.observations, prior: classifier.logPrior, edit: edit)
                if posterior.unsupported >= 6 {
                    supported = 0
                    signal = RegimeSignal()
                }
                signal.uncertainty = 0.22
                return
            }
            guard let logits = classifier.logits(block.features) else { throw RegimePosterior.Failure.invalidObservation }
            try posterior.observe(logits: logits, count: block.observations, prior: classifier.logPrior, edit: edit)
            supported = min(3, supported + 1)
            guard supported >= 3 else {
                signal = RegimeSignal()
                return
            }
            let summary = posterior.estimate
            signal.factor = response.update(signal.factor, estimate: summary, edit: edit, minimum: minimum)
            signal.uncertainty = min(0.24, max(0.06, 0.04 + summary.spread))
        }
    }

    /// A separate estimator with the exact TA-04 forecast and receding-horizon planner.
    /// All decisions remain BenchDecision values for the closed numerical endpoint.
    struct RegimeController: VirtualController, Sendable {
        private var planner = PredictiveController(experiment: .calibrated, options: .selected)
        private(set) var tracker: RegimeTracker

        init(classifier: RegimeEvidence, posterior: RegimePosterior, response: RegimeResponse) {
            tracker = RegimeTracker(classifier: classifier, posterior: posterior, response: response)
        }

        mutating func decide(_ input: Observation) throws -> BenchDecision {
            try tracker.ingest(input)
            let inferred = tracker.signal
            var result = try planner.decide(input, inferred: inferred)
            // Preserve the estimate in a display-only record even on a waiting/cancellation step.
            result.factor = inferred.factor
            result.uncertainty = inferred.uncertainty
            return result
        }
    }
}
