import SwiftUI

/// A retrospective comparison of complete virtual groups, independent of all live settings.
struct AdaptReviewRules: View {
    private typealias Audit = TrioAdapt.ReviewSensitivity
    let grids: [TrioAdapt.ReviewSensitivity.Grid]
    let open: (TrioAdapt.Cohort.Key) -> Void
    @State private var rule = Audit.Rule.baseline
    @State private var active = 0

    var body: some View {
        AdaptCard {
            if grids.count > 1 {
                Text("Startprofil im Modell").font(.subheadline.weight(.medium))
                Picker("Startprofil im Modell", selection: $active) {
                    ForEach(grids.indices, id: \.self) { i in
                        Text(grids[i].seed == 9301 ? "−15 %" : "+15 %").tag(i)
                    }
                }
                .pickerStyle(.segmented)
                .accessibilityIdentifier("trioadapt.group.rules.start")
            }
            if grids.indices.contains(active) {
                let grid = grids[active]
                Text("Wie viel hängt an der Tagesregel?")
                    .font(.headline)
                Text("\(grid.count(.guaranteed)) von 81 Regeln")
                    .font(.title3.bold().monospacedDigit())
                    .accessibilityIdentifier("trioadapt.group.rules.count")
                Text(
                    "Bei so vielen gemeinsamen Regeln sind in der Gruppe für dauerhaften Anstieg und Rückgang jeweils weniger Änderungen belegt. Bei \(grid.count(.undetermined)) bleibt die Frage offen, bei \(grid.count(.excluded)) ist die gemeinsame Einsparung ausgeschlossen."
                )
                .font(.subheadline)
                .fixedSize(horizontal: false, vertical: true)
                Text("Bei nur einer verschobenen Grenze sind es \(grid.count(.guaranteed, single: true)) von 8 Regeln.")
                    .font(.footnote)
                    .foregroundStyle(.secondary)
                DisclosureGroup("Tagesgrenzen vergleichen") {
                    AdaptRuleDetail(grid: grid, rule: $rule, open: open)
                        .padding(.top, 10)
                }
                .accessibilityIdentifier("trioadapt.group.rules.detail")
            }
        }
    }
}

struct AdaptRuleDetail: View {
    typealias Audit = TrioAdapt.ReviewSensitivity
    let grid: Audit.Grid
    @Binding var rule: Audit.Rule
    var open: ((TrioAdapt.Cohort.Key) -> Void)?

    var body: some View {
        VStack(alignment: .leading, spacing: 15) {
            Text("Nur Auswertung synthetischer Verläufe. Diese Auswahl ändert keine Einstellungen.")
                .font(.subheadline.weight(.medium))
            Text(
                "Jeder Tag enthält 288 Werte. Verglichen wird, wie viele davon für eine Änderung am Folgetag ausreichen. Für beide Verfahren gilt dieselbe Regel."
            )
            .font(.footnote)
            .foregroundStyle(.secondary)
            Text("Abwärts, wenn eine Grenze erreicht ist").font(.subheadline.bold())
            threshold("Werte unter 70 mg/dl", range: 11 ... 13, value: $rule.low, label: "low")
            threshold("Werte unter 54 mg/dl", range: 2 ... 4, value: $rule.veryLow, label: "veryLow")
            Text("Sonst aufwärts, wenn beides zutrifft").font(.subheadline.bold())
            threshold("Mindestens so viele über 180 mg/dl", range: 72 ... 74, value: $rule.high, label: "high")
            threshold("Höchstens so viele unter 70 mg/dl", range: 1 ... 3, value: $rule.maximumLow, label: "allowed")
            Button("Ausgangsregel") { rule = .baseline }
                .buttonStyle(.bordered)
                .disabled(rule == .baseline)
                .accessibilityIdentifier("trioadapt.group.rules.reset")
            if let result = grid[rule] {
                outcomes(result)
            }
        }
        .fixedSize(horizontal: false, vertical: true)
    }

