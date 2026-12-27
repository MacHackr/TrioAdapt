import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Session-scoped pump status queries") struct BenchQueryTests {
    typealias Runtime = TrioAdapt.BenchRuntime
    typealias Link = TrioAdapt.BenchLink

    @Test("An earlier plugin failure cannot cancel a new session using the same physical manager")  func queuedReading() throws {
        let runtime = Runtime()
        let absent = runtime.intake(from: .plugin)
        runtime.begin()
        let previous = try #require(runtime.intake(from: .plugin))
        runtime.stop()
        runtime.begin()
        let current = try #require(runtime.intake(from: .plugin))
        let ticket = try #require(runtime.sample(current, value: 111, measured: Date()))
        #expect(runtime.request(ticket))
        let original = runtime.status
        runtime.rejectReading(absent)
        runtime.rejectReading(previous)
        #expect(runtime.status == original)
        #expect(runtime.awaiting(ticket))
        runtime.rejectReading(current)
        #expect(!runtime.status.active && runtime.status.fault == .sensor)
        #expect(!runtime.awaiting(ticket))
        #expect(!runtime.confirm(ticket, endpoint: .device, synchronized: Date(), reliable: true))
    }

    @Test("A previous failure and a new start commute under concurrent delivery") func racingReading() async throws {
        for _ in 0 ..< 100 {
            let runtime = Runtime()
            runtime.begin()
            let previous = try #require(runtime.intake(from: .plugin))
            await withTaskGroup(of: Void.self) { group in
                group.addTask { runtime.rejectReading(previous) }
                group.addTask { runtime.begin() }
            }
            let fresh = try #require(runtime.intake(from: .plugin))
            #expect(fresh != previous)
            #expect(runtime.status.active && runtime.status.fault == nil)
        }
    }

    @Test("An old storage callback cannot request a read or revoke a later session") func stored() throws {
        let runtime = Runtime()
        runtime.begin()
        let old = try #require(runtime.intake(from: .plugin))
        runtime.stop()
        runtime.begin()
        let fresh = try #require(runtime.intake(from: .plugin))
        let time = Date()
        #expect(runtime.sample(old, value: 127, measured: time, readiness: .signalLoss) == nil)
        #expect(runtime.sample(old, value: 127, measured: time) == nil)
        #expect(runtime.status.active && runtime.status.ignored == 0 && runtime.status.phase == .sensor)
        let ticket = try #require(runtime.sample(fresh, value: 127, measured: time))
        #expect(runtime.sample(old, value: 127, measured: time, readiness: .missing) == nil)
        #expect(runtime.request(ticket))
        #expect(runtime.awaiting(ticket))
        #expect(runtime.confirm(ticket, endpoint: .device, synchronized: Date(), reliable: true))
        runtime.advance(ticket)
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
            #expect(runtime.sample(token, value: 135, measured: Date(), readiness: state) == nil)
            #expect(!runtime.status.active && runtime.status.fault == .sensor)
            #expect(runtime.sample(token, value: 135, measured: Date()) == nil)
        }
    }

    @Test("Concurrent duplicate storage completions request exactly one heartbeat") func duplicates() async throws {
        let runtime = Runtime()
        runtime.begin()
        let token = try #require(runtime.intake(from: .simulator))
        #expect(token.source == .simulator)
        let time = Date()
        let accepted = await withTaskGroup(of: Link.Probe?.self) { group in
            for _ in 0 ..< 100 {
                group.addTask { runtime.sample(token, value: 119, measured: time, readiness: .ready) }
            }
            var tickets = [Link.Probe]()
            for await admitted in group {
                if let admitted { tickets.append(admitted) }
            }
            return tickets
        }
        #expect(accepted.count == 1 && runtime.status.ignored == 99)
        let query = try #require(accepted.first)
        #expect(runtime.request(query))
        #expect(runtime.awaiting(query) && !runtime.request(query))
    }

    private func ready(_ runtime: Runtime) throws -> Link.Probe {
        runtime.begin()
        let input = try #require(runtime.intake(from: .plugin))
        let query = try #require(runtime.sample(input, value: 130, measured: Date()))
        try #require(runtime.request(query))
        try #require(runtime.awaiting(query))
        return query
    }

    @Test("Each accepted local reading can grant only one status read") func request() throws {
        let runtime = Runtime()
        runtime.begin()
        let token = try #require(runtime.intake(from: .simulator))
        #expect(runtime.sample(token, value: 110, measured: Date().addingTimeInterval(-240)) == nil)
        let query = try #require(runtime.sample(token, value: 120, measured: Date()))
        #expect(!runtime.awaiting(query))
        #expect(runtime.request(query))
        #expect(!runtime.request(query))
        #expect(runtime.confirm(query, endpoint: .simulator, synchronized: Date(), reliable: true))
        #expect(!runtime.awaiting(query))
        #expect(!runtime.confirm(query, endpoint: .simulator, synchronized: Date(), reliable: true))
        #expect(!runtime.request(query))
        runtime.advance(query)
        #expect(runtime.status.ticks == 1)
        #expect(runtime.sample(token, value: 121, measured: Date()) == nil)
        #expect(!runtime.request(query) && runtime.status.ignored == 2)
        runtime.stop()
        #expect(!runtime.request(query))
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
        runtime.advance(next)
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
        runtime.advance(query)
        runtime.advance(query)
        #expect(runtime.status.ticks == 1)
    }

    @Test("Queued requests and APS messages cannot consume a new session") func queued() throws {
        let runtime = Runtime()
        let prior = try ready(runtime)
        try #require(runtime.confirm(prior, endpoint: .simulator, synchronized: Date(), reliable: true))
        runtime.stop(.changed)
        runtime.begin()
        let sample = try #require(runtime.intake(from: .plugin))
        let current = try #require(runtime.sample(sample, value: 120, measured: Date()))
        #expect(!runtime.request(prior))
        #expect(runtime.request(current))
        try #require(runtime.confirm(current, endpoint: .simulator, synchronized: Date(), reliable: true))
        let before = runtime.status
        runtime.advance(prior)
        #expect(runtime.status == before && before.phase == .awaitingLoop && before.ticks == 0)
        runtime.advance(current)
        #expect(runtime.status.phase == .running && runtime.status.ticks == 1)
    }

    @Test("Independent local timing tests cannot consume one another's tokens") func separate() throws {
        let a = Runtime()
        let b = Runtime()
        a.begin()
        b.begin()
        let first = try #require(a.intake(from: .plugin))
        let other = try #require(b.intake(from: .plugin))
        #expect(a.sample(other, value: 101, measured: Date()) == nil)
        let left = try #require(a.sample(first, value: 100, measured: Date()))
        let right = try #require(b.sample(other, value: 100, measured: Date()))
        #expect(left != right && !a.request(right) && !b.request(left))
        try #require(a.request(left))
        try #require(a.confirm(left, endpoint: .device, synchronized: Date(), reliable: true))
        a.advance(right)
        #expect(a.status.phase == .awaitingLoop && a.status.ticks == 0)
        a.advance(left)
        #expect(a.status.ticks == 1 && b.status.ticks == 0)
    }

    @Test("One of a hundred queue claimants wins with the right ticket") func claim() async throws {
        let runtime = Runtime()
        runtime.begin()
        let input = try #require(runtime.intake(from: .plugin))
        let ticket = try #require(runtime.sample(input, value: 130, measured: Date()))
        let accepted = await withTaskGroup(of: Bool.self, returning: Int.self) { group in
            for _ in 0 ..< 100 {
                group.addTask { runtime.request(ticket) }
            }
            var count = 0
            for await winner in group where winner { count += 1 }
            return count
        }
        #expect(accepted == 1 && runtime.awaiting(ticket))
    }

    @Test("Previous tick within the same connection cannot acknowledge the next APS cycle") func withinSession() throws {
        var link = Link()
        let start = Date(timeIntervalSince1970: 1_767_220_000)
        link.begin(at: start)
        let input = try #require(link.intake(from: .plugin))
        let measured = start.addingTimeInterval(1)
        let received = link.receive(input, value: 125, measured: measured, now: measured)
        try #require(received)
        let firstRequest = link.request(at: measured)
        let first = try #require(firstRequest)
        link.confirm(first, endpoint: .simulator, synchronized: measured, reliable: true, now: measured)
        link.advance(first, at: measured)
        let secondTime = measured.addingTimeInterval(300)
        let secondAccepted = link.receive(input, value: 127, measured: secondTime, now: secondTime)
        try #require(secondAccepted)
        let secondRequest = link.request(at: secondTime)
        let second = try #require(secondRequest)
        link.confirm(second, endpoint: .simulator, synchronized: secondTime, reliable: true, now: secondTime)
        let before = link.status
        link.advance(first, at: secondTime)
        #expect(link.status == before && before.phase == .awaitingLoop && before.ticks == 1)
        link.advance(second, at: secondTime)
        #expect(link.status.ticks == 2)
    }
}
