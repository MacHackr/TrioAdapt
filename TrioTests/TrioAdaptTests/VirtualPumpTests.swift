import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Virtual pump")
struct VirtualPumpTests {
    typealias TA = TrioAdapt
    let profile = TA.BenchProfile(TA.VirtualAdult.all[0])

    @Test("Retains a rate until expiration, but never repeats the bolus")
    func expiry() throws {
        var pump = TA.VirtualPump()
        let high = TA.BenchDecision(temporary: .init(hourly: 1.75, minutes: 30), micro: 0.1, state: .reference)
        let result = try pump.accept(high, profile: profile, meal: 2)
        #expect(pump.active?.minutes == 25)
        #expect(abs(result.total - (1.75 / 12 + 2.1)) < 1E-9)
        let hold = TA.BenchDecision(state: .waiting)
        for _ in 0 ..< 5 {
            let next = try pump.accept(hold, profile: profile, meal: 0)
            #expect(next == TA.Receipt(hourly: 1.75, micro: 0, meal: 0))
        }
        #expect(pump.active == nil)
        #expect(try pump.accept(hold, profile: profile, meal: 0).hourly == profile.hourly)
    }

    @Test("Zero rate and cancellation are distinct")
    func cancel() throws {
        var pump = TA.VirtualPump()
        let zero = TA.BenchDecision(temporary: .init(hourly: 0, minutes: 60), state: .guarded)
        let cancel = TA.BenchDecision(temporary: .init(hourly: 0, minutes: 0), state: .reference)
        #expect(try pump.accept(zero, profile: profile, meal: 0).total == 0)
        #expect(pump.active?.minutes == 55)
        #expect(try pump.accept(cancel, profile: profile, meal: 0).hourly == profile.hourly)
        #expect(pump.active == nil)
    }

    @Test("Reject invalid, off-grid and nonfinite actions atomically")
    func invalid() throws {
        var pump = TA.VirtualPump()
        let zero = TA.BenchDecision(temporary: .init(hourly: 0, minutes: 30), state: .guarded)
        let accepted = try pump.accept(zero, profile: profile, meal: 0)
        for rate in [-0.05, 0.041, 4.05, Double.nan, Double.infinity] {
            let bad = TA.BenchDecision(temporary: .init(hourly: rate, minutes: 30), state: .reference)
            #expect(throws: TA.VirtualPump.Failure.unsupportedCommand) {
                try pump.accept(bad, profile: profile, meal: 0)
            }
        }
        for micro in [-1, 0.031, 3.05, Double.nan, Double.infinity] {
            #expect(throws: TA.VirtualPump.Failure.unsupportedCommand) {
                try pump.accept(.init(micro: micro, state: .reference), profile: profile, meal: 0)
            }
        }
        #expect(pump.active?.minutes == 25)
        #expect(pump.receipt == accepted)
    }
}
