import SwiftUI

/// Same deadline for both daily records. This view never requests a calculation from the APS.
struct AdaptCertaintyView: View {
    private typealias Report = TrioAdapt.ReviewCertainty
    private typealias Lead = Report.Lead

    let primary: TrioAdapt.Readout
    let comparison: TrioAdapt.Readout
    let otherName: String
    @State private var expanded: Bool
    @State private var lead: Lead = .ten
    @State private var selected = 1

    init(primary: TrioAdapt.Readout, comparison: TrioAdapt.Readout, otherName: String, expanded: Bool = false) {
        self.primary = primary
        self.comparison = comparison
        self.otherName = otherName
        _expanded = State(initialValue: expanded)
    }

    var body: some View {
        DisclosureGroup(isExpanded: $expanded) {
            if expanded {
                if let first = try? Report(primary, policy: .standard),
                   let other = try? Report(comparison, policy: .standard)
                {
                    results(first, other)
                } else {
                    Text("Für den Vorlaufvergleich fehlen zwei vollständige tägliche Prüfverläufe.")
                        .font(.footnote)
                }
            }
        } label: {
            Text("Gleicher Vorlauf für beide")
                .font(.subheadline)
                .fixedSize(horizontal: false, vertical: true)
        }
        .accessibilityIdentifier("trioadapt.review.deadline")
    }

    private func results(_ first: Report, _ other: Report) -> some View {
        VStack(alignment: .leading, spacing: 12) {
            Text("Wie früh muss ein Termin feststehen? Jeder noch mögliche Eingriff der Modellregel erfordert ein Angebot.")
            Picker("Vorlauf", selection: $lead) {
                ForEach(Lead.allCases, id: \.self) { item in
                    Text(label(item)).tag(item)
                }
            }
            .pickerStyle(.menu)
            .accessibilityIdentifier("trioadapt.review.lead")
            .frame(minHeight: 44)
            .padding(.horizontal, 12)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(AdaptPalette.adaptive.opacity(0.08), in: RoundedRectangle(cornerRadius: 12))
            Text("Angebote bei „\(label(lead))“")
                .font(.subheadline.weight(.semibold))
            count(first, name: "TrioAdapt", color: AdaptPalette.adaptive)
            count(other, name: otherName, color: AdaptPalette.reference)
            Text("Haken für geändert, Kreis für angeboten ohne Änderung, Strich für entfallen.")
                .foregroundStyle(.secondary)
            if let a = first.entries.first(where: { $0.id == selected }),
               let b = other.entries.first(where: { $0.id == selected })
            {
                Text("Prüftag auswählen")
                    .font(.subheadline.weight(.semibold))
                Picker("Prüftag", selection: $selected) {
                    ForEach(1 ... 5, id: \.self) { number in
                        Text("\(number)").tag(number)
                            .accessibilityLabel("Tag \(number)")
                    }
                }
                .pickerStyle(.segmented)
                .accessibilityIdentifier("trioadapt.review.day")
                entry(a, name: "TrioAdapt", color: AdaptPalette.adaptive)
                entry(b, name: otherName, color: AdaptPalette.reference)
            }
            Divider()
            Text(
                "Drei fehlende Werte könnten noch sehr niedrig ausfallen. Bei 15 Minuten Vorlauf bleiben deshalb alle entsperrten Termine nötig. Eine Änderung sperrt den Folgetag."
            )
            Text(
                "Der Vorlauf verändert hier nur die Terminanzeige. Die Simulation prüft weiter am Tagesende. Es werden keine Erinnerungen versendet."
            )
        }
        .font(.footnote)
        .fixedSize(horizontal: false, vertical: true)
        .padding(.top, 8)
    }

    private func count(_ report: Report, name: String, color: Color) -> some View {
        let offers = report.offers(lead)
        return VStack(alignment: .leading, spacing: 6) {
            Text(name)
                .fontWeight(.semibold)
                .foregroundStyle(color)
            HStack(spacing: 5) {
                ForEach(report.entries) { item in
                    let invited = item.options(lead).offer
                    ZStack {
                        RoundedRectangle(cornerRadius: 8)
                            .fill(invited ? color : color.opacity(0.08))
                        Image(systemName: item.changed ? "checkmark" : invited ? "circle" : "minus")
                            .font(.caption.weight(.bold))
                            .foregroundStyle(invited ? Color(uiColor: .systemBackground) : color)
                    }
                    .frame(maxWidth: .infinity, minHeight: 28)
                    .overlay {
                        if item.id == selected {
                            RoundedRectangle(cornerRadius: 9)
                                .stroke(Color.primary, lineWidth: 1.5)
                        }
                    }
                }
            }
            .accessibilityHidden(true)
            Text("\(offers) von 5 angeboten · \(report.edits) geändert")
                .monospacedDigit()
        }
        .accessibilityElement(children: .combine)
    }

    private func entry(_ item: Report.Entry, name: String, color: Color) -> some View {
        let possibilities = item.options(lead)
        return VStack(alignment: .leading, spacing: 3) {
            Text(name).foregroundStyle(color).fontWeight(.semibold)
            if item.locked {
                Text("Sperre nach der letzten Änderung. Kein Angebot.")
            } else {
                if !possibilities.offer {
                    Text("Kein Angebot nötig.")
                } else if possibilities.certain {
                    Text("Angebot nötig. Eine Änderung steht bereits fest.")
                } else {
                    Text("Angebot nötig. Es ist noch offen, ob sich das Profil ändert.")
                }
                Text(resolution(item))
                    .foregroundStyle(.secondary)
                if let known = item.directionMinutes, known > item.certainMinutes {
                    Text("Die Gegenrichtung schied schon \(known) Minuten vorher aus.")
                        .foregroundStyle(.secondary)
                }
            }
        }
        .accessibilityElement(children: .combine)
    }

    private func resolution(_ item: Report.Entry) -> String {
        let when = item.certainMinutes == 0 ? "am Tagesende" : "\(item.certainMinutes) Minuten vorher"
        return item.changed ? "Die Änderung stand \(when) fest." : "Der Verzicht auf eine Änderung stand \(when) fest."
    }

    private func label(_ value: Lead) -> String {
        switch value {
        case .sixHours: return "6 Stunden vorher"
        case .twoHours: return "2 Stunden vorher"
        case .hour: return "1 Stunde vorher"
        case .end: return "Am Tagesende"
        default: return "\(value.rawValue) Minuten vorher"
        }
    }
}