    private func threshold(_ title: String, range: ClosedRange<Int>, value: Binding<Int>, label: String) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(title).font(.footnote)
            Picker(title, selection: value) {
                ForEach(Array(range), id: \.self) { n in
                    Text(String(n)).tag(n)
                }
            }
            .pickerStyle(.segmented)
            .accessibilityIdentifier("trioadapt.group.rules." + label)
        }
    }

    private func outcomes(_ record: Audit.Record) -> some View {
        VStack(alignment: .leading, spacing: 13) {
            Divider()
            Text("Änderungen in der Gruppe").font(.headline)
            Text(verdict(record.joint))
                .font(.subheadline.weight(.medium))
                .accessibilityIdentifier("trioadapt.group.rules.joint")
            Text("TrioAdapt minus Trio. Negative Werte bedeuten weniger Eingriffe. Die Spanne umfasst mögliche Fortsetzungen.")
                .font(.footnote)
                .foregroundStyle(.secondary)
            ForEach(TrioAdapt.TransferTrial.scenarios, id: \.self) { scenario in
                if let result = record.results[scenario] {
                    VStack(alignment: .leading, spacing: 3) {
                        Text(scenario.title).font(.subheadline.weight(.semibold))
                        Text(Self.interval(result.lower, result.upper))
                            .font(.title3.bold().monospacedDigit())
                            .foregroundStyle(result.verdict == .guaranteed ? AdaptPalette.adaptive : .primary)
                        Text("\(result.bothComplete) von \(result.pairs) Verlaufspaaren vollständig belegt")
                            .font(.footnote)
                            .foregroundStyle(.secondary)
                    }
                    .accessibilityElement(children: .combine)
                    .accessibilityIdentifier("trioadapt.group.rules." + scenario.rawValue)
                    if let example = result.example, let open {
                        caseLink(example, open: open)
                    }
                }
            }
            Text(
                "Nach einer unbekannten Änderung lassen sich weitere Glukosewerte nicht ableiten. Die Grenzen gelten nur für die Zahl der Modelländerungen, auch bei einer exakten Zahl."
            )
            .font(.footnote)
            .foregroundStyle(.secondary)
        }
    }

    private func verdict(_ outcome: Audit.Verdict) -> String {
        switch outcome {
        case .guaranteed: return "Weniger Eingriffe bei dauerhaftem Anstieg und Rückgang belegt."
        case .excluded: return "Bei mindestens einer dauerhaften Richtung keine Einsparung."
        case .undetermined: return "Ob die Gruppe in beiden dauerhaften Richtungen profitiert, bleibt offen."
        }
    }

    private func caseLink(_ example: Audit.Example, open: @escaping (TrioAdapt.Cohort.Key) -> Void) -> some View {
        let trial = example.key.trial
        let label = String(format: "Profil %03d", example.key.subject) + " · " + trial.seedTitle(example.key.seed)
        return VStack(alignment: .leading, spacing: 5) {
            Text("Erstes abweichendes Paar").font(.footnote.weight(.semibold))
            Text(label).font(.footnote.monospacedDigit())
            Text("TrioAdapt " + change(example.learned) + "\nTrio " + change(example.original))
                .font(.footnote)
                .foregroundStyle(.secondary)
            Button("Tatsächliche Tagesprüfung öffnen") { open(example.key) }
                .buttonStyle(.bordered)
                .font(.footnote)
                .accessibilityHint("Zeigt die ursprüngliche tägliche Prüfung vor der Verschiebung der Grenze.")
        }
    }

    private func change(_ result: Audit.Bound) -> String {
        if result.firstChange == 0 { return "unverändert" }
        let end = result.complete ? "ganzer Verlauf belegt" : "Messwerte bis Tag \(result.observedDays)"
        return "anders nach Tag \(result.firstChange) · " + end
    }

    static func interval(_ lower: Int, _ upper: Int) -> String {
        func signed(_ n: Int) -> String {
            if n < 0 { return "−" + String(n.magnitude) }
            return n > 0 ? "+" + String(n) : "0"
        }
        return lower == upper ? signed(lower) : signed(lower) + " bis " + signed(upper)
    }
}
