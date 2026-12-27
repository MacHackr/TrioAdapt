import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Local CGM batch selection") struct BenchReadingTests {
    typealias Link = TrioAdapt.BenchLink
    typealias Reading = TrioAdapt.BenchReading
    let zero = Date(timeIntervalSince1970: 1_767_220_000)

    struct Input {
        let when: Date
        let value: Int?
    }

    private func at(_ seconds: Int) -> Date { zero.addingTimeInterval(Double(seconds)) }

    private func latest(_ batch: [Input], after: Int = 0) -> Reading? {
        Reading(batch, after: at(after), time: \.when, glucose: \.value)
    }

    @Test("Only a new sensor sample can be selected. Repeated inputs are order independent") func latestInput() throws {
        let old = Input(when: at(-3), value: 119)
        let synced = Input(when: at(0), value: 108)
        let calibration = Input(when: at(4), value: nil)
        #expect(latest([]) == nil)
        #expect(latest([old, synced, calibration]) == nil)
        let fresh = Input(when: at(1), value: 105)
        let last = Input(when: at(3), value: 115)
        let ordered = [old, synced, fresh, last, calibration]
        let newest = try #require(latest(ordered))
        #expect(newest.measured == last.when && newest.value == last.value)
        #expect(latest(Array(ordered.reversed())) == newest)
        #expect(latest([last, last, old, fresh, last]) == newest)
        #expect(latest(ordered, after: 3) == nil)
    }

    @Test("Ambiguous, missing, invalid and future data cannot trigger a fallback to an older sample") func conflicts() throws {
        let first = Input(when: at(1), value: 100)
        let a = Input(when: at(2), value: 115)
        let b = Input(when: at(2), value: 114)
        let clear = Input(when: at(3), value: 111)
        #expect(latest([a, b, clear]) == latest([clear]))
        #expect(latest([clear, b, a]) == latest([clear]))
        for conflicting in [[first, a, b], [a, b, first, a], [b, a, b, first]] {
            let item = try #require(latest(conflicting))
            #expect(item.measured == a.when && item.value == nil)
        }
        let corrupt = Input(when: Date(timeIntervalSince1970: .nan), value: 114)
        let outside = Input(when: at(2), value: 38)
        for (samples, fault) in [
            ([first, a, b], Link.Fault.sensor),
            ([first, outside], .sensor),
            ([first, corrupt, a], .clock),
            ([first, clear], .clock)
        ] {
            let item = try #require(latest(samples))
            var link = Link()
            link.begin(at: zero)
            let token = try #require(link.intake(from: .plugin))
            #expect(link.receive(token, value: item.value, measured: item.measured, now: at(2)) == false)
            #expect(link.invitation == nil && link.status.fault == fault)
        }
    }

    @Test("A one-minute stream reaches the five-minute grid despite the independent 210-second history filter") func minuteStream() throws {
        // For each initial offset, reproduce the strict > 210 s separation in Trio storage.
        // The separate host test uses the real BaseGlucoseStorage implementation.
        for phase in 0 ..< 4 {
            var link = Link()
            link.begin(at: zero)
            let token = try #require(link.intake(from: .plugin))
            var synced = -240 + phase * 60
            var stored: [Int] = []
            var tickets: [Int] = []
            for minute in 0 ... 60 {
                let t = minute * 60
                let sample = Input(when: at(t), value: 107)
                let batch = [sample, Input(when: at(t - 240), value: 96), Input(when: at(t + 1), value: nil)]
                let previous = synced
                if t - synced > 210 {
                    synced = t
                    stored.append(minute)
                }
                let item = try #require(latest(batch, after: previous))
                let now = at(t + 1)
                if link.receive(token, value: item.value, measured: item.measured, now: now) {
                    let pending = link.request(at: now)
                    let ticket = try #require(pending)
                    tickets.append(minute)
                    link.confirm(ticket, endpoint: .device, synchronized: now, reliable: true, now: now)
                    link.advance(ticket, at: now)
                }
            }
            #expect(stored == Array(stride(from: phase, through: 60, by: 4)))
            #expect(tickets == Array(stride(from: 0, through: 60, by: 5)))
            #expect(link.status.ticks == 13 && link.status.ignored == 48)
            #expect(link.status.phase == .running && link.status.fault == nil)
        }
    }

    @Test("A storage callback carrying a conflict is still scoped to the original session") func staleConflict() throws {
        let runtime = TrioAdapt.BenchRuntime()
        runtime.begin()
        let old = try #require(runtime.intake(from: .plugin))
        runtime.begin()
        let now = Date()
        #expect(runtime.sample(old, value: nil, measured: now) == nil)
        #expect(runtime.status.phase == .sensor && runtime.status.fault == nil)
        let current = try #require(runtime.intake(from: .plugin))
        #expect(runtime.sample(current, value: nil, measured: now) == nil)
        #expect(runtime.status.fault == .sensor)
    }
}
