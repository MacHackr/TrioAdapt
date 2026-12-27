import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Isolated device timing") struct BenchLinkTests {
    typealias Link = TrioAdapt.BenchLink
    let zero = Date(timeIntervalSince1970: 1_767_220_000)

    func at(_ seconds: Double) -> Date { zero.addingTimeInterval(seconds) }

    func staged(_ link: inout Link, offset: Double, value: Int = 110) throws -> Link.Probe {
        let token = try #require(link.intake(from: .simulator))
        link.receive(token, value: value, measured: at(offset), now: at(offset + 1))
        let request = link.request(at: at(offset + 1))
        return try #require(request)
    }

    @Test("A full callback sequence admits exactly one virtual step")  func sequence() throws {
        var link = Link()
        #expect(link.intake(from: .plugin) == nil)
        #expect(link.request(at: zero) == nil)
        link.begin(at: zero)
        for step in 0 ..< 580 {
            let time = Double(step) * 300 + Double(step % 20)
            let ticket = try staged(&link, offset: time, value: 110 + step % 7)
            link.advance(ticket, at: at(time + 2))
            #expect(link.status.ticks == step)
            #expect(link.request(at: at(time + 2)) == nil)
            link.confirm(ticket, endpoint: .device, synchronized: at(time + 2), reliable: true, now: at(time + 3))
            link.advance(ticket, at: at(time + 4))
            link.confirm(ticket, endpoint: .simulator, synchronized: nil, reliable: false, now: at(time + 5))
            link.advance(ticket, at: at(time + 5))
            #expect(link.status.phase == .running)
            #expect(link.status.ticks == step + 1)
            #expect(link.status.pump == .device)
            #expect(link.status.latency == 3)
        }
        #expect(link.status.waiting == 2)
        link.stop()
        #expect(link.status == Link.Status())
    }

    @Test("Stale callbacks and replays cannot cross restarts")  func restart() throws {
        var link = Link()
        link.begin(at: zero)
        let oldIntake = try #require(link.intake(from: .plugin))
        let oldRequest = try staged(&link, offset: 10)
        link.stop(.interrupted)
        link.begin(at: at(20))
        link.receive(oldIntake, value: 123, measured: at(22), now: at(22))
        #expect(link.status.phase == .sensor)
        let request = try staged(&link, offset: 30)
        link.confirm(oldRequest, endpoint: .device, synchronized: at(32), reliable: true, now: at(32))
        link.advance(request, at: at(33))
        #expect(link.status.ticks == 0)
        link.confirm(request, endpoint: .simulator, synchronized: at(33), reliable: true, now: at(34))
        link.advance(request, at: at(35))
        #expect(link.status.ticks == 1)
        #expect(link.status.waiting == 1)
        let fresh = try #require(link.intake(from: .simulator))
        for t in [10.0, 30, 90, 150, 210, 270] {
            link.receive(fresh, value: 123, measured: at(t), now: at(max(t, 35)))
        }
        #expect(link.status.ignored == 6)
        #expect(link.status.ticks == 1)
        #expect(link.request(at: at(270)) == nil)
    }

    @Test("Missing, old, uncertain or future pump responses invalidate the entire session")  func untrustedPump() throws {
        let cases: [(Double?, Bool, Link.Confirmation)] = [
            (nil, true, .missing), (9, true, .cached), (13, true, .future),
            (11, false, .uncertain), (-290, true, .tooOld), (.nan, true, .invalid)
        ]
        for (sync, valid, result) in cases {
            var link = Link()
            link.begin(at: zero)
            let ticket = try staged(&link, offset: 10)
            link.confirm(ticket, endpoint: .device, synchronized: sync.map(at), reliable: valid, now: at(12))
            link.advance(ticket, at: at(14))
            #expect(link.status.fault == .pump)
            #expect(link.status.confirmation == result)
            #expect(link.intake(from: .plugin) == nil)
            #expect(link.status.ticks == 0)
        }
    }

    @Test("A six-minute driver cache cannot stand in for the second five-minute measurement")  func cachedReport() throws {
        var link = Link()
        link.begin(at: zero)
        let first = try staged(&link, offset: 0)
        link.confirm(first, endpoint: .device, synchronized: at(1), reliable: true, now: at(2))
        link.advance(first, at: at(2))
        #expect(link.status.confirmation == .current)
        #expect(link.status.syncOffset == 1)
        let second = try staged(&link, offset: 300)
        #expect(link.status.confirmation == nil)
        #expect(link.status.syncOffset == nil)
        link.confirm(second, endpoint: .device, synchronized: at(1), reliable: true, now: at(302))
        link.advance(second, at: at(303))
        #expect(link.status.ticks == 1)
        #expect(link.status.confirmation == .repeated)
        #expect(link.status.syncOffset == -299)
        #expect(link.status.fault == .pump)
        link.begin(at: at(305))
        #expect(link.status.confirmation == nil)
        #expect(link.status.syncOffset == nil)
    }

    @Test("A one-minute signal with small jitter yields only five-minute steps")  func fastSensor() throws {
        var link = Link()
        link.begin(at: zero)
        let sensor = try #require(link.intake(from: .plugin))
        for minute in 0 ..< 1440 {
            let time = Double(minute * 60 + (minute % 7))
            link.receive(sensor, value: 110, measured: at(time), now: at(time + 1))
            if minute.isMultiple(of: 5) {
                let request = link.request(at: at(time + 1))
                let ticket = try #require(request)
                link.confirm(ticket, endpoint: .device, synchronized: at(time + 2), reliable: true, now: at(time + 3))
                link.advance(ticket, at: at(time + 4))
            } else {
                #expect(link.request(at: at(time + 2)) == nil)
            }
        }
        #expect(link.status.ticks == 288)
        #expect(link.status.ignored == 1152)
        #expect(link.status.phase == .running)
    }

    @Test("A time jump, bad sample, missing refresh or changed driver disarms the session")  func invalidation() throws {
        var link = Link()
        for (time, value, fault) in [(5.0, 100, Link.Fault.clock), (0, 500, .sensor), (0, 1, .sensor)] {
            link.begin(at: zero)
            let ticket = try #require(link.intake(from: .simulator))
            link.receive(ticket, value: value, measured: at(time), now: zero)
            #expect(link.status.fault == fault)
        }
        link.begin(at: zero)
        _ = try staged(&link, offset: 0)
        link.expire(at: at(62))
        #expect(link.status.fault == .expired)
        link.begin(at: zero)
        _ = try staged(&link, offset: 1)
        link.expire(at: zero)
        #expect(link.status.fault == .clock)
        link.begin(at: zero)
        _ = try staged(&link, offset: 0)
        let newSource = try #require(link.intake(from: .plugin))
        link.receive(newSource, value: 120, measured: at(2), now: at(2))
        #expect(link.status.fault == .changed)
        link.begin(at: zero)
        link.expire(at: at(466))
        #expect(link.status.fault == .expired)
    }

    @Test("Clock skew is bounded from the session origin, including positive time jumps")  func clocks() {
        let start = ContinuousClock.now
        let origin = TrioAdapt.BenchRuntime.Timebase(wall: zero, steady: start)
        #expect(origin.consistent(wall: at(0), steady: start))
        #expect(origin.consistent(wall: at(300), steady: start + .seconds(298)))
        #expect(origin.consistent(wall: at(300), steady: start + .seconds(302)))
        #expect(!origin.consistent(wall: at(300.01), steady: start + .seconds(298)))
        #expect(!origin.consistent(wall: at(300), steady: start + .seconds(2)))
        #expect(!origin.consistent(wall: at(300), steady: start + .seconds(302.25)))
        #expect(!origin.consistent(wall: at(-0.2), steady: start))
        #expect(!origin.consistent(wall: at(0), steady: start - .seconds(1)))
        #expect(!origin.consistent(wall: at(.nan), steady: start))
    }

    @Test("Concurrent retries can consume a token only once")  func concurrent() throws {
        let runtime = TrioAdapt.BenchRuntime()
        runtime.begin()
        let input = try #require(runtime.intake(from: .plugin))
        let request = try #require(runtime.sample(input, value: 120, measured: Date()))
        try #require(runtime.request(request))
        DispatchQueue.concurrentPerform(iterations: 100) { _ in
            runtime.confirm(request, endpoint: .device, synchronized: Date(), reliable: true)
            runtime.advance(request)
        }
        #expect(runtime.status.ticks == 1)
        runtime.stop(.changed)
        #expect(!runtime.status.active)
        runtime.begin()
        #expect(runtime.sample(input, value: 130, measured: Date()) == nil)
        #expect(!runtime.request(request))
        #expect(runtime.status.ticks == 0)
    }
}
