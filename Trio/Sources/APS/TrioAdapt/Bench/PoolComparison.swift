import Foundation
import Observation

extension TrioAdapt {
    /// Reduced display-only results. The view retains neither physiological states nor virtual receipts.
    struct PoolComparison: Sendable {
        enum Control: String, Sendable, CaseIterable {
            case equal = "Gleich gewichtet"
            case first = "Erster Entwurf"
            case trio = "Trio 1.1.0"
        }

        struct Moment: Identifiable, Equatable, Sendable {
            let id: Int
            let segment: Int
            let issue: Int
            let weights: [Double]
            let loss, uniform, bound: Double
            var elapsed: Int { (id - warmup) * 5 }
        }

        let trial: Replay
        let learner, equal: Readout
        let moments: [Moment]
        let intervals: Int

        static let work = length * 2

        init(_ trial: Replay, progress: ((Int) -> Void)? = nil) throws {
            try Task.checkCancellation()
            guard trial.supportsPool else { throw Replay.Failure.invalidSample }
            self.trial = trial
            let active = try trial.pooled(.pool, progress: progress)
            try Task.checkCancellation()
            let flat = try trial.pooled(.equal) { progress?(length + $0) }
            try Task.checkCancellation()
            guard zip(active.samples, flat.samples).allSatisfy({ a, b in
                a.step == b.step && a.stimulus == b.stimulus && a.truth == b.truth
            }) else { throw Replay.Failure.invalidSample }
            learner = try Readout(samples: active.samples)
            equal = try Readout(samples: flat.samples)
            var scores: [Moment] = []
            var segment = -1
            var loss = 0.0, uniform = 0.0, bound = 0.0
            var last: PoolStudy.Entry?
            var count = 0
            for entry in active.entries {
                let score = entry.update.score
                let ticket = score.ticket
                guard entry.step >= hour + 2, entry.step < length,
                      ticket.weights.count == ForecastPool.count,
                      ticket.weights.allSatisfy({ (0 ... 1).contains($0) }),
                      abs(ticket.weights.reduce(0, +) - 1) < 1E-10,
                      score.loss <= score.bound + 1E-10
                else { throw Replay.Failure.invalidSample }
                if entry.update.segment == segment {
                    guard let prior = last, prior.step + hour == entry.step, ticket == prior.update.next
                    else { throw Replay.Failure.invalidSample }
                } else {
                    guard entry.update.segment > segment, ticket.hour == 0,
                          entry.step > (last?.step ?? -1) + hour
                    else { throw Replay.Failure.invalidSample }
                    segment = entry.update.segment
                    count += 1
                }
                loss += score.loss
                uniform += score.unweightedLoss
                bound += score.bound
                scores.append(Moment(
                    id: entry.step, segment: segment, issue: entry.step - hour,
                    weights: ticket.weights, loss: loss, uniform: uniform, bound: bound
                ))
                last = entry
            }
            guard !scores.isEmpty, loss.isFinite, uniform.isFinite, bound.isFinite, loss <= bound + 1E-8
            else { throw Replay.Failure.incomplete }
            intervals = count
            moments = scores
        }

        func index(atOrBefore step: Int) -> Int? {
            moments.lastIndex { $0.id <= step }
        }

        enum Event: Sendable {
            case progress(Int)
            case result(PoolComparison)
        }

        static func events(_ trial: Replay) -> AsyncThrowingStream<Event, Error> {
            AsyncThrowingStream(bufferingPolicy: .bufferingNewest(1)) { output in
                let worker = Task.detached(priority: .utility) {
                    do {
                        let outcome = try Self(trial) { tick in output.yield(.progress(tick)) }
                        try Task.checkCancellation()
                        output.yield(.result(outcome))
                        output.finish()
                    } catch {
                        output.finish(throwing: error)
                    }
                }
                output.onTermination = { @Sendable _ in worker.cancel() }
            }
        }
    }
}

/// A new request clears the previous pair. No partial result is displayed after interruption.
@MainActor @Observable final class TrioAdaptPoolRun {
    typealias Comparison = TrioAdapt.PoolComparison

    private(set) var progress = 0
    private(set) var running: TrioAdapt.Replay?
    private(set) var result: Comparison?
    private(set) var failed = false
    @ObservationIgnored private var current: Task<Void, Never>?
    @ObservationIgnored private var generation = 0

    func start(_ trial: TrioAdapt.Replay, events: AsyncThrowingStream<Comparison.Event, Error>? = nil) {
        clear()
        guard trial.supportsPool else {
            failed = true
            return
        }
        let id = generation
        running = trial
        current = Task { [weak self] in
            do {
                for try await event in events ?? Comparison.events(trial) {
                    try Task.checkCancellation()
                    guard let self, id == generation else { return }
                    switch event {
                    case let .progress(tick):
                        guard (progress ... Comparison.work).contains(tick) else { throw TrioAdapt.Replay.Failure.invalidSample }
                        progress = tick
                    case let .result(pair):
                        guard pair.trial == trial else { throw TrioAdapt.Replay.Failure.invalidSample }
                        clear()
                        result = pair
                        return
                    }
                }
                throw TrioAdapt.Replay.Failure.incomplete
            } catch {
                guard let self, id == generation else { return }
                clear()
                failed = true
            }
        }
    }

    func clear() {
        generation += 1
        current?.cancel()
        current = nil
        running = nil
        result = nil
        progress = 0
        failed = false
    }
}
