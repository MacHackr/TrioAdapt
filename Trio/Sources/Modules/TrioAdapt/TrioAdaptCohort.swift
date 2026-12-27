import SwiftUI

struct AdaptCohortView: View {
    private typealias Family = TrioAdapt.Replay.Family
    let model: TrioAdaptCohorts
    @Binding var family: TrioAdapt.Replay.Family
    let open: (TrioAdapt.Cohort.Key) -> Void

    private var count: Int { family.subjects.count * family.seeds.count * 10 }

    var body: some View {
        AdaptCard {
            Text("Vergleich der ganzen Gruppe").font(.headline)
            Picker("Modellgruppe", selection: $family) {
                ForEach(Family.allCases, id: \.self) { item in
                    Text(item.code + " · " + item.title).tag(item)
                }
            }
            .pickerStyle(.menu)
            .accessibilityIdentifier("trioadapt.group.family")
            .onChange(of: family) { _, _ in model.stop() }
            Text(family.cohortProcedure.title + " gegenüber Trio 1.1.0")
                .font(.subheadline.weight(.semibold))
            Text(description)
                .font(.footnote)
                .foregroundStyle(.secondary)
                .fixedSize(horizontal: false, vertical: true)
            if let error = model.error {
                Label(error, systemImage: "exclamationmark.triangle")
                    .font(.subheadline)
            }
            if model.running == family {
                ProgressView(value: Double(model.progress), total: Double(count)) {
                    Text(model.progress == 0 ? "Referenzpakete prüfen …" : "\(model.progress) von \(count) Paaren")
                        .font(.subheadline.monospacedDigit())
                }
                Button("Berechnung abbrechen", role: .cancel) { model.stop() }
                    .buttonStyle(.bordered)
            } else if model.results[family] == nil {
                Button {
                    model.start(family)
                } label: {
                    Label("\(count) Paare berechnen", systemImage: "play.fill")
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, 4)
                }
                .buttonStyle(.borderedProminent)
                .accessibilityIdentifier("trioadapt.group.compute")
                Text("Diese Berechnung kann dauern. Beim Verlassen der Gruppe bricht sie ab.")
                    .font(.footnote).foregroundStyle(.secondary)
            }
            Text(
                "TrioAdapt rechnet auf diesem iPhone. Die vollständigen Trio-Verläufe stammen aus dem mitgelieferten Laborarchiv. Einzelne Referenzen lassen sich im Einzelfall lokal nachrechnen."
            )
            .font(.footnote).foregroundStyle(.secondary)
            .fixedSize(horizontal: false, vertical: true)
        }
        if let result = model.results[family] {
            AdaptCohortResult(group: result, open: open)
                .id(family)
        }
    }

    private var description: String {
        let design: String
        switch family {
        case .primary: design = "Hauptvergleich mit vier Startwerten je Modellprofil."
        case .transfer: design = "Der gleiche erste Entwurf in einer zweiten Modellfamilie mit zwei Startwerten je Profil."
        case .validation: design = "Kombination aus Rückkehrschätzung und Prognosekorrektur in einer neuen Gruppe."
        case .coordination: design = "Hier unterscheidet sich zusätzlich der Umgang mit gemeldeten Mahlzeiten."
        case .offset: design = "Zwei Startabweichungen je Modellprofil teilen sich dieselbe äußere Reizfolge."
        }
        return design + " " + String(family.subjects.count) + " virtuelle Profile, fünf Szenarien und zwei Prüfregeln."
    }
}

struct AdaptCohortResult: View {
    typealias Group = TrioAdapt.Cohort
    let group: Group
    let open: (Group.Key) -> Void
    @State private var subject: Int?
    @State private var scenario = TrioAdapt.Scenario.up
    @State private var policy = TrioAdapt.ReviewPolicy.fixed
    @State private var requested = Group.Measure.tir

    private var checks: [Group.Check] { group.checks(subject: subject) }
    private var measures: [Group.Measure] {
        Group.Measure.allCases.filter { $0.applicable(to: scenario, policy: policy) }
    }

    private var chosen: Group.Measure {
        measures.contains(requested) ? requested : .tir
    }

