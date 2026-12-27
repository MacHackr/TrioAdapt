import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Anchored telemetry deadlines") struct BenchDeadlineTests {
    typealias Link = TrioAdapt.BenchLink
    let zero = Date(timeIntervalSince1970: 1_767_220_000)

    func at(_ seconds: Double) -> Date { zero.addingTimeInterval(seconds) }

    func deliver(_ link: inout Link, time: Double, age: Double = 0, latency: Double = 0) throws {
        let now = at(time + age)
        let token = try #require(link.intake(from: .simulator))
        link.receive(token, value: 110, measured: at(time), now: now)
        let request = link.request(at: now)
        let probe = try #require(request)
        let sync = at(time + age + latency)
        link.confirm(probe, endpoint: .simulator, synchronized: sync, reliable: true, now: sync)
        link.advance(probe, at: sync)
    }

    @Test("An early second sample cannot expire a valid late third one") func earlyLate() throws {
        var link = Link()
        link.begin(at: zero)
        try deliver(&link, time: 0)
        try deliver(&link, time: 255)
        try deliver(&link, time: 645, age: 115, latency: 5)
        #expect(link.status.ticks == 3)
        #expect(link.status.latency == 5)
    }

    @Test("Waiting after a late sample cannot extend the anchored deadline") func lateSilence() throws {
        var link = Link()
        link.begin(at: zero)
        try deliver(&link, time: 0)
        try deliver(&link, time: 345)
        link.expire(at: at(765))
        #expect(link.status.phase == .running)
        link.expire(at: at(765.01))
        #expect(link.status.fault == .expired)
        #expect(!link.status.active)
    }

    @Test("The measurement age and response timeout are separate deadlines") func staleMeasurement() throws {
        var link = Link()
        link.begin(at: zero)
        let sensor = try #require(link.intake(from: .plugin))
        link.receive(sensor, value: 120, measured: zero, now: at(110))
        let request = link.request(at: at(111))
        let probe = try #require(request)
        link.confirm(probe, endpoint: .device, synchronized: at(112), reliable: true, now: at(113))
        link.expire(at: at(120))
        #expect(link.status.phase == .awaitingLoop)
        link.expire(at: at(120.01))
        #expect(link.status.fault == .expired)
        #expect(link.status.ticks == 0)
        link.advance(probe, at: at(121))
        #expect(link.status.ticks == 0)
    }

    @Test("Every pair of allowed whole-second offsets shares the same deadline for the next measurement") func grid() throws {
        var first = Link()
        first.begin(at: zero)
        try deliver(&first, time: 0)
        var total = 0
        for earlier in -45 ... 45 {
            var second = first
            try deliver(&second, time: Double(300 + earlier))
            for later in -45 ... 45 {
                var third = second
                try deliver(&third, time: Double(600 + later), age: 60, latency: 60)
                third.expire(at: at(1065))
                guard third.status.ticks == 3, third.status.phase == .running else {
                    Issue.record("Unexpected interruption at \(earlier), \(later)")
                    return
                }
                third.expire(at: at(1065.125))
                guard third.status.fault == .expired, third.status.ticks == 3 else {
                    Issue.record("Late expiration at \(earlier), \(later)")
                    return
                }
                total += 1
            }
        }
        #expect(total == 8281)
    }

    @Test("No current pump result can extend either deadline of a pending frame") func lateCallback() throws {
        for (age, delay) in [(0.0, 60.125), (100.0, 20.125), (120.0, 0.125)] {
            var link = Link()
            link.begin(at: zero)
            let sensor = try #require(link.intake(from: .simulator))
            link.receive(sensor, value: 110, measured: zero, now: at(age))
            let request = link.request(at: at(age))
            let probe = try #require(request)
            link.confirm(probe, endpoint: .device, synchronized: at(age + delay), reliable: true, now: at(age + delay))
            #expect(link.status.fault == .expired)
            link.advance(probe, at: at(age + delay))
            #expect(link.status.ticks == 0)
        }
    }
}
