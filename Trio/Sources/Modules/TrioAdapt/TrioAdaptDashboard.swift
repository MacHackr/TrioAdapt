import SwiftUI
import Swinject

/// A tab of the existing Home view, using Trio's current resolver, services and navigation.
struct TrioAdaptDashboard: View {
    private enum Page: Hashable { case model, cohort, devices }

    let resolver: Resolver
    @Environment(\.scenePhase) private var phase
    @State private var page: Page = .model
    @State private var setup = TrioAdapt.ReplaySetup()
    @State private var model = TrioAdaptComparison()
    @State private var cohorts = TrioAdaptCohorts()
    @State private var cohortFamily = TrioAdapt.Replay.Family.primary
    private var selection: TrioAdapt.Replay { setup.trial }
    private var comparator: TrioAdapt.Arm { setup.comparator }

    var body: some View {
        ScrollViewReader { reader in
            content
                .onChange(of: page) { _, _ in
                    reader.scrollTo("trioadapt.top", anchor: .top)
                }
        }
    }

    private var content: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                AdaptHeader().id("trioadapt.top")
                Picker("Prüfbereich", selection: $page) {
                    Text("Einzelfall").tag(Page.model)
                    Text("Gruppe").tag(Page.cohort)
                    Text("Geräte").tag(Page.devices)
                }
                .pickerStyle(.segmented)
                if page == .model {
                    AdaptGuidedReplay(setup: $setup)
                    AdaptExperimentSetup(selection: $setup.trial)
                    if selection == model.choice, let adaptive = model.adaptive {
                        results(adaptive)
                    } else if model.working != nil {
                        ProgressView("Virtuelle Verläufe berechnen …")
                            .frame(maxWidth: .infinity, minHeight: 160)
                    }
                    referenceControl
                    explanation
                } else if page == .cohort {
                    AdaptCohortView(model: cohorts, family: $cohortFamily) { key in
                        setup.dismiss()
                        setup.trial = key.trial
                        setup.comparator = .trio
                        // Reopen the exact archive used by the group even after a local reference check.
                        model.prepare(key.trial)
                        page = .model
                    }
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
        .onDisappear {
            model.stop()
            cohorts.stop()
        }
        .onChange(of: comparator) { _, value in
            if let current = model.jointArm, current != value { model.stop() }
        }
        .onChange(of: selection) { _, choice in
            if page == .model, model.choice != choice { model.prepare(choice) }
        }
        .onChange(of: page) { _, next in
            if next != .cohort { cohorts.stop() }
            if next == .model { resumeComparison() } else { model.stop() }
        }
        .onChange(of: phase) { _, state in
            if state == .background {
                model.stop()
                cohorts.stop()
            }
            if state == .active { resumeComparison() }
        }
    }

    private func resumeComparison() {
        if page == .model, model.choice != selection || (model.working == nil && !model.prepared) {
            model.prepare(selection)
        }
    }

    @ViewBuilder private func results(_ adaptive: TrioAdapt.Readout) -> some View {
        let other = model.result(comparator)
        let name = selection.title(for: comparator)
        let otherPolicy = selection.policy(for: comparator)
        AdaptCard {
            Text("Sechs Auswertungstage").font(.headline)
            Text("Ein virtueller Einzelfall nach zwei Einlauftagen. Die Werte gelten nur für diese Simulation.")
                .font(.footnote)
                .foregroundStyle(.secondary)
            Menu {
                Picker("Vergleich mit TrioAdapt", selection: $setup.comparator) {
                    ForEach(selection.comparators, id: \.self) { arm in
                        Text(selection.title(for: arm)).tag(arm)
                    }
                }
            } label: {
                AdaptPickerLabel(title: "Vergleich", value: name)
            }
            .accessibilityIdentifier("trioadapt.comparator")
            if let note = selection.regimeNote(for: comparator) ?? selection.deferralNote(for: comparator) {
                Text(note).font(.footnote).foregroundStyle(.secondary)
                    .fixedSize(horizontal: false, vertical: true)
            } else if selection.procedure == .notice {
                Text(noticeComparison)
                    .font(.footnote).foregroundStyle(.secondary)
            } else if comparator == .daily {
                Text("Gleiches Lernverfahren mit fünf statt zwei Prüfterminen.")
                    .font(.footnote).foregroundStyle(.secondary)
            } else if selection.policy != otherPolicy {
                Text("TrioAdapt mit zwei gegen Trio 1.1.0 mit fünf Prüfterminen.")
                    .font(.footnote).foregroundStyle(.secondary)
            }
            AdaptSummaryView(
                primary: adaptive, comparison: other, title: name,
                scenario: selection.scenario, policy: selection.policy, comparisonArm: comparator,
                comparisonPolicy: otherPolicy
            )
            if other == nil, comparator == .trio {
                Text("Für diesen Fall liegt noch kein Trio-Lauf vor. Starte die lokale Berechnung unter dem Diagramm.")
                    .font(.footnote)
                    .foregroundStyle(.secondary)
            }
        }
        if selection.policy != .fixed {
            AdaptInspectionView(
                primary: adaptive, comparison: other, otherName: name,
                policy: selection.policy, otherPolicy: otherPolicy,
                compareDeadlines: selection.supportsCertainty(with: comparator)
            )
        }
        if selection.procedure == .deferral, comparator == .bound, let other {
            AdaptDeferralView(learned: adaptive, reachable: other)
        }
        AdaptTimeline(
            primary: adaptive, comparison: other, otherName: name, scenario: selection.scenario,
            startMinute: selection.startMinute
        )
        .id(
            "\(selection.subject)-\(selection.seed)-\(selection.scenario.rawValue)-\(selection.policy.rawValue)-\(selection.procedure.rawValue)-\(selection.gapPattern.rawValue)-\(selection.noticeController.rawValue)-\(selection.deferralController.rawValue)"
        )
        if selection.supportsPool {
            AdaptPoolView(trial: selection, first: adaptive, reference: model.reference)
        }
        if selection.supportsBands {
            AdaptBandView(trial: selection, first: adaptive, reference: model.reference)
        }
        if selection.undisturbed != nil {
            AdaptPairedView(model: model, comparator: comparator)
                .id("\(selection.subject)-\(selection.seed)-\(selection.scenario.rawValue)-\(selection.procedure.rawValue)")
        }
        if !selection.jointScenarios(with: comparator).isEmpty {
            AdaptJointView(model: model, comparator: comparator)
                .id(comparator)
        }
    }

