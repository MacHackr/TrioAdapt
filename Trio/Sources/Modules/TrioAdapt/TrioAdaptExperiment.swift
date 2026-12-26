import SwiftUI

/// The bindings address a synthetic case in memory. They have no path to Trio's therapy or device settings.
struct AdaptExperimentSetup: View {
    @Binding var selection: TrioAdapt.Replay

    var body: some View {
        AdaptCard {
            HStack(alignment: .firstTextBaseline) {
                Text("Versuchsaufbau").font(.headline)
                Spacer(minLength: 4)
                Text(selection.isStress ? "TA‑01 · Belastung" : selection.policy == .spaced ? "TA‑05" : selection.family.code)
                    .font(.caption.weight(.semibold))
                    .foregroundStyle(AdaptPalette.adaptive)
            }
            .accessibilityElement(children: .combine)
            experimentPicker
            modelPicker
            scenarioPicker
            ViewThatFits(in: .horizontal) {
                HStack {
                    profilePicker
                    Spacer(minLength: 8)
                    seedPicker
                }
                VStack(alignment: .leading) {
                    profilePicker
                    seedPicker
                }
            }
            Text(modelNote)
                .font(.footnote).foregroundStyle(.secondary)
                .fixedSize(horizontal: false, vertical: true)
            Divider()
            reviewPicker
            if selection.policy == .spaced {
                Toggle("Trio mit fünf Terminen vergleichen", isOn: $selection.dailyTrio)
                    .accessibilityIdentifier("trioadapt.dailyReference")
            }
            Text(reviewNote)
                .font(.footnote).foregroundStyle(.secondary)
                .fixedSize(horizontal: false, vertical: true)
        }
    }

    private var experimentPicker: some View {
        Menu {
            Picker("Lernverfahren", selection: $selection.methodChoice) {
                Text("Erster Entwurf").tag(TrioAdapt.ForecastMode?.none)
                Text("Kombination").tag(Optional(TrioAdapt.ForecastMode.combined))
                Text("Nur Rückkehrschätzung").tag(Optional(TrioAdapt.ForecastMode.reversible))
                Text("Nur Prognosekorrektur").tag(Optional(TrioAdapt.ForecastMode.calibrated))
            }
        } label: {
            AdaptPickerLabel(title: "Verfahren", value: methodName)
        }
        .accessibilityIdentifier("trioadapt.method")
    }

    private var methodName: String {
        switch selection.method {
        case nil: return "Erster Entwurf"
        case .combined: return "Kombination"
        case .calibrated: return "Nur Prognosekorrektur"
        case .reversible: return "Nur Rückkehrschätzung"
        }
    }

    private var modelPicker: some View {
        Menu {
            Picker("Modellgruppe", selection: $selection.family) {
                ForEach(TrioAdapt.Replay.Family.allCases, id: \.self) { family in
                    Text(family.title + " · " + family.code).tag(family)
                }
            }
        } label: {
            AdaptPickerLabel(title: "Modell", value: selection.family.title)
        }
        .accessibilityIdentifier("trioadapt.model")
    }

    private var scenarioPicker: some View {
        Menu {
            Picker("Simulierte Änderung", selection: $selection.scenarioChoice) {
                ForEach(selection.family.scenarios, id: \.self) { item in
                    Text(item.title).tag(item)
                }
            }
        } label: {
            AdaptPickerLabel(title: "Szenario", value: selection.scenario.title)
        }
        .accessibilityIdentifier("trioadapt.scenario")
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
        .accessibilityIdentifier("trioadapt.profile")
    }

    @ViewBuilder private var seedPicker: some View {
        let name = "Serie " + String(selection.seed)
        if selection.availableSeeds.count == 1 {
            Text(name).font(.subheadline).foregroundStyle(.secondary)
        } else {
            Menu {
                Picker("Startwert", selection: $selection.seed) {
                    ForEach(selection.availableSeeds, id: \.self) { number in
                        Text(String(number)).tag(number)
                    }
                }
            } label: {
                Label(name, systemImage: "shuffle")
            }
            .frame(minHeight: 44)
            .accessibilityIdentifier("trioadapt.seed")
        }
    }

    private var modelNote: String {
        let time = TrioAdapt.DisplayDay(0, startMinute: selection.startMinute).clockLabel(at: 0)
        switch selection.family {
        case .primary:
            return selection.isStress
                ? "Belastungsversuch mit festem Profil. Beginn um Mitternacht."
                : "Veränderte Insulinwirkung. Der Versuchstag beginnt um Mitternacht."
        case .transfer:
            return "Veränderte Insulinelimination. Tagesbeginn um " + time + " Uhr."
        case .validation:
            return "Acht weitere künstliche Hovorka-Profile. Tagesbeginn um " + time + " Uhr."
        }
    }

    @ViewBuilder private var reviewPicker: some View {
        if selection.isStress {
            Label("Festes Profil", systemImage: "lock")
        } else {
            Menu {
                Picker("Prüftermine", selection: $selection.policy) {
                    ForEach(selection.reviewChoices, id: \.self) { item in
                        Text(title(item)).tag(item)
                    }
                }
            } label: {
                AdaptPickerLabel(title: "Prüfregel", value: title(selection.policy))
            }
            .accessibilityIdentifier("trioadapt.review")
        }
    }

    private func title(_ policy: TrioAdapt.ReviewPolicy) -> String {
        switch policy {
        case .fixed: return "Festes Profil"
        case .spaced: return "Zwei Termine"
        default: return "Fünf Termine"
        }
    }

    private var reviewNote: String {
        switch selection.policy {
        case .fixed:
            return "Keine Profiländerung. Die automatische Reaktion des Reglers bleibt aktiv."
        case .spaced:
            return "Prüfungen nach 48 und 96 Stunden. Die Regel sieht jeweils nur die letzten 24 Stunden. Weniger Termine können mehr Tiefs bedeuten."
        default:
            return "Vor Tag 2 bis 6 prüft eine feste Modellregel die letzten 24 Stunden. Nur tatsächliche Änderungen zählen als Eingriffe."
        }
    }
}

struct AdaptPickerLabel: View {
    let title: String
    let value: String

    var body: some View {
        HStack(spacing: 8) {
            ViewThatFits(in: .horizontal) {
                HStack {
                    Text(title).foregroundStyle(.secondary)
                    Spacer(minLength: 8)
                    Text(value).fontWeight(.medium)
                }
                VStack(alignment: .leading, spacing: 4) {
                    Text(title).font(.caption).foregroundStyle(.secondary)
                    Text(value).fontWeight(.medium)
                        .multilineTextAlignment(.leading)
                        .fixedSize(horizontal: false, vertical: true)
                }
                .frame(maxWidth: .infinity, alignment: .leading)
            }
            Image(systemName: "chevron.up.chevron.down").font(.caption).accessibilityHidden(true)
        }
        .frame(minHeight: 44)
        .contentShape(Rectangle())
        .accessibilityElement(children: .combine)
    }
}
