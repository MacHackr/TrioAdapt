import SwiftUI

struct AdaptSummaryView: View {
    let primary: TrioAdapt.Readout
    let comparison: TrioAdapt.Readout?
    let title: String
    let scenario: TrioAdapt.Scenario
    let policy: TrioAdapt.ReviewPolicy
    let comparisonArm: TrioAdapt.Arm
    private var frozen: Bool { comparisonArm == .ablation }
    var comparisonPolicy: TrioAdapt.ReviewPolicy?
    var primaryTitle = "TrioAdapt"
    @Environment(\.dynamicTypeSize) private var textSize

    var body: some View {
        let a = primary.summary
        let b = comparison?.summary
        VStack(alignment: .leading, spacing: 10) {
            if !textSize.isAccessibilitySize {
                HStack(alignment: .bottom, spacing: 4) {
                    Text("mg/dl").foregroundStyle(.secondary).frame(maxWidth: .infinity, alignment: .leading)
                    Text(primaryTitle).foregroundStyle(AdaptPalette.adaptive).frame(maxWidth: .infinity, alignment: .trailing)
                    Text(title).foregroundStyle(AdaptPalette.reference).frame(maxWidth: .infinity, alignment: .trailing)
                }
                .font(.footnote.weight(.semibold))
            }
            row("Ziel 70–180", percent(a.tir), b.map { percent($0.tir) })
            row("Unter 70", percent(a.tbr70), b.map { percent($0.tbr70) })
            row("Unter 54", percent(a.tbr54), b.map { percent($0.tbr54) })
            if a.coverage < 100 || (b?.coverage ?? 100) < 100 {
                row("Abdeckung", percent(a.coverage), b.map { percent($0.coverage) })
            }
            Divider()
            row("Rettungen", String(a.rescues), b.map { String($0.rescues) })
            if policy != .fixed {
                row("Prüfungen", count(primary, policy), comparison.map { count($0, comparisonPolicy ?? policy) })
                if primary.appointments != nil {
                    row("Kurzfristig", count(primary, policy, short: true), comparison.map {
                        count($0, comparisonPolicy ?? policy, short: true)
                    })
                }
            }
            row("Eingriffe", String(a.changes), b.map { String($0.changes) })
            if policy == .fixed, scenario.isGlobal {
                let signal = primary.factorResult(scenario, arm: .adapt)
                let other = comparison.map { $0.factorResult(scenario, arm: comparisonArm) }
                row("Erkennung", signalText(signal), other.map { signalText($0) })
                if scenario.isTemporary {
                    row("Rückkehr", recovery(primary, signal), comparison.map { recovery($0, other) })
                }
                if signal == .excluded || other == .excluded {
                    Text(
                        "„Grenze“ bedeutet, dass selbst der äußerste Faktor den halben Sprung vom Vortag aus nicht erreicht. Die Glukose kann sich trotzdem verändern."
                    )
                    .font(.footnote).foregroundStyle(.secondary)
                }
            } else if policy == .fixed, scenario == .stable {
                row("Fehlreaktion", primary.falseShift ? "ja" : "nein", comparison.map { $0.falseShift ? "ja" : "nein" })
            }
            if policy == .fixed {
                Text("Profileingriffe sind in diesem Versuch ausgeschaltet.")
                    .font(.footnote).foregroundStyle(.secondary)
            } else if primary.appointments != nil {
                Text(
                    "Die Zahl der Prüfungen und die Zahl der Eingriffe können sich unterscheiden. Kurzfristige Termine sind in den Prüfungen enthalten."
                )
                .font(.footnote).foregroundStyle(.secondary)
            } else {
                Text(
                    "Der Einfluss des Lernens auf die Erkennungszeit lässt sich bei Profileingriffen schwer trennen. Schalte die Regel für diesen Vergleich aus."
                )
                .font(.footnote).foregroundStyle(.secondary)
            }
            DisclosureGroup("Messgrößen") {
                VStack(alignment: .leading, spacing: 9) {
                    Text("Zeitanteile beziehen sich auf gültige Sensorwerte in mg/dl. Messlücken zählen nicht als Zeit im Ziel.")
                    Text(
                        "Rettungen zählen simulierte zusätzliche Kohlenhydratgaben. Sie können die beobachtete Zeit im niedrigen Bereich verkürzen."
                    )
                    if policy == .fixed, scenario.isGlobal || scenario == .stable {
                        Text(
                            "Erkennung verlangt mindestens den halben Sprung in 80 % eines abgeschlossenen Sechsstundenfensters. Die Basis ist der Median am Vortag. Bei konstantem Bedarf ist ein Ausschlag von ±12,5 % nach derselben Zeitregel eine Fehlreaktion."
                        )
                        Text(
                            "Rückkehr verlangt nach Ende des Impulses einen Faktor innerhalb von ±10 % der Basis nach derselben Zeitregel. Ohne vorherige Erkennung wird sie hier weggelassen. „Offen“ bezeichnet einen fehlenden Treffer im Messfenster."
                        )
                    }
                    if frozen {
                        Text(
                            "Die Vergleichsvariante behält Bedarfsfaktor und Unsicherheit konstant. Daher ist keine Reaktionszeit definiert."
                        )
                    }
                }
                .font(.footnote)
                .padding(.top, 8)
            }
            .font(.subheadline)
        }
    }

