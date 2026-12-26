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
