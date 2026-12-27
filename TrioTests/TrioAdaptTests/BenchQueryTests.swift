import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Session-scoped pump status queries") struct BenchQueryTests {
    typealias Runtime = TrioAdapt.BenchRuntime
    typealias Link = TrioAdapt.BenchLink

    @Test("An old storage callback cannot request a read or revoke a later session") func stored() throws {
        let runtime = Runtime()
        runtime.begin()
        let old = try #require(runtime.intake(from: .plugin))
        runtime.stop()
        runtime.begin()
        let fresh = try #require(runtime.intake(from: .plugin))
        let time = Date()
        #expect(!runtime.sample(old, value: 127, measured: time, readiness: .signalLoss))
        #expect(!runtime.sample(old, value: 127, measured: time))
        #expect(runtime.status.active && runtime.status.ignored == 0 && runtime.request() == nil)
        #expect(runtime.sample(fresh, value: 127, measured: time))
        #expect(!runtime.sample(old, value: 127, measured: time, readiness: .missing))
        let ticket = try #require(runtime.request())
        #expect(runtime.awaiting(ticket))
        #expect(runtime.confirm(ticket, endpoint: .device, synchronized: Date(), reliable: true))
        runtime.advance()
        #expect(runtime.status.ticks == 1)
    }

    @Test("A connection problem discovered after storage blocks the current frame") func loss() throws {
        let states: [TrioAdapt.BenchReadiness] = [
            .missing, .external, .incomplete, .unavailable, .signalLoss, .noSession, .warming, .unstable
        ]
        for state in states {
            let runtime = Runtime()
            runtime.begin()
            let token = try #require(runtime.intake(from: .plugin))
            #expect(token.source == .plugin)
            #expect(!runtime.sample(token, value: 135, measured: Date(), readiness: state))
            #expect(runtime.request() == nil && !runtime.status.active && runtime.status.fault == .sensor)
            #expect(!runtime.sample(token, value: 135, measured: Date()))
        }
    }

    @Test("Concurrent duplicate storage completions request exactly one heartbeat") func duplicates() async throws {
        let runtime = Runtime()
        runtime.begin()
        let token = try #require(runtime.intake(from: .simulator))
        #expect(token.source == .simulator)
        let time = Date()
        let accepted = await withTaskGroup(of: Bool.self) { group in
            for _ in 0 ..< 100 {
                group.addTask { runtime.sample(token, value: 119, measured: time, readiness: .ready) }
            }
            var count = 0
            for await admitted in group where admitted { count += 1 }
            return count
        }
        #expect(accepted == 1 && runtime.status.ignored == 99)
        let query = try #require(runtime.request())
        #expect(runtime.awaiting(query) && runtime.request() == nil)
    }

    private func ready(_ runtime: Runtime) throws -> Link.Probe {
        runtime.begin()
        let input = try #require(runtime.intake(from: .plugin))
        runtime.sample(input, value: 130, measured: Date())
        let query = try #require(runtime.request())
        try #require(runtime.awaiting(query))
        return query
    }

    @Test("Neither ordinary app wake-ups nor a started session can poll without an accepted local reading") func request() throws {
        let runtime = Runtime()
        #expect(runtime.request() == nil)
        runtime.begin()
        #expect(runtime.request() == nil)
        let token = try #require(runtime.intake(from: .simulator))
        runtime.sample(token, value: 110, measured: Date().addingTimeInterval(-240))
        #expect(runtime.request() == nil)
        runtime.sample(token, value: 120, measured: Date())
        let query = try #require(runtime.request())
        #expect(runtime.request() == nil)
        #expect(runtime.confirm(query, endpoint: .simulator, synchronized: Date(), reliable: true))
        #expect(!runtime.awaiting(query))
        #expect(!runtime.confirm(query, endpoint: .simulator, synchronized: Date(), reliable: true))
        #expect(runtime.request() == nil)
        runtime.advance()
        #expect(runtime.status.ticks == 1)
        runtime.sample(token, value: 121, measured: Date())
        #expect(runtime.request() == nil && runtime.status.ignored == 2)
        runtime.stop()
        #expect(runtime.request() == nil)
    }

    @Test("An invalid preflight, delayed reply or rejection is valid for one ticket only") func replaced() throws {
        let runtime = Runtime()
        let prior = try ready(runtime)
        runtime.stop(.changed)
        let next = try ready(runtime)
        #expect(!runtime.awaiting(prior) && runtime.awaiting(next))
        runtime.reject(prior, reason: .unavailable)
        #expect(runtime.awaiting(next))
        #expect(!runtime.confirm(prior, endpoint: .device, synchronized: Date(), reliable: true))
        #expect(runtime.status.phase == .refresh)
        runtime.reject(next, reason: .missingPump)
        #expect(runtime.status.fault == .missingPump)
        #expect(!runtime.confirm(next, endpoint: .device, synchronized: Date(), reliable: true))
        #expect(!runtime.awaiting(next))
        runtime.advance()
        #expect(runtime.status.ticks == 0)
    }

    @Test("No invitation to enter the APS queue on a missing or unreliable response") func invalid() throws {
        for reliable in [true, false] {
            let runtime = Runtime()
            let ticket = try ready(runtime)
            let stamp: Date? = reliable ? nil : Date()
            #expect(!runtime.confirm(ticket, endpoint: .simulator, synchronized: stamp, reliable: reliable))
            #expect(runtime.status.fault == .pump && !runtime.awaiting(ticket))
            #expect(runtime.status.confirmation == (reliable ? .missing : .uncertain))
        }
    }

    @Test("A hundred competing replies can grant exactly one APS notification") func concurrent() async throws {
        let runtime = Runtime()
        let query = try ready(runtime)
        let granted = await withTaskGroup(of: Bool.self, returning: Int.self) { group in
            for _ in 0 ..< 100 {
                group.addTask { runtime.confirm(query, endpoint: .simulator, synchronized: Date(), reliable: true) }
            }
            var count = 0
            for await accepted in group where accepted { count += 1 }
            return count
        }
        #expect(granted == 1)
        runtime.advance()
        runtime.advance()
        #expect(runtime.status.ticks == 1)
    }
}