    var body: some View {
        AdaptCard {
            Text("Dauerhafte Änderungen").font(.headline)
            Picker("Modellprofil", selection: $subject) {
                Text("Alle Profile").tag(nil as Int?)
                ForEach(group.family.subjects, id: \.self) { id in
                    Text(String(format: "Profil %03d", id)).tag(Optional(id))
                }
            }
            .pickerStyle(.menu)
            .accessibilityIdentifier("trioadapt.group.profile")
            let items = checks
            let passed = items.filter { $0.contrast.meets }.count
            Text("\(passed) von \(items.count) Kriterien erfüllt")
                .font(.title3.bold().monospacedDigit())
            Text(
                "Bei Anstieg und Abfall müssen die Zielzeit erhalten bleiben, beide Tiefzeiten gleich bleiben oder sinken und die Zahl der Änderungen abnehmen."
            )
            .font(.footnote)
            .foregroundStyle(.secondary)
            ForEach([TrioAdapt.Scenario.up, .down], id: \.self) { direction in
                criterionStrip(direction, items: items)
            }
            Text(
                "Jedes Zeichen steht für ein Kriterium. Antippen zeigt die zugehörigen Paare. Berechnung mit exakten Anzahlen vor dem Runden, ohne Unsicherheitsintervalle. Alle 14 Kriterien sind gemeinsam erforderlich."
            )
            .font(.footnote)
            .foregroundStyle(.secondary)
            AdaptCohortOverlap(group: group, subject: subject)
            if subject != nil {
                Text("Einzelprofil mit denselben Regeln. Die Aussage über die gesamte Gruppe bezieht sich auf alle Profile.")
                    .font(.footnote.weight(.medium))
            }
        }
        AdaptCohortDeadline(group: group, subject: subject)
        if subject == nil {
            if let grids = group.rules {
                AdaptReviewRules(grids: grids, open: open)
            } else {
                AdaptCard {
                    Text("Tagesgrenzen nicht vergleichbar. Die gemeinsamen Tageswerte stimmen nicht überein.")
                        .font(.subheadline)
                }
            }
        }
        AdaptCard {
            Text("Paare untersuchen").font(.headline)
            Picker("Verlauf", selection: $scenario) {
                ForEach(TrioAdapt.TransferTrial.scenarios, id: \.self) { item in
                    Text(item.title).tag(item)
                }
            }
            .pickerStyle(.menu)
            Picker("Profilprüfung", selection: $policy) {
                Text("Festes Profil").tag(TrioAdapt.ReviewPolicy.fixed)
                Text("Täglich").tag(TrioAdapt.ReviewPolicy.standard)
            }
            .pickerStyle(.segmented)
            Picker("Messgröße", selection: Binding(get: { chosen }, set: { requested = $0 })) {
                ForEach(measures, id: \.self) { item in
                    Text(item.groupTitle).tag(item)
                }
            }
            .pickerStyle(.menu)
            .accessibilityIdentifier("trioadapt.group.measure")
            if let contrast = group.contrast(chosen, scenario: scenario, policy: policy, subject: subject) {
                AdaptCohortContrast(
                    contrast: contrast,
                    twin: group.stableContrast(chosen, scenario: scenario, policy: policy, subject: subject),
                    open: open
                )
            }
        }
    }

    private func criterionStrip(_ direction: TrioAdapt.Scenario, items: [Group.Check]) -> some View {
        let row = items.filter { $0.scenario == direction }
        return VStack(alignment: .leading, spacing: 5) {
            Text(direction.title).font(.subheadline.weight(.semibold))
            ForEach([TrioAdapt.ReviewPolicy.fixed, .standard], id: \.self) { condition in
                let cells = row.filter { $0.policy == condition }
                let title = condition == .fixed ? "Festes Profil" : "Tägliche Prüfung"
                Text(title).font(.caption).foregroundStyle(.secondary)
                HStack(spacing: 4) {
                    ForEach(cells, id: \.contrast.measure) { cell in
                        criterion(cell, title: title)
                    }
                }
            }
        }
    }

    private func criterion(_ check: Group.Check, title: String) -> some View {
        let result = check.contrast
        let selected = check.policy == policy && check.scenario == scenario && result.measure == chosen
        return Button {
            scenario = check.scenario
            policy = check.policy
            requested = result.measure
        } label: {
            VStack(spacing: 4) {
                Image(systemName: result.meets ? "checkmark.circle.fill" : "xmark.circle")
                Text(result.measure.shortGroupTitle)
                    .font(.caption2.weight(.medium))
                    .multilineTextAlignment(.center)
                    .fixedSize(horizontal: false, vertical: true)
            }
            .frame(maxWidth: .infinity, minHeight: 44)
            .padding(.vertical, 5)
            .foregroundStyle(result.meets ? AdaptPalette.adaptive : Color.primary)
            .background(Color.secondary.opacity(0.08), in: RoundedRectangle(cornerRadius: 10))
            .overlay {
                RoundedRectangle(cornerRadius: 10)
                    .stroke(selected ? AdaptPalette.adaptive : .clear, lineWidth: 2)
            }
        }
        .buttonStyle(.plain)
        .accessibilityLabel(check.scenario.title + ", " + title + ", " + result.measure.groupTitle)
        .accessibilityValue(result.meets ? "erfüllt" : "verfehlt")
        .accessibilityAddTraits(selected ? .isSelected : [])
    }
}
