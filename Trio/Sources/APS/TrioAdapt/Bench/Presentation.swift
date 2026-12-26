import Foundation

extension TrioAdapt.Scenario {
    static let phoneChoices: [Self] = [
        .up, .down, .pulseUp, .pulseDown, .stable, .rampUp, .rampDown, .briefUp, .briefDown,
        .reverse, .mildUp, .mildDown, .strongUp, .strongDown, .gap, .compression, .bias, .unannounced,
        .slowAbsorption, .peripheral, .hepatic
    ]

    var title: String {
        switch self {
        case .stable: return "Unveränderter Bedarf"
        case .up: return "Dauerhaft +25 %"
        case .down: return "Dauerhaft −25 %"
        case .pulseUp: return "24 Stunden +25 %"
        case .pulseDown: return "24 Stunden −25 %"
        case .rampUp: return "In 3 Tagen auf +25 %"
        case .rampDown: return "In 3 Tagen auf −25 %"
        case .briefUp: return "6 Stunden +25 %"
        case .briefDown: return "6 Stunden −25 %"
        case .reverse: return "Von +25 % auf −25 %"
        case .mildUp: return "Dauerhaft +12 %"
        case .mildDown: return "Dauerhaft −12 %"
        case .strongUp: return "Dauerhaft +40 %"
        case .strongDown: return "Dauerhaft −40 %"
        case .gap: return "4 Stunden Messlücke pro Tag"
        case .compression: return "Druckartefakt am Sensor"
        case .bias: return "2 Tage Messfehler nach oben"
        case .unannounced: return "Fehlende Mittagsmeldung"
        case .slowAbsorption: return "Verzögerte Aufnahme"
        case .peripheral: return "Nur periphere Änderung"
        case .hepatic: return "Nur hepatische Änderung"
        }
    }

    var isTemporary: Bool {
        [.pulseUp, .pulseDown, .briefUp, .briefDown].contains(self)
    }

    var isGlobal: Bool {
        ![.stable, .gap, .compression, .bias, .unannounced, .slowAbsorption, .peripheral, .hepatic].contains(self)
    }
}

extension TrioAdapt.Replay {
    enum Family: String, Sendable, CaseIterable {
        case primary = "TA01"
        case transfer = "TA03"

        var title: String { self == .primary ? "simglucose" : "Hovorka" }
        var code: String { self == .primary ? "TA‑01" : "TA‑03" }
        var subjects: ClosedRange<Int> { self == .primary ? 3 ... 10 : 101 ... 108 }
        var seeds: [UInt64] { self == .primary ? [4101, 4102, 4103, 4104] : TrioAdapt.TransferTrial.seeds }
        var scenarios: [TrioAdapt.Scenario] {
            self == .primary ? TrioAdapt.Scenario.phoneChoices : TrioAdapt.TransferTrial.scenarios
        }

        var revision: String {
            switch self {
            case .primary: return "40664087d1d816cb9a429cbafd20d9551df3af57"
            case .transfer: return "d83535dabcc7ca1ba9946d0220156a3fa3bdbb06"
            }
        }
    }

    /// Changing the family is a single state transition. The UI never queues an invalid mixed combination.
    var family: Family {
        get { Family.transfer.subjects.contains(subject) ? .transfer : .primary }
        set {
            guard newValue != family else { return }
            subject = newValue.subjects.lowerBound
            seed = newValue.seeds[0]
            if !newValue.scenarios.contains(scenario) { scenario = .up }
        }
    }

    var transfer: TrioAdapt.TransferTrial? {
        guard let parameters = TrioAdapt.Hovorka.Parameters.all.first(where: { $0.number == subject }) else {
            return nil
        }
        return TrioAdapt.TransferTrial(subject: parameters, seed: seed, scenario: scenario, policy: policy)
    }

    var startHour: Int { transfer?.offsetHours ?? 0 }
}

extension TrioAdapt {
    /// A day on the chart is always 24 elapsed hours, beginning at the simulated change time.
    struct DisplayDay: Equatable, Sendable {
        struct Point: Identifiable, Sendable {
            let id: String
            let minute: Int
            let segment: String
            let value: Double
            let main: Bool
        }

        struct Zones: Equatable, Sendable {
            let valid, inRange, low, veryLow: Int

            var timeInRange: Double? {
                valid == 0 ? nil : 100 * Double(inRange) / Double(valid)
            }
        }

        let number: Int
        let startHour: Int
        var start: Int { number * day }

        init(_ number: Int, startHour: Int) {
            self.number = min(5, max(0, number))
            self.startHour = min(23, max(0, startHour))
        }

        func snapped(_ minute: Int?) -> Int {
            let bounded = max(0, min(1435, minute ?? 720))
            return min(1435, (bounded + 2) / 5 * 5)
        }

        func index(at minute: Int?) -> Int { start + snapped(minute) / 5 }

        func clock(at minute: Int?) -> String {
            let time = (startHour * 60 + snapped(minute)) % 1440
            return String(format: "%02d:%02d", time / 60, time % 60)
        }

        func zones(_ trace: Readout) -> Zones {
            let observed = trace.cgm[start ..< (start + day)].compactMap { $0 }
            return Zones(
                valid: observed.count, inRange: observed.filter { (70 ... 180).contains($0) }.count,
                low: observed.filter { $0 < 70 }.count, veryLow: observed.filter { $0 < 54 }.count
            )
        }

        /// Missing measurements split glucose lines, while a controller state can still be defined.
        func points(_ trace: Readout, main: Bool, factor: Bool) -> [Point] {
            let key = main ? "a" : "b"
            var group = 0
            var output: [Point] = []
            output.reserveCapacity(day)
            for k in 0 ..< day {
                let i = start + k
                let value: Double
                if factor {
                    value = trace.factors[i] / trace.preFactor
                } else if let reading = trace.cgm[i] {
                    value = Double(reading)
                } else {
                    group += 1
                    continue
                }
                output.append(Point(
                    id: key + String(k), minute: k * 5, segment: key + String(group), value: value, main: main
                ))
            }
            return output
        }
    }
}
