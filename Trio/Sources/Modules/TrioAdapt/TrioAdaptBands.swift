import SwiftUI

/// The two synthetic worlds are computed only on an explicit request in the single-case tab.
struct AdaptBandView: View {
    let trial: TrioAdapt.Replay
    let first: TrioAdapt.Readout
    let reference: TrioAdapt.Readout?

    @State private var run = TrioAdaptBandRun()
    @State private var expanded = false
    @Environment(\.scenePhase) private var phase

    var body: some View {
        AdaptCard {
            DisclosureGroup(isExpanded: $expanded) {
                VStack(alignment: .leading, spacing: 14) {
                    Text(
                        "Wie verändert sich die Regelung, wenn sie obere und untere Prognosegrenzen aus den bisherigen Beobachtungen lernt?"
                    )
                    .font(.subheadline)
                    if let pair = run.result, pair.trial == trial {
                        AdaptBandReport(pair: pair, first: first, reference: reference)
                        Button("Zusatzvergleich entfernen") { run.clear() }
                            .font(.footnote.weight(.medium))
                    } else if run.running == trial {
                        ProgressView(value: Double(run.progress), total: Double(TrioAdapt.BandComparison.work)) {
                            Text(run.progress < TrioAdapt.length ? "Grenzen lernen …" : "Feste Grenzen prüfen …")
                        }
                        Button("Abbrechen") { run.clear() }.buttonStyle(.bordered)
                    } else {
                        Text(
                            "Zwei eigene virtuelle Verläufe. Die Zusatzsuche nutzt entweder gelernte Grenzen oder feste Abstände von der Ausgangsprognose."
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
                        .accessibilityIdentifier("trioadapt.bands.compute")
                    }
                }
                .padding(.top, 10)
            } label: {
                Label("Lernende Prognosegrenzen", systemImage: "chart.xyaxis.line")
                    .font(.headline)
            }
        }
        .onDisappear { run.clear() }
        .onChange(of: expanded) { _, open in if !open { run.clear() } }
        .onChange(of: trial) { _, _ in run.clear() }
        .onChange(of: phase) { _, state in if state == .background { run.clear() } }
    }
}

struct AdaptBandReport: View {
    typealias Control = TrioAdapt.BandComparison.Control

    let pair: TrioAdapt.BandComparison
    let first: TrioAdapt.Readout
    let reference: TrioAdapt.Readout?
    @State private var selected = Control.fixed

    private var other: TrioAdapt.Readout? {
        switch selected {
        case .fixed: return pair.fixed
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
            AdaptBandClock(pair: pair)
            Divider()
            AdaptBandDecisions(pair: pair)
        }
    }
}
