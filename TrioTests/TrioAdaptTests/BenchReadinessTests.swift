import Testing
@testable import Trio

@Suite("TrioAdapt · Local device readiness") struct BenchReadinessTests {
    typealias State = TrioAdapt.BenchReadiness

    @Test("All 128 combinations require each independent connection and status flag") func matrix() {
        var usableSensors = 0
        var usablePumps = 0
        var pairs = 0
        for code in 0 ..< 128 {
            func flag(_ bit: Int) -> Bool { (code & (1 << bit)) != 0 }
            let connection = State(onboarded: flag(0), signalLoss: flag(1), inoperable: flag(2))
            let sensor = connection.sensorStatus(valid: flag(3), warming: flag(4), inoperable: flag(5))
            let pump = connection.pumpStatus(stable: flag(6))
            #expect((sensor == .ready) == ((code & 63) == 9))
            #expect((pump == .ready) == ((code & 71) == 65))
            if sensor == .ready { usableSensors += 1 }
            if pump == .ready { usablePumps += 1 }
            if sensor == .ready, pump == .ready { pairs += 1 }
        }
        #expect(usableSensors == 2 && usablePumps == 8 && pairs == 1)
    }

    @Test("An otherwise ideal measurement never overrides a failed connection") func precedence() {
        let failures: [State] = [.missing, .external, .incomplete, .unavailable, .signalLoss, .noSession, .warming, .unstable]
        for failure in failures {
            #expect(failure.sensorStatus(valid: true, warming: false, inoperable: false) == failure)
            #expect(failure.pumpStatus(stable: true) == failure)
        }
        #expect(State(onboarded: true, signalLoss: true, inoperable: false) == .signalLoss)
        #expect(State.ready.sensorStatus(valid: false, warming: true, inoperable: false) == .warming)
        #expect(State.ready.sensorStatus(valid: false, warming: false, inoperable: false) == .noSession)
        #expect(State.ready.sensorStatus(valid: true, warming: false, inoperable: true) == .unavailable)
    }
}
