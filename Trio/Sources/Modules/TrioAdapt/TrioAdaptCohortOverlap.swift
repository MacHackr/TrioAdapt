import SwiftUI

struct AdaptCohortOverlap: View {
    let group: TrioAdapt.Cohort
    let subject: Int?
    @State private var pulse = false

    var body: some View {
        DisclosureGroup {
            VStack(alignment: .leading, spacing: 10) {
                Text(
                    "Jeder Fall verbindet ein Profil und eine Reizfolge über beide Richtungen. Geprüft werden dieselben sieben Bedingungen je Richtung."
                )
                .foregroundStyle(.secondary)
                Picker("Dauer der Bedarfsänderung", selection: $pulse) {
                    Text("Dauerhaft").tag(false)
                    Text("Ein Tag").tag(true)
                }
                .pickerStyle(.segmented)
                .accessibilityIdentifier("trioadapt.group.overlap.duration")
                if let result = group.overlap(pulse: pulse, subject: subject) {
                    Text("\(result.both) von \(result.cases) Fällen erfüllen alle 14 Bedingungen")
                        .font(.subheadline.weight(.semibold))
                        .monospacedDigit()
                        .accessibilityIdentifier("trioadapt.group.overlap.both")
                    amount("Nur beim Anstieg", result.upOnly)
                    amount("Nur beim Abfall", result.downOnly)
                    amount("In keiner Richtung", result.neither)
                    Text(
                        "Nur in \(result.referenceBoth) von \(result.cases) Fällen ändert Trio das Profil in beiden Richtungen. Wo Trio schon ohne Änderung auskommt, lässt sich keine mehr einsparen."
                    )
                    .foregroundStyle(.secondary)
                    if pulse {
                        Text(
                            "Die eintägigen Störungen werden über alle sechs Auswertungstage beurteilt. Sie zählen nicht zu den Hauptkriterien oben."
                        )
                        .foregroundStyle(.secondary)
                    }
                } else {
                    Text("Für diese Auswahl fehlen vollständige Fallpaare.")
                }
            }
            .font(.footnote)
            .padding(.top, 8)
            .fixedSize(horizontal: false, vertical: true)
        } label: {
            Text("Wie oft gelingt beides im selben Fall?")
                .font(.subheadline.weight(.medium))
                .fixedSize(horizontal: false, vertical: true)
        }
        .accessibilityIdentifier("trioadapt.group.overlap")
    }

    private func amount(_ name: String, _ count: Int) -> some View {
        LabeledContent(name) { Text("\(count)").monospacedDigit().fontWeight(.medium) }
            .accessibilityElement(children: .combine)
    }
}