    private var noticeComparison: String {
        switch comparator {
        case .trio:
            return "Trio 1.1.0 mit fünf Terminen. Regler und Terminwahl unterscheiden sich gleichzeitig."
        case .bound:
            return "Die Vergleichsregel wartet bis zehn Minuten vor der Tagesgrenze. Das vermeidet frühe Termine ohne spätere Änderung, erfordert aber kurzfristige Prüfungen."
        case .unlocked:
            return "Die einfache Regel lässt nur gesperrte Termine aus. Sie zeigt, was eine Vorhersage zusätzlich einspart."
        case .late,
             .noticeOnly:
            return "Die erste Vorlaufregel hält mangels Beispielen jeden ungesperrten Termin offen. Auch die ursprüngliche Zusatzprüfung ändert daran nichts."
        case .spacedControl:
            return "Zwei feste Termine nach 48 und 96 Stunden. Ausgelassene Änderungsanlässe können den Glukoseverlauf verändern."
        default:
            return "Gleicher Regler mit fünf Terminen. Wenn die Terminwahl alle Änderungen erhält, sind die Glukosekurven deckungsgleich."
        }
    }

    private var referenceControl: some View {
        AdaptCard {
            Label("Referenz · Trio 1.1.0", systemImage: "cpu")
                .font(.headline)
            if let message = model.message {
                Text(message).font(.footnote).accessibilityLabel("Hinweis. " + message)
            }
            if let audit = model.audit {
                AdaptReferenceAudit(report: audit, startMinute: model.choice.startMinute)
            }
            if model.measuring || model.jointArm != nil {
                Text("Die Gegenprobe wird gerade berechnet.").font(.footnote).foregroundStyle(.secondary)
            } else if model.working == .trio {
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
                            "Gespeicherte Referenz aus \(selection.referenceChoice.archiveCode). Die prädiktiven Varianten wurden lokal berechnet."
                            : "Alle sichtbaren Verläufe wurden auf diesem iPhone berechnet."
                    )
                    .font(.footnote)
                    .foregroundStyle(.secondary)
                }
                Button {
                    setup.comparator = .trio
                    model.recompute()
                } label: {
                    Label("Trio lokal berechnen", systemImage: "arrow.triangle.2.circlepath")
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, 4)
                }
                .buttonStyle(.borderedProminent)
                .disabled(model.working != nil)
                .accessibilityIdentifier("trioadapt.computeReference")
                if selection.procedure == .gaps {
                    Text("Für diesen Versuch wird nur eine lokal berechnete Referenz mit denselben Messausfällen verwendet.")
                        .font(.footnote).foregroundStyle(.secondary)
                }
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
                        "Der erste Entwurf vergleicht die letzten 24 Stunden und die jüngste Achtstundenphase mit dem Vortag. Die Variante ohne Lernen verwendet den ersten Planer mit festem Bedarfsfaktor."
                    )
                    Text(
                        "Die Kombination vergleicht einzelne Stunden mit dem Vortag und korrigiert wiederkehrende Prognosefehler. Beide Erweiterungen lassen sich einzeln wählen."
                    )
                    Text(
                        "Beim Versuch mit Vorlauf wird nur ein Modelltermin ausgelassen, für den bei keiner möglichen Vervollständigung der Messfolge eine Änderung zulässig wäre. Diese Grenze gilt ausschließlich für die programmierte Tagesregel."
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