    private func count(_ data: TrioAdapt.Readout, _ rule: TrioAdapt.ReviewPolicy, short: Bool = false) -> String {
        guard let checks = try? data.inspections(rule) else { return "–" }
        return String(checks.filter { short ? $0.invitation == .short : $0.scheduled }.count)
    }

    private func percent(_ value: Double) -> String {
        value.formatted(.number.precision(.fractionLength(2))) + " %"
    }

    private func time(_ minutes: Int?) -> String {
        guard let minutes else { return "offen" }
        if minutes.isMultiple(of: 60) { return "\(minutes / 60) h" }
        return "\(minutes / 60) h \(minutes % 60) m"
    }

    private func signalText(_ result: TrioAdapt.FactorClock.Result) -> String {
        switch result {
        case let .detected(minutes): return time(minutes)
        case .excluded: return "Grenze"
        case .missed: return "offen"
        case .fixed: return "fix"
        case .inconsistent: return "ungültig"
        case .notApplicable: return "–"
        }
    }

    private func recovery(_ data: TrioAdapt.Readout, _ result: TrioAdapt.FactorClock.Result?) -> String {
        if result == .fixed { return "fix" }
        guard case .detected? = result else { return "–" }
        return time(data.returnMinutes(scenario))
    }

    private func row(_ label: String, _ a: String, _ b: String?) -> some View {
        Group {
            if textSize.isAccessibilitySize {
                VStack(alignment: .leading, spacing: 4) {
                    Text(label).font(.headline)
                    Text(primaryTitle + " " + a).foregroundStyle(AdaptPalette.adaptive)
                    Text(title + " " + (b ?? "–")).foregroundStyle(AdaptPalette.reference)
                }
            } else {
                HStack(alignment: .firstTextBaseline, spacing: 4) {
                    Text(label).frame(maxWidth: .infinity, alignment: .leading)
                    Text(a).foregroundStyle(AdaptPalette.adaptive)
                        .fontWeight(.semibold)
                        .frame(maxWidth: .infinity, alignment: .trailing)
                    Text(b ?? "–").foregroundStyle(AdaptPalette.reference)
                        .fontWeight(.semibold)
                        .frame(maxWidth: .infinity, alignment: .trailing)
                }
                .font(.subheadline)
                .monospacedDigit()
                .minimumScaleFactor(0.82)
            }
        }
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(label + ". " + primaryTitle + " " + a + ". " + title + " " + (b ?? "nicht verfügbar"))
    }
}
