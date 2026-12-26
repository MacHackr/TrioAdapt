import Foundation

extension TrioAdapt {
    /// Closed TA-03 matrix. The IDs and time offsets are never exposed to either controller.
    struct TransferTrial: Sendable {
        let subject: Hovorka.Parameters
        let seed: UInt64
        let scenario: Scenario
        let policy: ReviewPolicy

        static let seeds: [UInt64] = [8101, 8102]
        static let scenarios: [Scenario] = [.up, .down, .pulseUp, .pulseDown, .stable]

        var offsetHours: Int {
            (3 * (subject.number - 101) + (seed == 8102 ? 12 : 0)) % 24
        }

        /// Rotate meals, leaving the noise process in its original chronological order.
        func shiftedTape() -> [Stimulus] {
            let original = stimuli(subject: subject.number, seed: seed, scenario: scenario)
            let offset = offsetHours * hour
            var shifted = original
            for index in shifted.indices {
                let origin = (index / day) * day + (index + offset) % day
                shifted[index].meal = original[origin].meal
                shifted[index].reported = original[origin].reported
            }
            return shifted
        }

        func world() throws -> VirtualWorld<Hovorka> {
            guard Self.seeds.contains(seed), Self.scenarios.contains(scenario),
                  policy == .fixed || policy == .standard else { throw Metabolism.Failure.invalidInput }
            let model = Hovorka(subject)
            let nominal = VirtualPump.rounded(model.stationaryHourlyInput * subject.profile)
            return VirtualWorld(
                initialPlant: model, tape: shiftedTape(),
                startTime: VirtualClock.baseline.addingTimeInterval(Double(offsetHours) * 3600),
                policy: policy, allowRescue: true, profileAt: { BenchProfile(transfer: nominal, scale: $0) },
                perturbationAt: { scenario.change(at: $0) }
            )
        }
    }
}

extension TrioAdapt.Hovorka: TrioAdapt.VirtualPlant {
    mutating func advance(unitsPerMinute: Double, newMeal: Double, perturbation: TrioAdapt.Perturbation) throws {
        guard perturbation.hepatic == perturbation.peripheral, perturbation.absorption == 1 else {
            throw TrioAdapt.Metabolism.Failure.invalidInput
        }
        try advance(unitsPerMinute: unitsPerMinute, newMeal: newMeal, need: perturbation.hepatic)
    }
}

private extension TrioAdapt.BenchProfile {
    /// Derived once from the synthetic fasting input. No live profile or patient settings.
    init(transfer nominal: Double, scale: Double) {
        let estimate = nominal * 24 * 2.15
        hourly = TrioAdapt.VirtualPump.rounded(nominal * scale)
        sensitivity = ((1800 / estimate).rounded() / scale * 100).rounded() / 100
        gramsPerUnit = ((450 / estimate).rounded() / scale * 100).rounded() / 100
        target = 120
        self.scale = scale
    }
}
