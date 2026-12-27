import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Additional sensor callbacks within a pending slot") struct BenchInflightTests {
    typealias Link = TrioAdapt.BenchLink
    let zero = Date(timeIntervalSince1970: 1_767_220_000)

    private func at(_ seconds: Int) -> Date { zero.addingTimeInterval(Double(seconds)) }

    private func first() throws -> (Link, Link.Intake) {
        var link = Link()
        link.begin(at: zero)
        let token = try #require(link.intake(from: .plugin))
        try #require(link.receive(token, value: 103, measured: zero, now: zero) == true)
        let pending = link.request(at: zero)
        let receipt = try #require(pending)
        link.confirm(receipt, endpoint: .device, synchronized: zero, reliable: true, now: zero)
        link.advance(receipt, at: zero)
        try #require(link.status.ticks == 1)
        return (link, token)
    }

    @Test("An eligible additional callback cannot replace an occupied slot or renew either timer") func occupiedSlot() throws {
        let (initial, sensor) = try first()
        var checks = 0
        // At opposite jitter limits the closest two eligible timestamps are 210 s apart.
        // After 120 s the first reading is necessarily too old for an APS callback.
        for time in [255, 300, 345] {
            for elapsed in 1 ... 120 {
                for stage in [Link.Window.Stage.queue, .reply, .aps] {
                    var link = initial
                    let admitted = at(time + elapsed / 2)
                    let now = at(time + elapsed)
                    try #require(link.receive(sensor, value: 107, measured: at(time), now: admitted) == true)
                    let probe = try #require(link.invitation)
                    if stage != .queue { try #require(link.request(at: admitted) == probe) }
                    if stage == .aps {
                        link.confirm(probe, endpoint: .device, synchronized: admitted, reliable: true, now: admitted)
                    }
                    let pending = link.expire(at: now)
                    let before = try #require(pending)
                    try #require(before.stage == stage)
                    try #require(link.receive(sensor, value: 109, measured: now, now: now) == false)
                    try #require(link.expire(at: now) == before)
                    try #require(link.status.ignored == 1 && link.status.ticks == 1)
                    if stage == .queue { try #require(link.request(at: now) == probe) }
                    try #require(link.invitation == nil)
                    if stage != .aps {
                        try #require(link.awaiting(probe))
                        link.confirm(probe, endpoint: .device, synchronized: now, reliable: true, now: now)
                    }
                    link.advance(probe, at: now)
                    try #require(link.status.phase == .running && link.status.ticks == 2)
                    try #require(link.status.latency == Double(elapsed - elapsed / 2))
                    try #require(link.status.syncOffset == Double(stage == .aps ? elapsed / 2 : elapsed))
                    try #require(link.receive(sensor, value: 113, measured: at(555), now: at(555)) == true)
                    checks += 1
                }
            }
        }
        #expect(checks == 1080)
    }

    @Test("Readiness, source, value and time are still checked while waiting") func invalidExtras() throws {
        let (initial, token) = try first()
        for fault in [Link.Fault.changed, .sensor, .clock, .expired] {
            var link = initial
            try #require(link.receive(token, value: 107, measured: at(300), now: at(330)) == true)
            let pending = link.request(at: at(331))
            let ticket = try #require(pending)
            let other = try #require(link.intake(from: .simulator))
            let timestamp = fault == .clock ? 362 : 360
            let receipt = fault == .expired ? 391 : 361
            let admitted = link.receive(
                fault == .changed ? other : token, value: fault == .sensor ? 401 : 107,
                measured: at(timestamp), now: at(receipt)
            )
            #expect(!admitted)
            #expect(link.status.fault == fault && link.status.ignored == 0)
            #expect(!link.awaiting(ticket))
            #expect(link.status.ticks == 1)
        }

        var link = initial
        try #require(link.receive(token, value: 107, measured: at(300), now: at(330)) == true)
        #expect(link.receive(token, value: 107, measured: at(360), now: at(361), readiness: .signalLoss) == false)
        #expect(link.status.fault == .sensor && link.status.ignored == 0)
    }

    @Test("A fresh extra reading cannot hide the earlier measurement age limit") func shorterSensorDeadline() throws {
        let (initial, token) = try first()
        var link = initial
        try #require(link.receive(token, value: 112, measured: at(300), now: at(401)) == true)
        let pending = link.request(at: at(402))
        let probe = try #require(pending)
        link.confirm(probe, endpoint: .device, synchronized: at(403), reliable: true, now: at(403))
        #expect(link.receive(token, value: 111, measured: at(419), now: at(420)) == false)
        #expect(link.status.ignored == 1)
        #expect(link.expire(at: at(420))?.remaining == 0)
        link.advance(probe, at: at(421))
        #expect(link.status.fault == .expired)
        #expect(link.status.expiredWindow?.stage == .aps)
        #expect(link.status.ticks == 1)
    }
}
