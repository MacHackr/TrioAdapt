import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Virtual forecast search") struct BandControllerTests {
    typealias TA = TrioAdapt
    typealias Controller = TA.BandController
    typealias Bands = TA.ForecastBands

    private func sample(
        _ step: Int = 0, sensor: Int? = 165, previous: Bool = true, scale: Double = 1, seconds: Double = 0
    ) -> TA.Observation {
        let p = TA.BenchProfile(TA.VirtualAdult.all[0], scale: scale)
        return TA.Observation(
            time: TA.VirtualClock.baseline.addingTimeInterval(Double(step) * 300 + seconds),
            sensor: sensor, announcedGrams: 0, rescueGrams: 0, mealUnits: 0, profile: p, active: nil,
            previous: step > 0 && previous ? TA.Receipt(hourly: p.hourly, micro: 0, meal: 0) : nil
        )
    }

    private func bounds(_ l: Double, _ m: Double, _ u: Double, n: Int = 24) -> Bands.Pair {
        let item = Bands.Triplet(lower: l, middle: m, upper: u, support: n)
        return Bands.Pair(near: item, far: item)
    }

    private func proposal(_ state: TA.BenchDecision.State = .tracking) -> TA.BenchDecision {
        let rate = sample().profile.hourly
        return TA.BenchDecision(temporary: .init(hourly: rate, minutes: 30), factor: 1.02, state: state, uncertainty: 0.1)
    }

    @Test("Preserve every ineligible proposal byte for byte") func noChange() throws {
        let hot = bounds(200, 230, 270)
        let base = proposal()
        for state in [TA.BenchDecision.State.waiting, .guarded, .uncertain, .reference, .fallback] {
            let item = proposal(state)
            let result = try Controller.select(base: item, input: sample(), forecasts: hot, pending: 0)
            #expect(result.decision == item && result.outcome == .protected)
        }
        for item in [nil, TA.TemporaryRate(hourly: 0, minutes: 30), TA.TemporaryRate(hourly: 0, minutes: 0)] {
            var unset = base
            unset.temporary = item
            let result = try Controller.select(base: unset, input: sample(), forecasts: hot, pending: 0)
            #expect(result.decision == unset && result.outcome == .noProposal)
        }
        for (pair, outcome) in [
            (nil as Bands.Pair?, Controller.Outcome.noSignal),
            (bounds(130, 180, 218, n: 23), .shortHistory),
            (bounds(131, 130, 203), .unordered),
            (bounds(88, 125, 124), .unordered)
        ]
        {
            let result = try Controller.select(base: base, input: sample(), forecasts: pair, pending: 0)
            #expect(result.decision == base && result.outcome == outcome)
        }
    }

    @Test("Both directions and all increase restrictions") func directions() throws {
        let base = proposal(.adapting)
        let high = bounds(170, 210, 300)
        for (values, sensor, backlog, expected) in [
            (high, 115, 6.0, 1),
            (high, 114, 0, 0),
            (high, 160, 6.1, 0),
            (bounds(90, 198, 300), 165, 0, 0),
            (bounds(98, 114, 300), 165, 0, 0),
            (bounds(60, 85, 100), 108, 6.2, -1),
            (bounds(96, 125, 141), 141, 0, 0)
        ]
        {
            let result = try Controller.select(base: base, input: sample(sensor: sensor), forecasts: values, pending: backlog)
            guard case let .searched(delta, flags) = result.outcome else {
                Issue.record("Eligible proposals must be searched")
                continue
            }
            #expect(delta.signum() == expected)
            #expect(!flags.any || delta <= 0)
            var adjusted = result.decision
            adjusted.temporary = base.temporary
            #expect(adjusted == base)
            #expect(result.decision.temporary?.minutes == 30)
        }
    }

    @Test("The small impulse of either sign is the full delay-model difference") func response() throws {
        let p = TA.PredictiveParameters.selected
        let decay = exp(-5 / p.reversionMinutes)
        for shift in [-1.0, -0.5, 0.05, 0.2, 1.25] {
            var nominal = TA.DelayModel(hourly: 2), changed = nominal
            var delta = 0.0
            for i in 0 ..< 30 {
                let x = nominal.advance(units: 1.5 / 12, grams: 0)
                let y = changed.advance(units: (1.5 + (i < 6 ? shift : 0)) / 12, grams: 0)
                delta = decay * delta + y.insulin - x.insulin
                if i == 11 { #expect(abs(delta - shift * Controller.impulse.near) < 1E-12) }
            }
            #expect(abs(delta - shift * Controller.impulse.far) < 1E-12)
        }
    }

    @Test("No borrowing across gaps, edits, missing receipts or skipped clocks") func interruption() throws {
        var controller = Controller(.onlineBand)
        for i in 0 ..< 110 { _ = try controller.decide(sample(i, sensor: 130 + i % 7)) }
        let count = controller.choices.searched
        #expect(count > 0)
        for kind in 0 ... 3 {
            var copy = controller
            if kind > 1 {
                #expect(throws: Bands.Failure.invalid) {
                    _ = try copy.decide(sample(110, previous: kind == 2, seconds: kind == 2 ? 300 : 0))
                }
            } else {
                for j in 110 ..< 154 {
                    _ = try copy.decide(sample(j, sensor: j == 110 && kind == 0 ? nil : 135 + j % 4, scale: kind == 0 ? 1 : 1.1))
                }
                #expect(copy.choices.searched == count && copy.choices.total == 154)
                #expect(copy.audit.segments == 2 && copy.audit.cells.map(\.dropped).reduce(0, +) == 42)
            }
        }
    }
}
