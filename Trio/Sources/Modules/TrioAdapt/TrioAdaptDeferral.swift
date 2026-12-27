import SwiftUI

/// The reference here is always the same controller with a check for every reachable edit.
struct AdaptDeferralView: View {
    private typealias Effect = TrioAdapt.DeferralEffect
    let learned: TrioAdapt.Readout
    let reachable: TrioAdapt.Readout

    var body: some View {
        AdaptCard {
            Label("Was ändert der Aufschub?", systemImage: "calendar.badge.clock")
                .font(.headline)
            if let report = try? Effect(learned: learned, reachable: reachable) {
                AdaptDeferralDetail(report: report)
            } else {
                Text("Die beiden Verläufe konnten für diese Gegenprobe nicht bestätigt werden.")
                    .font(.subheadline)
            }
        }
    }
}

struct AdaptDeferralDetail: View {
    typealias Effect = TrioAdapt.DeferralEffect
    let report: Effect
    @State private var nextDay = false

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            if let number = report.opportunity {
                Text("Erste Gelegenheit nach \(number * 24) Stunden")
                    .font(.subheadline.weight(.semibold))
                    .foregroundStyle(AdaptPalette.adaptive)
            }
            Text(statement).font(.subheadline).fixedSize(horizontal: false, vertical: true)
            if let value = report.score {
                DisclosureGroup("Entscheidungswert") {
                    VStack(alignment: .leading, spacing: 10) {
                        LabeledContent("Modell", value: score(value))
                        LabeledContent("Grenze", value: score(report.threshold))
                        Text(
                            "Das Modell nutzt 286 Messungen bis zehn Minuten vor der Prüfung. Ab der Grenze entfällt der Termin. Der Rechenwert ist keine Wahrscheinlichkeit."
                        )
                        .font(.footnote).foregroundStyle(.secondary)
                        .fixedSize(horizontal: false, vertical: true)
                    }
                    .monospacedDigit()
                    .padding(.top, 8)
                }
                .font(.subheadline)
            }
            Divider()
            Text("Differenz über sechs Tage").font(.subheadline.weight(.semibold))
            Text(
                "TrioAdapt minus derselbe Regler mit Prüfung jeder möglichen Änderung. Ein Minus bedeutet jeweils weniger."
            )
            .font(.footnote).foregroundStyle(.secondary)
            .fixedSize(horizontal: false, vertical: true)
            VStack(spacing: 8) {
                difference("Prüfungen", report.offered)
                difference("Profiländerungen", report.executed)
                difference("Simulierte Rettungen", report.rescues)
            }
            if report.nextDay != nil {
                Picker("Zeitraum der Glukosedifferenzen", selection: $nextDay) {
                    Text("Sechs Tage").tag(false)
                    Text("24 h danach").tag(true)
                }
                .pickerStyle(.segmented)
                .accessibilityIdentifier("trioadapt.deferralTime")
            }
            let delta = nextDay ? report.nextDay ?? report.overall : report.overall
            if nextDay, report.nextDay != nil {
                Text("Die Glukosezeiten zeigen nur die 24 Stunden ab dem betrachteten Termin.")
                    .font(.footnote).foregroundStyle(.secondary)
            }
            VStack(spacing: 8) {
                difference("70–180 mg/dl", delta.inRangeMinutes, unit: " min")
                difference("Unter 70 mg/dl", delta.lowMinutes, unit: " min")
                difference("Davon unter 54 mg/dl", delta.veryLowMinutes, unit: " min")
            }
            Text("Virtuelle Sensormessungen in Fünf-Minuten-Schritten. Einzelfall ohne Aussage über reale Personen.")
                .font(.footnote).foregroundStyle(.secondary)
                .fixedSize(horizontal: false, vertical: true)
        }
    }

    private func difference(_ name: String, _ amount: Int, unit: String = "") -> some View {
        let signed = amount > 0 ? "+" + String(amount) : String(amount)
        return LabeledContent(name, value: signed + unit)
            .font(.subheadline).monospacedDigit()
            .accessibilityElement(children: .combine)
    }

    private func score(_ value: Int) -> String {
        (Double(value) / 1_000_000).formatted(.number.precision(.fractionLength(6)))
    }

    private var statement: String {
        switch report.outcome {
        case .ineligible:
            return "Keiner der ersten vier Tage erfüllte die Bedingungen für einen Aufschub. Beide Regeln trafen dieselben Entscheidungen."
        case .kept:
            return "Der Wert blieb unter der Grenze. Die Prüfung fand statt. Damit war die einzige Gelegenheit verbraucht."
        case .noChange:
            return "Die Prüfung entfiel. Mit den letzten beiden Messungen hätte die tägliche Modellregel das Profil ohnehin unverändert gelassen."
        case .skippedChange:
            return "Die Prüfung entfiel. Am Tagesende hätte die Modellregel das Profil geändert. Beide Verläufe entwickelten sich danach mit eigenen Messungen weiter."
        }
    }
}
