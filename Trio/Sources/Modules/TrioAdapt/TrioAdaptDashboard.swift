import SwiftUI
import Swinject

/// A tab of the existing Home view, using Trio's current resolver, services and navigation.
struct TrioAdaptDashboard: View {
    private enum Page: Hashable { case model, devices }

    let resolver: Resolver
    @Environment(\.scenePhase) private var phase
    @State private var page: Page = .model
    @State private var selection = TrioAdapt.Replay()
    @State private var model = TrioAdaptComparison()
    @State private var comparator: TrioAdapt.Arm = .trio

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                AdaptHeader()
                Picker("Prüfbereich", selection: $page) {
                    Text("Modellvergleich").tag(Page.model)
                    Text("Gerätetest").tag(Page.devices)
                }
                .pickerStyle(.segmented)
                if page == .model {
                    controls
                    if let adaptive = model.adaptive {
                        results(adaptive)
                    } else if model.working != nil {
                        ProgressView("Virtuelle Verläufe berechnen …")
                            .frame(maxWidth: .infinity, minHeight: 160)
                    }
                    referenceControl
                    explanation
                } else {
                    AdaptDeviceView(resolver: resolver)
                }
                Text("Nur technische Forschung · Kein klinisch validiertes Medizinprodukt")
                    .font(.footnote)
                    .foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity)
                    .multilineTextAlignment(.center)
                    .padding(.bottom)
            }
            .padding(.horizontal, 16)
            .padding(.vertical, 12)
            .frame(maxWidth: 700)
            .frame(maxWidth: .infinity)
        }
        .background(Color(uiColor: .systemGroupedBackground))
        .tint(AdaptPalette.adaptive)
        .navigationTitle("TrioAdapt")
        .navigationBarTitleDisplayMode(.inline)
        .toolbar(.hidden, for: .navigationBar)
        .onAppear { resumeComparison() }
        .onDisappear { model.stop() }
        .onChange(of: selection) { _, choice in
            comparator = .trio
            model.prepare(choice)
        }
        .onChange(of: page) { _, next in
            if next == .devices { model.stop() } else { resumeComparison() }
        }
        .onChange(of: phase) { _, state in
            if state == .background { model.stop() }
            if state == .active { resumeComparison() }
        }
    }

    private func resumeComparison() {
        if page == .model, model.working == nil, !model.prepared {
            model.prepare(selection)
        }
    }

    private var controls: some View {
        AdaptCard {
            Text("Versuchsaufbau").font(.headline)
            Picker("Stoffwechselmodell", selection: $selection.family) {
                ForEach(TrioAdapt.Replay.Family.allCases, id: \.self) { family in
                    Text(family.title).tag(family)
                }
            }
            .pickerStyle(.segmented)
            .accessibilityIdentifier("trioadapt.model")
            Text(setupNote)
                .font(.footnote).foregroundStyle(.secondary)
                .fixedSize(horizontal: false, vertical: true)
            Picker("Änderung", selection: $selection.scenario) {
                ForEach(selection.family.scenarios, id: \.self) { item in
                    Text(item.title).tag(item)
                }
            }
            .pickerStyle(.menu)
            .labelsHidden()
            .font(.title3.weight(.semibold))
            .accessibilityLabel("Änderung des simulierten Bedarfs")
            .accessibilityIdentifier("trioadapt.scenario")
            ViewThatFits(in: .horizontal) {
                HStack { profilePicker
                    Spacer()
                    seedPicker }
                VStack(alignment: .leading) { profilePicker
                    seedPicker }
            }
            Divider()
            Toggle("Eingriffsregel simulieren", isOn: Binding(
                get: { selection.policy == .standard },
                set: { selection.policy = $0 ? .standard : .fixed }
            ))
                .accessibilityIdentifier("trioadapt.review")
            Text(
                selection.policy == .fixed
                    ? "Das Ausgangsprofil bleibt fest. Die automatischen Reaktionen des jeweiligen Reglers bleiben aktiv."
                    : "Eine feste Regel prüft jeden Tag die letzten 24 Stunden. Gezählt werden ausgeführte Änderungen im Modell."
            )
            .font(.footnote)
            .foregroundStyle(.secondary)
        }
    }

    private var setupNote: String {
        if selection.family == .transfer {
            let time = String(format: "%02d:00", selection.startHour)
            return "TA‑03 · Geänderte Elimination. Jeder Versuchstag beginnt um " + time +
                " Uhr. Die Mahlzeiten folgen der Tagesuhr."
        }
        return "TA‑01 · Veränderte Insulinwirkung. Der Versuchstag beginnt um Mitternacht."
    }

    private var profilePicker: some View {
        Menu {
            Picker("Virtuelles Profil", selection: $selection.subject) {
                ForEach(selection.family.subjects, id: \.self) { number in
                    Text(String(format: "Profil %03d", number)).tag(number)
                }
            }
        } label: {
            Label(String(format: "Profil %03d", selection.subject), systemImage: "square.stack.3d.up")
        }
        .frame(minHeight: 44)
    }

    private var seedPicker: some View {
        Menu {
            Picker("Startwert", selection: $selection.seed) {
                ForEach(selection.family.seeds, id: \.self) { number in
                    Text(String(number)).tag(number)
                }
            }
        } label: {
            Label("Serie " + String(selection.seed), systemImage: "shuffle")
        }
        .frame(minHeight: 44)
    }

    @ViewBuilder private func results(_ adaptive: TrioAdapt.Readout) -> some View {
        let other = comparator == .trio ? model.reference : model.fixed
        let name = comparator == .trio ? "Trio 1.1.0" : "Ohne Lernen"
        AdaptCard {
            Text("Sechs Auswertungstage").font(.headline)
            Text("Ein virtueller Einzelfall nach zwei Einlauftagen. Die Werte gelten nur für diese Simulation.")
                .font(.footnote)
                .foregroundStyle(.secondary)
            Picker("Vergleich mit TrioAdapt", selection: $comparator) {
                Text("Trio 1.1.0").tag(TrioAdapt.Arm.trio)
                Text("Ohne Lernen").tag(TrioAdapt.Arm.ablation)
            }
            .pickerStyle(.segmented)
            AdaptSummaryView(
                primary: adaptive, comparison: other, title: name,
                scenario: selection.scenario, policy: selection.policy, frozen: comparator == .ablation
            )
            if other == nil, comparator == .trio {
                Text("Für diesen Fall liegt noch kein Trio-Lauf vor. Starte die lokale Berechnung unter dem Diagramm.")
                    .font(.footnote)
                    .foregroundStyle(.secondary)
            }
        }
        AdaptTimeline(
            primary: adaptive, comparison: other, otherName: name, scenario: selection.scenario,
            startHour: selection.startHour
        )
        .id("\(selection.subject)-\(selection.seed)-\(selection.scenario.rawValue)-\(selection.policy.rawValue)")
    }

    private var referenceControl: some View {
        AdaptCard {
            Label("Referenz · Trio 1.1.0", systemImage: "cpu")
                .font(.headline)
            if let message = model.message {
                Text(message).font(.footnote).accessibilityLabel("Hinweis. " + message)
            }
            if model.working == .trio {
                ProgressView(value: model.progress) {
                    Text("Trio auf diesem iPhone berechnen")
                } currentValueLabel: {
                    Text(model.progress, format: .percent.precision(.fractionLength(0)))
                }
                Button("Berechnung abbrechen", role: .cancel) { model.stop() }
                    .buttonStyle(.bordered)
            } else if !model.prepared, model.working == nil {
                Button("Erneut versuchen") { model.prepare(selection) }.buttonStyle(.bordered)
            } else {
                if model.reference != nil {
                    Text(
                        model.fromArchive
                            ?
                            "Gespeicherte Referenz aus \(selection.family.code). Beide prädiktiven Varianten wurden hier neu berechnet."
                            : "Alle sichtbaren Verläufe wurden auf diesem iPhone berechnet."
                    )
                    .font(.footnote)
                    .foregroundStyle(.secondary)
                }
                Button {
                    comparator = .trio
                    model.recompute()
                } label: {
                    Label("Trio lokal berechnen", systemImage: "arrow.triangle.2.circlepath")
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, 4)
                }
                .buttonStyle(.borderedProminent)
                .disabled(model.working != nil)
                .accessibilityIdentifier("trioadapt.computeReference")
                Text(
                    "Der Originalalgorithmus rechnet 2 304 Schritte. Das kann mehrere Minuten dauern. Beim Verlassen des Tabs oder Wechsel in den Hintergrund wird die Berechnung beendet."
                )
                .font(.footnote)
                .foregroundStyle(.secondary)
            }
        }
    }

    private var explanation: some View {
        AdaptCard {
            DisclosureGroup("Was wird verglichen?") {
                VStack(alignment: .leading, spacing: 12) {
                    Text(
                        "Alle Arme erhalten dieselben simulierten Mahlzeiten und Sensorfehler. Jeder steuert ein eigenes, rückgekoppeltes Modell."
                    )
                    Text(
                        "TrioAdapt vergleicht die letzten 24 Stunden und die jüngste Achtstundenphase mit dem Vortag. Der Regler ohne Lernen verwendet dieselbe Planung mit festem Bedarfsfaktor."
                    )
                    Text(
                        "Trio verwendet die Swift-Berechnung von v1.1.0 mit Autosens. Ein Vergleich der internen Faktoren misst die Reaktionszeit, keine therapeutische Wirkung."
                    )
                    Text(
                        "Die Zahl der Eingriffe ergibt sich aus der Modellregel. Sie sagt nicht, wie häufig Menschen ihre Einstellungen tatsächlich prüfen würden."
                    )
                }
                .font(.subheadline)
                .padding(.top, 12)
            }
        }
    }
}
