import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Sealed selection and diagnostic observer")
struct ForecastDiagnosticTests {
    typealias TA = TrioAdapt
    typealias Sink = TA.ForecastDiagnostic

    @Test("The selected coefficients are identical to the indexed design")
    func selection() throws {
        let options = TA.ForecastOptions.selected
        #expect(options == (try TA.ForecastSearch.candidate(477)))
        #expect(options != TA.ForecastOptions())
    }

    @Test("Diagnostic observation cannot change any glucose value, decision or receipt")
    func observer() throws {
        let trial = try TA.ForecastTrial(number: 202, seed: 9101, scenario: .pulseDown, policy: .fixed)
        let controller = TA.PredictiveController(experiment: .combined, options: .selected)
        let sink = Sink()
        let baseline = try trial.world().run(controller)
        let inspected = try trial.world().run(Sink.Monitored(policy: controller, sink: sink))
        #expect(zip(baseline, inspected).allSatisfy {
            $0.receipt == $1.receipt && $0.decision == $1.decision && $0.sensor == $1.sensor && $0.plasma == $1.plasma
        })
        let rows = try sink.result()
        #expect(rows.map(\.minutes) == [30, 60, 90, 120, 150, 180, 210])
        #expect(rows.allSatisfy { (1 ... 288).contains($0.observations) })
        #expect(rows.first!.observations > rows.last!.observations)
    }

    @Test("Only matured labels after the two-day run-in enter the denominator")
    func counting() throws {
        let sink = Sink()
        for i in 0 ..< TA.length {
            let count = (i + 1) / 6
            let row = Sink.Audit(
                observations: count, baselineAbsolute: Double(count) * 2, adjustedAbsolute: Double(count),
                baselineOver20: 0, adjustedOver20: 0
            )
            try sink.record(Array(repeating: row, count: 7))
        }
        let rows = try sink.result()
        #expect(rows.allSatisfy { $0.observations == 288 && $0.adjustedAbsolute == 288 && $0.baselineAbsolute == 576 })
        #expect(throws: TA.Metabolism.Failure.self) { try sink.record([]) }
    }

    @Test("Missing, reset and partial records fail closed")
    func invalid() throws {
        let sink = Sink()
        #expect(throws: TA.Metabolism.Failure.self) { try sink.result() }
        #expect(throws: TA.Metabolism.Failure.self) { try sink.record([]) }
        try sink.record(Array(repeating: Sink.Audit(observations: 1), count: 7))
        #expect(throws: TA.Metabolism.Failure.self) { try sink.record(Array(repeating: Sink.Audit(), count: 7)) }
    }
}
