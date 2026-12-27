import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Pending telemetry and inclusive deadlines") struct BenchWindowTests {
    typealias Link = TrioAdapt.BenchLink
    typealias Window = Link.Window
    let zero = Date(timeIntervalSince1970: 1_767_220_000)

    func at(_ seconds: Double) -> Date { zero.addingTimeInterval(seconds) }

    @Test("The first and later silence windows differ. Neither can be extended by reading it.")  func silence() throws {
        var link = Link()
        #expect(link.snapshot(at: zero).window == nil)
        link.begin(at: zero)
        #expect(link.snapshot(at: zero).window == Window(stage: .firstSensor, remaining: 465, limiting: nil))
        var absent = link
        #expect(absent.snapshot(at: at(465)).window?.remaining == 0)
        let late = absent.snapshot(at: at(465.125))
        #expect(late.window == nil && late.status.fault == .expired)
        #expect(late.status.expiredWindow == Window(stage: .firstSensor, remaining: -0.125, limiting: nil))
        #expect(absent.snapshot(at: at(999)) == late)
        absent.begin(at: at(1000))
        #expect(absent.status.expiredWindow == nil)
        absent.stop()
        #expect(absent.snapshot(at: at(1001)) == Link.Snapshot(status: Link.Status(), window: nil))

        for t in [10.0, 265.0] {
            let time = at(t)
            let token = try #require(link.intake(from: .simulator))
            link.receive(token, value: 110, measured: time, now: time)
            let invitation = link.request(at: time)
            let probe = try #require(invitation)
            link.confirm(probe, endpoint: .simulator, synchronized: time, reliable: true, now: time)
            link.advance(probe, at: time)
        }
        let next = link.snapshot(at: at(270))
        #expect(next.window == Window(stage: .nextSensor, remaining: 505, limiting: nil))
        #expect(link.snapshot(at: at(775)).window?.remaining == 0)
        #expect(link.snapshot(at: at(776)).status.expiredWindow == Window(stage: .nextSensor, remaining: -1, limiting: nil))
    }

    @Test("Every permitted whole-second admission and delay has one balance from queue to APS")  func allBalances() throws {
        var count = 0
        for age in 0 ... 120 {
            var link = Link()
            link.begin(at: zero)
            let intake = try #require(link.intake(from: .plugin))
            let admitted = at(Double(age))
            link.receive(intake, value: 107, measured: zero, now: admitted)
            let limit: TrioAdapt.BenchTiming.Limit = age == 60 ? .both : (age > 60 ? .sensor : .callback)
            let maximum = min(60, 120 - age)
            for delay in 0 ... maximum {
                var copy = link
                let t = at(Double(age + delay))
                let reserve = Double(maximum - delay)
                let queued = copy.snapshot(at: t)
                let ticket = copy.request(at: t)
                guard let ticket else { Issue.record("Missing invitation")
                    return }
                let pending = copy.snapshot(at: t)
                copy.confirm(ticket, endpoint: .device, synchronized: t, reliable: true, now: t)
                let confirmed = copy.snapshot(at: t)
                copy.advance(ticket, at: t)
                guard queued.window == Window(stage: .queue, remaining: reserve, limiting: limit),
                      pending.window == Window(stage: .reply, remaining: reserve, limiting: limit),
                      confirmed.window == Window(stage: .aps, remaining: reserve, limiting: limit),
                      copy.status.timing.latest?.intervals.remaining == reserve,
                      copy.status.timing.latest?.intervals.limiting == limit,
                      copy.snapshot(at: t).window?.stage == .nextSensor
                else { Issue.record("Inconsistent reserve for \(age) and \(delay)")
                    return }
                count += 1
            }
        }
        #expect(count == 5551)
    }

    @Test("An interrupted attempt preserves the exact stage and first missed window without recording a tick")  func overdue() throws {
        for age in [0.0, 60, 100, 120] {
            let end = min(age + 60, 120)
            let limiting: TrioAdapt.BenchTiming.Limit = age == 60 ? .both : (age > 60 ? .sensor : .callback)
            for stage: Window.Stage in [.queue, .reply, .aps] {
                var link = Link()
                link.begin(at: zero)
                let token = try #require(link.intake(from: .plugin))
                link.receive(token, value: 117, measured: zero, now: at(age))
                let ticket = try #require(link.invitation)
                if stage != .queue { _ = link.request(at: at(age)) }
                if stage == .aps {
                    link.confirm(ticket, endpoint: .device, synchronized: at(age), reliable: true, now: at(age))
                }
                #expect(link.snapshot(at: at(end)).window == Window(stage: stage, remaining: 0, limiting: limiting))
                let expired = link.snapshot(at: at(end + 0.125))
                #expect(expired.window == nil && expired.status.fault == .expired)
                #expect(expired.status.expiredWindow == Window(stage: stage, remaining: -0.125, limiting: limiting))
                link.advance(ticket, at: at(end + 1))
                #expect(link.snapshot(at: at(end + 2)) == expired)
                #expect(link.status.timing.latest == nil && link.status.ticks == 0)
            }
        }
    }

    @Test("A bad timestamp, an out-of-grid sample and a driver error are not timer expirations")  func otherStops() throws {
        var first = Link()
        first.begin(at: zero)
        let token = try #require(first.intake(from: .plugin))
        first.receive(token, value: 117, measured: zero, now: at(1))
        let request = first.request(at: at(2))
        let ticket = try #require(request)
        var invalid = first
        let reversed = invalid.snapshot(at: at(1))
        #expect(reversed.window == nil && reversed.status.expiredWindow == nil && reversed.status.fault == .clock)
        var missing = first
        missing.confirm(ticket, endpoint: .device, synchronized: nil, reliable: true, now: at(3))
        #expect(missing.snapshot(at: at(4)).status.expiredWindow == nil)
        #expect(missing.status.fault == .pump)
        first.confirm(ticket, endpoint: .device, synchronized: at(2), reliable: true, now: at(3))
        first.advance(ticket, at: at(3))
        first.receive(token, value: 118, measured: at(346), now: at(347))
        #expect(first.status.fault == .expired && first.status.expiredWindow == nil)
    }

    @Test("The synthetic walkthrough distinguishes missing signal, reply and loop")  func demos() {
        typealias Demo = TrioAdapt.BenchDiagnostic
        for (example, stage) in [(Demo.Example.timeout, Window.Stage.reply), (.aged, .aps), (.silent, .nextSensor)] {
            let result = Demo.exercise(example)
            #expect(result.passed && result.steps.last?.status.expiredWindow?.stage == stage)
            #expect(result.steps.contains { $0.window?.remaining == 0 && $0.window?.stage == stage })
            #expect(result.steps.allSatisfy { ($0.window != nil) == $0.status.active })
        }
    }
}
