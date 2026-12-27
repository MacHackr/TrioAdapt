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
        case validation = "TA04"
        case coordination = "TA07"
        case offset = "TA11"

        var title: String {
            switch self {
            case .primary: return "simglucose"
            case .transfer: return "Hovorka"
            case .validation: return "Hovorka II"
            case .coordination: return "Hovorka III"
            case .offset: return "Startabweichung"
            }
        }

        var code: String {
            switch self {
            case .primary: return "TA‑01"
            case .transfer: return "TA‑03"
            case .validation: return "TA‑04"
            case .coordination: return "TA‑07"
            case .offset: return "TA‑11"
            }
        }

        var subjects: ClosedRange<Int> {
            switch self {
            case .primary: return 3 ... 10
            case .transfer: return 101 ... 108
            case .validation: return 201 ... 208
            case .coordination: return 301 ... 308
            case .offset: return 401 ... 404
            }
        }

        var seeds: [UInt64] {
            switch self {
            case .primary: return [4101, 4102, 4103, 4104]
            case .transfer: return TrioAdapt.TransferTrial.seeds
            case .validation: return [TrioAdapt.ForecastTrial.seed]
            case .coordination: return [TrioAdapt.MealTrial.seed]
            case .offset: return [9301, 9302]
            }
        }

        var scenarios: [TrioAdapt.Scenario] {
            self == .primary ? TrioAdapt.Scenario.phoneChoices : TrioAdapt.TransferTrial.scenarios
        }

        var revision: String {
            switch self {
            case .primary: return "40664087d1d816cb9a429cbafd20d9551df3af57"
            case .transfer: return "8972ad3096917365c084a48184013cb9dd38374e"
            case .validation: return "98ed190012c85233d633048f2e64aa2e45074fc4"
            case .coordination: return "8042d9fb17a4b80fc10c981b3ceecfb6018e652d"
            case .offset: return "b1b3de15dc24db874079df4c22db8416c6995e63"
            }
        }
    }

    /// Changing the family is a single state transition. The UI never queues an invalid mixed combination.
    var family: Family {
        get { Family.allCases.first { $0.subjects.contains(subject) } ?? .primary }
        set {
            guard newValue != family, families.contains(newValue) else { return }
            subject = newValue.subjects.lowerBound
            if !deferralControllers.contains(deferralController) { deferralController = .combined }
            if !availableScenarios.contains(scenario) { scenario = .up }
            seed = availableSeeds[0]
            if !reviewChoices.contains(policy) { policy = reviewChoices[0] }
        }
    }

    var transfer: TrioAdapt.TransferTrial? {
        guard let parameters = TrioAdapt.Hovorka.Parameters.all.first(where: { $0.number == subject }) else {
            return nil
        }
        return TrioAdapt.TransferTrial(subject: parameters, seed: seed, scenario: scenario, policy: policy)
    }

    var startMinute: Int {
        if let index = TrioAdapt.Hovorka.Parameters.offsetHoldout.firstIndex(where: { $0.number == subject }) {
            return TrioAdapt.Hovorka.Parameters.offsetMinutes[index]
        }
        if let index = TrioAdapt.Hovorka.Parameters.mealHoldout.firstIndex(where: { $0.number == subject }) {
            return TrioAdapt.Hovorka.Parameters.mealMinutes[index]
        }
        if let index = TrioAdapt.Hovorka.Parameters.forecastHoldout.firstIndex(where: { $0.number == subject }) {
            return TrioAdapt.Hovorka.Parameters.changeMinutes[index]
        }
        return (transfer?.offsetHours ?? 0) * 60
    }

    var startHour: Int { startMinute / 60 }

    func seedTitle(_ value: UInt64) -> String {
        if family == .offset {
            if value == 9301 { return "Start −15 %" }
            if value == 9302 { return "Start +15 %" }
        }
        return "Serie " + String(value)
    }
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
        let startMinute: Int
        var start: Int { number * day }

        init(_ number: Int, startHour: Int) {
            self.init(number, startMinute: min(23, max(0, startHour)) * 60)
        }

        init(_ number: Int, startMinute: Int) {
            self.number = min(5, max(0, number))
            self.startMinute = min(1439, max(0, startMinute))
        }

        func snapped(_ minute: Int?) -> Int {
            let bounded = max(0, min(1435, minute ?? 720))
            return min(1435, (bounded + 2) / 5 * 5)
        }

        func index(at minute: Int?) -> Int { start + snapped(minute) / 5 }

        func clock(at minute: Int?) -> String {
            clockLabel(at: snapped(minute))
        }

        /// The last axis mark is the next day boundary, not the last measurement at minute 1435.
        func clockLabel(at elapsed: Int) -> String {
            let time = (startMinute + min(1440, max(0, elapsed))) % 1440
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
