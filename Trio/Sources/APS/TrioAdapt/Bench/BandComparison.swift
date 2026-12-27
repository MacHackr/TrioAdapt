import Foundation

extension TrioAdapt {
    /// An additional synthetic pair. No command, receipt, quantity or hidden need
    /// leaves the computation. Each plotted interval was issued before its observation.
    struct BandComparison: TrioAdaptSupplement {
        enum Control: String, Sendable, CaseIterable {
            case fixed = "Feste Grenzen"
            case first = "Erster Entwurf"
            case trio = "Trio 1.1.0"
        }

        enum Horizon: Int, CaseIterable, Sendable {
            case near = 12
            case far = 30
            var minutes: Int { rawValue * 5 }
        }

        struct Moment: Identifiable, Equatable, Sendable {
            let id: Int
            let horizon: Horizon
            let event: Bool
            let prediction: ForecastBands.Triplet
            let observed: Int
            var issue: Int { id - horizon.rawValue }
            var elapsed: Int { (id - warmup) * 5 }
            var below: Bool { Double(observed) < prediction.lower }
            var above: Bool { Double(observed) > prediction.upper }
        }

        let trial: Replay
        let learner, fixed: Readout
        let learnedReport, fixedReport: BandStudy.Report
        private let near, far: [Moment]

        static func accepts(_ choice: Replay) -> Bool { choice.supportsBands }

        func moments(_ horizon: Horizon) -> [Moment] {
            horizon == .near ? near : far
        }

        func cell(_ horizon: Horizon, event: Bool) -> ForecastBands.Cell? {
            learnedReport.forecast.cells.first { $0.steps == horizon.rawValue && $0.event == event }
        }

        init(_ trial: Replay, progress: ((Int) -> Void)? = nil) throws {
            try Task.checkCancellation()
            guard trial.supportsBands else { throw Replay.Failure.invalidSample }
            self.trial = trial
            let online = try trial.banded(.onlineBand, progress: progress)
            try Task.checkCancellation()
            let constant = try trial.banded(.staticBand) { progress?(length + $0) }
            try Task.checkCancellation()
            guard zip(online.samples, constant.samples).allSatisfy({ a, b in
                a.step == b.step && a.stimulus == b.stimulus && a.truth == b.truth
            }) else { throw Replay.Failure.invalidSample }
            learner = try Readout(samples: online.samples)
            fixed = try Readout(samples: constant.samples)
            learnedReport = online.report
            fixedReport = constant.report
            (near, far) = try Self.timeline(online)
        }

        /// Reconstruct display points from a completed synthetic run. This pass is
        /// downstream and cannot influence the controller. Check against its own ledger.
        private static func timeline(_ run: BandStudy.Result) throws -> ([Moment], [Moment]) {
            var forecast = ForecastBands(.onlineBand)
            var prior: Double?
            var start = 0, announced = 0
            var issued: [(ForecastBands.Pair, Bool)] = []
            var near: [Moment] = [], far: [Moment] = []
            for item in run.samples {
                if item.step.isMultiple(of: hour) { try Task.checkCancellation() }
                let reset = prior != nil && prior != item.scale
                let meal = item.stimulus.reported + item.rescue > 0
                prior = item.scale
                guard let q = try forecast.ingest(item.sensor, event: meal, restart: reset), let y = item.sensor else {
                    start = item.step + 1
                    issued.removeAll(keepingCapacity: true)
                    continue
                }
                let events = forecast.audit.cells[1].issued
                let context = events > announced
                announced = events
                let position = item.step - start
                guard position == issued.count else { throw Replay.Failure.incomplete }
                for lag in Horizon.allCases where position >= lag.rawValue {
                    let (earlier, event) = issued[position - lag.rawValue]
                    let value = lag == .near ? earlier.near : earlier.far
                    let point = Moment(id: item.step, horizon: lag, event: event, prediction: value, observed: y)
                    if lag == .near { near.append(point) } else { far.append(point) }
                }
                issued.append((q, context))
            }
            guard forecast.audit == run.report.forecast else { throw Replay.Failure.invalidSample }
            for cell in run.report.forecast.cells {
                let series = cell.steps == Horizon.near.rawValue ? near : far
                let points = series.filter { $0.event == cell.event }
                guard points.count == cell.scored, points.filter(\.below).count == cell.below,
                      points.filter(\.above).count == cell.above,
                      points.filter({ Double($0.observed) < $0.prediction.middle }).count == cell.underMiddle
                else { throw Replay.Failure.invalidSample }
            }
            return (near, far)
        }
    }
}

typealias TrioAdaptBandRun = TrioAdaptComparisonRun<TrioAdapt.BandComparison>
