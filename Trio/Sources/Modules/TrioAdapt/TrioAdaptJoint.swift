import SwiftUI

/// A deliberate, separate calculation. It cannot change the active comparison or its clocks.
struct AdaptJointView: View {
    let model: TrioAdaptComparison
    let comparator: TrioAdapt.Arm

    private var name: String { model.choice.title(for: comparator) }
    private var local: Bool { comparator == .trio && !model.fromArchive }
    private var startsUp: Bool { model.choice.scenario == .up || model.choice.scenario == .pulseUp }

    var body: some View {
        AdaptCard {
            Label("Gelingt beides im selben Fall?", systemImage: "arrow.up.arrow.down.circle")
                .font(.headline)
            Text(
                "Weniger Profiländerungen und keine schlechteren Glukosezeiten. Die Gegenprobe vergleicht Anstieg und Abfall bei demselben Profil und Startwert."
            )
            .font(.footnote).foregroundStyle(.secondary)
            .fixedSize(horizontal: false, vertical: true)
            if let report = model.jointResults[comparator] {
                AdaptJointDetail(report: report, name: name, startsUp: startsUp)
            } else if model.jointArm == comparator {
                ProgressView("Beide Richtungen prüfen", value: model.progress)
                Button("Berechnung abbrechen", role: .cancel) { model.stop() }
                    .buttonStyle(.bordered)
            } else if model.result(comparator) != nil {
                if model.jointFailure == comparator {
                    Label("Die acht Verläufe konnten nicht gemeinsam geprüft werden.", systemImage: "exclamationmark.triangle")
                        .font(.subheadline)
                }
                Text(origin).font(.footnote).foregroundStyle(.secondary)
                    .fixedSize(horizontal: false, vertical: true)
                Button {
                    model.compareDirections(with: comparator)
                } label: {
                    Label("Beide Richtungen prüfen", systemImage: "arrow.left.arrow.right")
                        .frame(maxWidth: .infinity, minHeight: 34)
                }
                .buttonStyle(.bordered)
                .disabled(model.working != nil || !model.prepared)
                .accessibilityIdentifier("trioadapt.joint.compare")
            } else {
                Text("Für den Vergleich fehlt noch die Referenz. Sie lässt sich unten lokal berechnen.")
                    .font(.footnote).foregroundStyle(.secondary)
            }
        }
    }

    private var origin: String {
        if local {
            return "Vier zusätzliche Trio-Läufe rechnen auf dem iPhone. Sie können zusammen deutlich länger als ein einzelner Lauf dauern."
        }
        if comparator == .trio {
            return "Vier neue TrioAdapt-Läufe und vier gespeicherte Trio-Verläufe. Die Prüfung umfasst je ein festes und ein täglich geprüftes Profil."
        }
        return "Acht lokale Verläufe. Vergleich mit „" + name + "“ bei festem und täglich geprüftem Profil."
    }
}

struct AdaptJointDetail: View {
    typealias Study = TrioAdapt.JointOutcome
    let report: Study
    let name: String
    @State private var rising: Bool

    init(report: Study, name: String, startsUp: Bool) {
        self.report = report
        self.name = name
        _rising = State(initialValue: startsUp)
    }

    private var active: Study.Direction { rising ? report.rise : report.fall }
    private var duration: String { report.rise.scenario == .pulseUp ? "24 Stunden" : "Dauerhafte Änderung" }

    var body: some View {
        VStack(alignment: .leading, spacing: 14) {
            Text(report.meets ? "Alle Bedingungen in beiden Richtungen erfüllt" : "Gemeinsames Ziel verfehlt")
                .font(.subheadline.weight(.semibold))
            Text(duration + " · " + (report.archived ? "Trio aus dem Archiv" : "Lokal berechnet"))
                .font(.caption).foregroundStyle(.secondary)
            Picker("Bedarfsrichtung", selection: $rising) {
                Text("Anstieg").tag(true)
                Text("Abfall").tag(false)
            }
            .pickerStyle(.segmented)
            .accessibilityIdentifier("trioadapt.joint.direction")
            Label(
                active.meets ? "Sieben Bedingungen erfüllt" : "Mindestens eine Bedingung verfehlt",
                systemImage: active.meets ? "checkmark.circle" : "exclamationmark.circle"
            )
            .font(.subheadline.weight(.medium))
            Text(
                "TrioAdapt minus „" + name +
                    "“. Mehr Zielzeit ist günstiger. Unter den beiden unteren Grenzen ist weniger Zeit günstiger."
            )
            .font(.footnote).foregroundStyle(.secondary)
            .fixedSize(horizontal: false, vertical: true)
            block("Festes Profil", active.fixed)
            block("Tägliche Prüfung", active.reviewed)
            metric(
                "Profiländerungen",
                "\(active.reviewed.edits) / \(active.reviewed.referenceEdits)",
                favorable: active.fewer
            )
            if active.reviewed.referenceEdits == 0 {
                Text("Die Vergleichsregel änderte das Profil kein einziges Mal. Eine Einsparung war damit ausgeschlossen.")
                    .font(.footnote).foregroundStyle(.secondary)
            } else {
                Text("Links steht die Zahl der Änderungen bei TrioAdapt, rechts die des Vergleichs.")
                    .font(.footnote).foregroundStyle(.secondary)
            }
            Divider()
            Text("Blick auf die Einzeltage").font(.subheadline.weight(.semibold))
            Text(dayNote)
                .font(.footnote)
                .fixedSize(horizontal: false, vertical: true)
            Text(
                "Die Hauptbedingungen gelten für die sechs Tage zusammen. Die Anzeige prüft synthetische Sensorwerte. Modellplasma und zusätzliche Kriterien werden in der Studie getrennt ausgewertet."
            )
            .font(.footnote).foregroundStyle(.secondary)
            .fixedSize(horizontal: false, vertical: true)
        }
    }

    private var dayNote: String {
        let days = active.failuresByDay
        if days.isEmpty {
            return "An allen sechs Tagen blieben die drei Glukosebedingungen unter beiden Prüfregeln erfüllt."
        }
        let list = days.map { String($0) }.joined(separator: ", ")
        if days.count == 1 { return "An Tag " + list + " verschlechterte sich mindestens eine Glukosezeit." }
        return "An folgenden Tagen verschlechterte sich mindestens eine Glukosezeit · " + list
    }

    private func block(_ title: String, _ pair: Study.Pair) -> some View {
        VStack(alignment: .leading, spacing: 8) {
            Text(title).font(.subheadline.weight(.semibold))
            metric("70–180 mg/dl", signed(pair.glucose.inRange), favorable: pair.glucose.inRange >= 0)
            metric("Unter 70 mg/dl", signed(pair.glucose.low), favorable: pair.glucose.low <= 0)
            metric("Davon unter 54 mg/dl", signed(pair.glucose.veryLow), favorable: pair.glucose.veryLow <= 0)
        }
    }

    private func metric(_ title: String, _ value: String, favorable: Bool) -> some View {
        HStack(alignment: .firstTextBaseline, spacing: 8) {
            Image(systemName: favorable ? "checkmark.circle" : "exclamationmark.triangle")
                .foregroundStyle(favorable ? AdaptPalette.adaptive : Color.primary)
                .accessibilityHidden(true)
            LabeledContent(title, value: value)
        }
        .font(.subheadline).monospacedDigit()
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(title + ", " + value + (favorable ? ", Bedingung erfüllt" : ", Bedingung verfehlt"))
    }

    private func signed(_ amount: Int) -> String {
        (amount > 0 ? "+" : "") + String(amount) + " min"
    }
}
