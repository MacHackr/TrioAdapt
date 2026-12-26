import Foundation

extension TrioAdapt {
    /// Synchronous rendezvous between the existing delegates, the APS queue and SwiftUI.
    /// The lock covers state-machine operations only. No driver, user callback or I/O under the lock.
    final class BenchRuntime: @unchecked Sendable {
        static let shared = BenchRuntime()
        private let lock = NSLock()
        private var session = BenchLink()

        var status: BenchLink.Status {
            lock.withLock {
                session.expire(at: Date())
                return session.status
            }
        }

        func begin() {
            lock.withLock { session.begin(at: Date()) }
        }

        func stop(_ reason: BenchLink.Fault? = nil) {
            lock.withLock { session.stop(reason) }
        }

        func intake(from source: BenchLink.Source) -> BenchLink.Intake? {
            lock.withLock { session.intake(from: source) }
        }

        func sample(_ token: BenchLink.Intake, value: Int, measured: Date) {
            lock.withLock { session.receive(token, value: value, measured: measured, now: Date()) }
        }

        func request() -> BenchLink.Probe? {
            lock.withLock { session.request(at: Date()) }
        }

        func confirm(
            _ probe: BenchLink.Probe, endpoint: BenchLink.Endpoint, synchronized: Date?, reliable: Bool
        ) {
            lock.withLock {
                session.confirm(probe, endpoint: endpoint, synchronized: synchronized, reliable: reliable, now: Date())
            }
        }

        func advance() {
            lock.withLock { session.advance(at: Date()) }
        }
    }
}
