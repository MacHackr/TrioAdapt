import SwiftUI

/// The timeline chooses the most recent completed block. These are model weights in a synthetic world.
struct AdaptRegimeDetail: View {
    let point: TrioAdapt.RegimeHistory.Point
    let day: TrioAdapt.DisplayDay
    @State private var duration = false
    @Environment(\.dynamicTypeSize) private var textSize

    private var clock: String {
        day.clockLabel(at: 5 * (point.step - day.start))
    }

    private var explanation: String {
        switch point.phase {
        case .updated:
            return "Die abgeschlossene Stunde ist in die Schätzung eingeflossen."
        case .missing:
            return "Zu wenige verwertbare Werte. Nur die zeitliche Entwicklung des Modells läuft weiter."
        case .restarted:
            return "Nach sechs unzureichend beobachteten Stunden beginnt das Modell erneut mit seinen Ausgangsannahmen."
        case .edited:
            return "Das virtuelle Profil wurde geändert. Der Faktor ist zurückgesetzt. Die bis dahin gelernte Verteilung bleibt erhalten."
        case .collecting:
            return "Das Modell sammelt Beobachtungen. Erst drei verwertbare Stunden erlauben eine Anpassung."
        }
    }

    var body: some View {
        let weights = point.estimate
        VStack(alignment: .leading, spacing: 12) {
            Text("Modellschätzung um \(clock) Uhr")
                .font(.subheadline.bold()).monospacedDigit()
                .accessibilityAddTraits(.isHeader)
            Text("\(point.observations) von 12 Werten verwertbar. \(explanation)")
                .font(.footnote).foregroundStyle(.secondary)
                .fixedSize(horizontal: false, vertical: true)
            selector
            if duration {
                share("Kurze Änderung", weights.brief, color: AdaptPalette.reference)
                share("Anhaltende Änderung", weights.sustained, color: AdaptPalette.adaptive)
            } else {
                share("Gesunkener Bedarf", weights.down, color: AdaptPalette.reference)
                share("Gestiegener Bedarf", weights.up, color: AdaptPalette.adaptive)
            }
            share("Keine Änderung", weights.neutral, color: .secondary)
            Text(
                duration
                    ?
                    "Die Dauer folgt aus dem bisherigen Verlauf und den zeitlichen Modellannahmen. Das tatsächliche Ende kennt der Filter nicht."
                    : "Die Anteile sind Gewichte möglicher Erklärungen im Modell. Auch ein großer Anteil kann falsch liegen."
            )
            .font(.footnote).foregroundStyle(.secondary)
            .fixedSize(horizontal: false, vertical: true)
        }
    }

    @ViewBuilder private var selector: some View {
        if textSize.isAccessibilitySize {
            picker.pickerStyle(.menu)
        } else {
            picker.pickerStyle(.segmented)
        }
    }

    private var picker: some View {
        Picker("Modellanteile", selection: $duration) {
            Text("Richtung").tag(false)
            Text("Dauer").tag(true)
        }
    }

    private func share(_ label: String, _ amount: Double, color: Color) -> some View {
        let bounded = min(1.0, max(0.0, amount))
        let percent = bounded.formatted(.percent.precision(.fractionLength(1)))
        return VStack(alignment: .leading, spacing: 5) {
            HStack(alignment: .firstTextBaseline, spacing: 12) {
                Text(label).fixedSize(horizontal: false, vertical: true)
                Spacer(minLength: 0)
                Text(percent).fontWeight(.semibold).monospacedDigit().layoutPriority(1)
            }
            .font(.footnote)
            ProgressView(value: bounded)
                .progressViewStyle(.linear).tint(color)
        }
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(label)
        .accessibilityValue(percent)
    }
}
