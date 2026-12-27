import Foundation
import Observation

/// An optional display comparison over a pair of simulated worlds. When interrupted,
/// the worker is cancelled and both sides of any unfinished pair are discarded.
protocol TrioAdaptSupplement: Sendable {
    init(_ trial: TrioAdapt.Replay, progress: ((Int) -> Void)?) throws
    var trial: TrioAdapt.Replay { get }
    static func accepts(_ choice: TrioAdapt.Replay) -> Bool
}

enum TrioAdaptSupplementEvent<Result: TrioAdaptSupplement>: Sendable {
    case progress(Int)
    case result(Result)
}

extension TrioAdaptSupplement {
    typealias Event = TrioAdaptSupplementEvent<Self>
    static var work: Int { TrioAdapt.length * 2 }

    static func events(_ trial: TrioAdapt.Replay) -> AsyncThrowingStream<Event, Error> {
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

/// A new request clears the previous pair. No partial result is displayed after interruption.
@MainActor @Observable final class TrioAdaptComparisonRun<Comparison: TrioAdaptSupplement> {
    private(set) var progress = 0
    private(set) var running: TrioAdapt.Replay?
    private(set) var result: Comparison?
    private(set) var failed = false
    @ObservationIgnored private var current: Task<Void, Never>?
    @ObservationIgnored private var generation = 0

    func start(_ trial: TrioAdapt.Replay, events: AsyncThrowingStream<Comparison.Event, Error>? = nil) {
        clear()
        guard Comparison.accepts(trial) else {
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
