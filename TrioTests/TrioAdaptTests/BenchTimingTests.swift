import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Bench latency accounting") struct BenchTimingTests {
    typealias Link = TrioAdapt.BenchLink
    typealias Timing = TrioAdapt.BenchTiming
    let zero = Date(timeIntervalSince1970: 1_767_220_000)

    private func at(_ seconds: TimeInterval) -> Date { zero.addingTimeInterval(seconds) }

    private func parts(
        _ measured: Double, _ intake: Double, _ start: Double, _ finish: Double, _ aps: Double
    ) -> Timing.Intervals? {
        Timing.Intervals(
            measured: at(measured),
            admitted: at(intake),
            claimed: at(start),
            confirmed: at(finish),
            advanced: at(aps),
            maximumAge: 120,
            responseTimeout: 60
        )
    }

    @Test("All whole-second admission and processing delays use the tighter deadline")  func bounds() {
        var checked = 0
        for age in 0 ... 120 {
            for delay in 0 ... 60 {
                let t = Double(age)
                let end = Double(age + delay)
                let stamp = parts(0, t, t, end, end)
                if end > 120 {
                    if stamp != nil { Issue.record("Accepted an expired sensor tick") }
                } else {
                    let limit: Timing.Limit = age < 60 ? .callback : age == 60 ? .both : .sensor
                    if stamp?.limiting != limit || stamp?.remaining != min(120 - end, 60 - Double(delay)) {
                        Issue.record("Incorrect deadline at age \(age), delay \(delay)")
                    }
                }
                checked += 1
            }
        }
        #expect(checked == 7381)
        #expect(parts(0, 0, 0, 60, 60.001) == nil)
        #expect(parts(0, 110, 110, 119, 120.001) == nil)
    }

    @Test("The three stages add to internal latency. Intake age is counted separately.")  func stages() throws {
        let stamp = try #require(parts(0, 27, 30, 43.25, 55.5))
        #expect(stamp.atAdmission == 27)
        #expect(stamp.untilClaim == 3)
        #expect(stamp.untilReply == 13.25)
        #expect(stamp.untilAPS == 12.25)
        #expect(stamp.elapsed == 28.5 && stamp.remaining == 31.5)
        #expect(stamp.untilClaim + stamp.untilReply + stamp.untilAPS == stamp.elapsed)
        #expect(parts(0, 10, 9.5, 11, 12) == nil)
        #expect(parts(0, 10, 11, 10, 12) == nil)
        #expect(parts(0, 10, 11, 13, 12) == nil)
        #expect(parts(5, 4, 5, 6, 6) == nil)
        #expect(parts(.nan, 1, 1, 1, 1) == nil)
        #expect(parts(0, 1, 1, 1, .infinity) == nil)
    }

    private func tick(_ link: inout Link, _ start: Double, age: Double, delay: Double) throws {
        let token = try #require(link.intake(from: .simulator))
        let a = start + age
        let admitted = link.receive(token, value: 105, measured: at(start), now: at(a))
        try #require(admitted)
        let request = link.request(at: at(a + delay / 4))
        let probe = try #require(request)
        link.confirm(probe, endpoint: .simulator, synchronized: at(a + delay / 2), reliable: true, now: at(a + delay / 2))
        link.advance(probe, at: at(a + delay))
        link.advance(probe, at: at(a + delay))
    }

    @Test("The last and tightest complete intervals survive a later fault and clear on reset")  func progress() throws {
        var link = Link()
        link.begin(at: at(0))
        #expect(link.status.timing.latest == nil && link.status.timing.tightest == nil)
        try tick(&link, 0, age: 12, delay: 32)
        #expect(link.status.timing.latest?.intervals == parts(0, 12, 20, 28, 44))
        #expect(link.status.latency == 32)
        try tick(&link, 300, age: 100, delay: 20)
        let second = try #require(link.status.timing.latest)
        #expect(second.intervals.remaining == 0 && second.intervals.limiting == .sensor)
        #expect(second.number == 2 && link.status.timing.tightest == second)
        try tick(&link, 600, age: 0, delay: 60)
        #expect(link.status.timing.tightest == second)
        #expect(link.status.timing.latest?.number == 3)
        #expect(link.status.timing.latest?.intervals.limiting == .callback)
        try tick(&link, 900, age: 15, delay: 4)
        #expect(link.status.timing.tightest == second)
        #expect(link.status.timing.latest?.number == 4 && link.status.ticks == 4)
        let previous = link.status.timing
        try tick(&link, 1200, age: 112, delay: 10)
        #expect(link.status.fault == .expired)
        #expect(link.status.timing == previous && link.status.ticks == 4)
        link.begin(at: at(1500))
        #expect(link.status.timing == Timing())
        try tick(&link, 1500, age: 60, delay: 0)
        #expect(link.status.timing.tightest?.number == 1)
        #expect(link.status.timing.tightest?.intervals.limiting == .both)
        link.stop()
        #expect(link.status.timing == Timing())
    }
}
