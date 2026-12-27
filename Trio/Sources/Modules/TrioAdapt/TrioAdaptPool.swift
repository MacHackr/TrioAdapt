import SwiftUI

/// The two synthetic worlds are computed only on an explicit request in the single-case tab.
struct AdaptPoolView: View {
    let trial: TrioAdapt.Replay
    let first: TrioAdapt.Readout
    let reference: TrioAdapt.Readout?

    @State private var run = TrioAdaptPoolRun()
    @State private var expanded = false
    @Environment(\.scenePhase) private var phase

    var body: some View {
        AdaptCard {
            DisclosureGroup(isExpanded: $expanded) {
                VStack(alignment: .leading, spacing: 14) {
                    Text(
                        "Welche Vorhersage hat sich zuletzt bewährt? Fünf Modelle erhalten nach jeder vollständigen Stunde neue Gewichte."
                    )
                    .font(.subheadline)
                    if let pair = run.result, pair.trial == trial {
                        AdaptPoolReport(pair: pair, first: first, reference: reference)
                        Button("Zusatzvergleich entfernen") { run.clear() }
                            .font(.footnote.weight(.medium))
                    } else if run.running == trial {
                        ProgressView(value: Double(run.progress), total: Double(TrioAdapt.PoolComparison.work)) {
                            Text(run.progress < TrioAdapt.length ? "Gewichte lernen …" : "Feste Gewichte prüfen …")
                        }
                        Button("Abbrechen") { run.clear() }.buttonStyle(.bordered)
                    } else {
                        Text(
                            "Die App berechnet zwei eigene virtuelle Verläufe. Ein Durchlauf passt die Gewichte an, im anderen behält jedes Modell 20 %."
                        )
                        .font(.footnote).foregroundStyle(.secondary)
                        if run.failed {
                            Text("Beide Verläufe müssen vollständig sein. Der Vergleich konnte nicht abgeschlossen werden.")
                                .font(.footnote.weight(.medium))
                        }
                        Button {
                            run.start(trial)
                        } label: {
                            Label("Beide Verläufe berechnen", systemImage: "play.fill")
                                .frame(maxWidth: .infinity)
                        }
                        .buttonStyle(.borderedProminent)
                        .accessibilityIdentifier("trioadapt.pool.compute")
                    }
                }
                .padding(.top, 10)
            } label: {
                Label("Fünf Modelle im Vergleich", systemImage: "chart.bar.xaxis")
                    .font(.headline)
            }
        }
        .onDisappear { run.clear() }
        .onChange(of: expanded) { _, open in if !open { run.clear() } }
        .onChange(of: trial) { _, _ in run.clear() }
        .onChange(of: phase) { _, state in if state == .background { run.clear() } }
    }
}

struct AdaptPoolReport: View {
    typealias Control = TrioAdapt.PoolComparison.Control

    let pair: TrioAdapt.PoolComparison
    let first: TrioAdapt.Readout
    let reference: TrioAdapt.Readout?
    @State private var selected = Control.equal

    private var other: TrioAdapt.Readout? {
        switch selected {
        case .equal: return pair.equal
        case .first: return first
        case .trio: return reference
        }
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            Menu {
                Picker("Gegenprobe", selection: $selected) {
                    ForEach(Control.allCases, id: \.self) { option in
                        Text(option.rawValue).tag(option)
                    }
                }
            } label: {
                AdaptPickerLabel(title: "Gegenprobe", value: selected.rawValue)
            }
            if let other {
                AdaptSummaryView(
                    primary: pair.learner, comparison: other, title: selected.rawValue,
                    scenario: pair.trial.scenario, policy: pair.trial.policy,
                    comparisonArm: selected == .trio ? .trio : .adapt, primaryTitle: "Lernend"
                )
                DisclosureGroup("Tageskurven") {
                    AdaptTimeline(
                        primary: pair.learner, comparison: other, otherName: selected.rawValue,
                        scenario: pair.trial.scenario, startMinute: pair.trial.startMinute, primaryTitle: "Lernend"
                    )
                    .padding(.horizontal, -10)
                }
            } else {
                Text("Die Referenz fehlt für diesen Fall. Die lokale Trio-Berechnung befindet sich unten auf der Seite.")
                    .font(.footnote)
                    .foregroundStyle(.secondary)
            }
            Divider()
            AdaptPoolClock(pair: pair)
        }
    }
}

struct AdaptPoolClock: View {
    typealias Moment = TrioAdapt.PoolComparison.Moment

    let pair: TrioAdapt.PoolComparison
    @State private var selection: Int?
    private let names = ["Konstant", "Bilanz", "Bayes", "Abgleich", "Tagesmodell"]

    private var index: Int {
        min(max(0, selection ?? (pair.moments.count - 1)), pair.moments.count - 1)
    }

    private func relative(_ minutes: Int) -> String {
        if minutes == 0 { return "Beginn der Auswertung" }
        let amount = abs(minutes)
        let duration = String(format: "%d h %02d min", amount / 60, amount % 60)
        return duration + (minutes < 0 ? " vor Beginn" : " nach Beginn")
    }

    private func score(_ x: Double) -> String {
        x.formatted(.number.precision(.fractionLength(4)))
    }

    var body: some View {
        let row = pair.moments[index]
        VStack(alignment: .leading, spacing: 10) {
            Text("Gewichte vor der Vorhersage").font(.headline)
            Text("Stunde \(index + 1) von \(pair.moments.count) · Abschnitte \(pair.intervals)")
                .font(.footnote).foregroundStyle(.secondary)
            if pair.moments.count > 1 {
                Slider(
                    value: Binding(get: { Double(index) }, set: { selection = Int($0.rounded()) }),
                    in: 0 ... Double(pair.moments.count - 1), step: 1
                )
                .accessibilityLabel("Abgeschlossene Modellstunde")
                .accessibilityValue("\(index + 1) von \(pair.moments.count)")
            }
            Text("Vorhersage \(relative((row.issue - TrioAdapt.warmup) * 5))")
                .font(.subheadline.weight(.semibold))
            Text("Bewertet \(relative(row.elapsed))")
                .font(.footnote).foregroundStyle(.secondary)
            ForEach(names.indices, id: \.self) { i in
                weight(names[i], row.weights[i])
            }
            Divider()
            Text("Fehlersumme bis zur gewählten Stunde").font(.subheadline.weight(.semibold))
            LabeledContent("Gelernt", value: score(row.loss))
            LabeledContent("Gleiche Gewichte", value: score(row.uniform))
            LabeledContent("Rechnerische Obergrenze", value: score(row.bound))
            Text(
                "Alle drei Zahlen verwenden die Beobachtungen des lernenden Reglers einschließlich der Einlauftage. Ob sich die Glukose verbessert, zeigt der getrennte Versuch oben."
            )
            .foregroundStyle(.secondary).fixedSize(horizontal: false, vertical: true)
            Text("Nach einer Unterbrechung beginnt jeder Schätzer neu. Angezeigt werden nur vollständig beobachtete Stunden.")
                .foregroundStyle(.secondary).fixedSize(horizontal: false, vertical: true)
        }
        .font(.footnote)
        .monospacedDigit()
    }

    private func weight(_ name: String, _ amount: Double) -> some View {
        let value = amount.formatted(.percent.precision(.fractionLength(1)))
        return VStack(alignment: .leading, spacing: 4) {
            LabeledContent(name, value: value)
            ProgressView(value: amount).tint(AdaptPalette.adaptive)
        }
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(name)
        .accessibilityValue(value)
    }
}
