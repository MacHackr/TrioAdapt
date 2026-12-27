import SwiftUI

/// The bindings address a synthetic case in memory. They have no path to Trio's therapy or device settings.
struct AdaptExperimentSetup: View {
    @Binding var selection: TrioAdapt.Replay

    var body: some View {
        AdaptCard {
            HStack(alignment: .firstTextBaseline) {
                Text("Versuchsaufbau").font(.headline)
                Spacer(minLength: 4)
                Text(selection.studyName)
                    .font(.caption.weight(.semibold))
                    .foregroundStyle(AdaptPalette.adaptive)
            }
            .accessibilityElement(children: .combine)
            experimentPicker
            if selection.procedure.infersChange {
                Text(
                    "Das Modell schätzt stündlich, ob ein Startfehler, ein kurzer oder ein anhaltender Wechsel zu den bisherigen Messungen passt. Die Kurve zeigt seine letzte vollständige Schätzung."
                )
                .font(.footnote).foregroundStyle(.secondary)
                .fixedSize(horizontal: false, vertical: true)
                if selection.procedure == .regimeMemory {
                    Text("Zusätzlich fließen frühere virtuelle Mahlzeiten in die Mahlzeitenregel ein.")
                        .font(.footnote).foregroundStyle(.secondary)
                }
            }
            if selection.procedure == .deferral {
                deferralControllerPicker
                Text(
                    "Zehn Minuten vor der Tagesgrenze prüft das Modell, ob eine Profiländerung noch möglich ist. Einmal darf es eine solche Prüfung auslassen. Die Entscheidung verwendet nur die bisherigen Messwerte."
                )
                .font(.footnote).foregroundStyle(.secondary)
                .fixedSize(horizontal: false, vertical: true)
            }
            if selection.procedure == .notice {
                noticeControllerPicker
                Text(
                    "TrioAdapt plant sechs Stunden vorher. Zehn Minuten vor der Tagesgrenze ergänzt die Simulation einen Termin, falls eine Profiländerung noch möglich ist."
                )
                .font(.footnote).foregroundStyle(.secondary)
            }
            if selection.procedure == .memory {
                Text(
                    "Die Simulation nutzt frühere Mahlzeiten und die aktuelle Messfolge. Die Vergleichsregeln trennen den Beitrag der Erinnerung von einer pauschalen Änderung."
                )
                .font(.footnote).foregroundStyle(.secondary)
            }
            if selection.procedure == .gaps {
                gapPicker
                Text(
                    "Alle Regler sehen dieselben Lücken. TrioAdapt gewichtet unvollständige Stunden nach den vorliegenden Messungen. Fehlende Werte bleiben leer."
                )
                .font(.footnote).foregroundStyle(.secondary)
            }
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
            Picker("Lernverfahren", selection: $selection.procedureChoice) {
                ForEach(availableProcedures, id: \.self) { item in
                    Text(item.title).tag(item)
                }
            }
        } label: {
            AdaptPickerLabel(title: "Verfahren", value: selection.procedure.title)
        }
        .accessibilityIdentifier("trioadapt.method")
    }

    private var availableProcedures: [TrioAdapt.Replay.Procedure] {
        TrioAdapt.Replay.Procedure.allCases.filter { $0 != .deferral || TrioAdapt.DeferralScore.selected != nil }
    }

    private var deferralControllerPicker: some View {
        Menu {
            Picker("Regler für den Prüfaufschub", selection: $selection.deferralController) {
                ForEach(selection.deferralControllers, id: \.self) { item in
                    Text(controllerTitle(item)).tag(item)
                }
            }
        } label: {
            AdaptPickerLabel(title: "Regler", value: controllerTitle(selection.deferralController))
        }
        .accessibilityIdentifier("trioadapt.deferralController")
    }

    private func controllerTitle(_ controller: TrioAdapt.DeferralController) -> String {
        switch controller {
        case .adapt: return "Erster Entwurf"
        case .combined: return "Kombination"
        case .memory: return "Mahlzeitengedächtnis"
        }
    }

    private var noticeControllerPicker: some View {
        Menu {
            Picker("Regler für die Terminplanung", selection: $selection.noticeController) {
                Text("Mahlzeitengedächtnis").tag(TrioAdapt.Coordination.memory)
                Text("Kombination").tag(TrioAdapt.Coordination.combined)
            }
        } label: {
            AdaptPickerLabel(
                title: "Regler",
                value: selection.noticeController == .memory ? "Mahlzeitengedächtnis" : "Kombination"
            )
        }
        .accessibilityIdentifier("trioadapt.noticeController")
    }

    private var gapPicker: some View {
        Menu {
            Picker("Messausfälle", selection: $selection.gapPattern) {
                ForEach(TrioAdapt.GapSchedule.allCases, id: \.self) { item in
                    Text(item.title).tag(item)
                }
            }
        } label: {
            AdaptPickerLabel(title: "Messausfälle", value: selection.gapPattern.title)
        }
        .accessibilityIdentifier("trioadapt.gapPattern")
    }

    private var modelPicker: some View {
        Menu {
            Picker("Modellgruppe", selection: $selection.family) {
                ForEach(selection.families, id: \.self) { family in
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
                ForEach(selection.availableScenarios, id: \.self) { item in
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
        let name = selection.seedTitle(selection.seed)
        if selection.availableSeeds.count == 1 {
            Text(name).font(.subheadline).foregroundStyle(.secondary)
        } else {
            Menu {
                Picker(selection.family == .offset ? "Startabweichung" : "Messreihe", selection: $selection.seed) {
                    ForEach(selection.availableSeeds, id: \.self) { number in
                        Text(selection.seedTitle(number)).tag(number)
                    }
                }
            } label: {
                Label(name, systemImage: selection.family == .offset ? "slider.horizontal.3" : "shuffle")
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
        case .coordination:
            return "Acht nach der Verfahrenswahl erzeugte Modellprofile. Tagesbeginn um " + time + " Uhr."
        case .offset:
            return "Vier Modelle mit je zwei Startprofilen vor Rundung. Mahlzeiten und Messfehler bleiben je Modell gleich. Tagesbeginn um " +
                time + " Uhr."
        }
    }

    @ViewBuilder private var reviewPicker: some View {
        if selection.procedure == .notice || selection.procedure == .deferral {
            Label("Fünf mögliche Prüfzeitpunkte", systemImage: "calendar.badge.clock")
        } else if selection.reviewChoices.count == 1 {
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
        if selection.procedure == .deferral {
            return "Die erste geeignete Gelegenheit verbraucht die Entscheidung, auch wenn der Termin stattfindet. Erst am Ende der sechs Tage lässt sich zählen, ob eine Änderung entfiel."
        }
        if selection.procedure == .notice {
            return "Die Tagesregel bleibt gleich. Der Versuch zählt eingeplante und kurzfristige Termine. Alle Angaben gelten nur im Modell. Es werden keine Mitteilungen versendet."
        }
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
