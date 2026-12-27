import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Session-scoped pump status queries") struct BenchQueryTests {
    typealias Runtime = TrioAdapt.BenchRuntime
    typealias Link = TrioAdapt.BenchLink

    private func ready(_ runtime: Runtime) throws -> Link.Probe {
        runtime.begin()
        let input = try #require(runtime.intake(from: .plugin))
        runtime.sample(input, value: 130, measured: Date())
        let query = try #require(runtime.request())
        try #require(runtime.awaiting(query))
        return query
    }

    @Test("Neither ordinary app wake-ups nor a started session can poll without an accepted local reading")  func request() throws {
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

    @Test("An invalid preflight, delayed reply or rejection is valid for one ticket only")  func replaced() throws {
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

    @Test("No invitation to enter the APS queue on a missing or unreliable response")  func invalid() throws {
        for reliable in [true, false] {
            let runtime = Runtime()
            let ticket = try ready(runtime)
            let stamp: Date? = reliable ? nil : Date()
            #expect(!runtime.confirm(ticket, endpoint: .simulator, synchronized: stamp, reliable: reliable))
            #expect(runtime.status.fault == .pump && !runtime.awaiting(ticket))
            #expect(runtime.status.confirmation == (reliable ? .missing : .uncertain))
        }
    }

    @Test("A hundred competing replies can grant exactly one APS notification")  func concurrent() async throws {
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
