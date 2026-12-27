import SwiftUI

/// A retrospective index within the currently displayed synthetic pair.
/// The parent owns the selected day and cursor, including when comparison arms switch.
struct AdaptLowSpans: View {
    typealias Runs = TrioAdapt.LowSpans

    let primary: TrioAdapt.Readout
    let comparison: TrioAdapt.Readout?
    let primaryTitle, otherName: String
    let index, startMinute: Int
    let jump: (Runs.Position) -> Void
    @State private var threshold = Runs.Threshold.low
    @State private var expanded = false

    var body: some View {
        DisclosureGroup(isExpanded: $expanded) {
            if expanded {
                VStack(alignment: .leading, spacing: 12) {
                    Picker("Niedriger Bereich in mg/dL", selection: $threshold) {
                        ForEach(Runs.Threshold.allCases, id: \.self) { limit in
                            Text("Unter \(limit.rawValue)").tag(limit)
                        }
                    }
                    .pickerStyle(.segmented)
                    Text(
                        "Die Grenze ist in mg/dL angegeben. Je Messung zählen fünf Minuten. Lücken trennen Abschnitte. Über Tagesgrenzen zählen sie weiter."
                    )
                    .font(.footnote).foregroundStyle(.secondary)
                    Text(
                        "Der Sensor und das errechnete Modellplasma können zu verschiedenen Zeiten niedrig sein. Die Balken teilen nur die Zeit auf, in der mindestens eines der beiden Signale niedrig ist."
                    )
                    .font(.caption).foregroundStyle(.secondary)
                    row(primary, name: primaryTitle, color: AdaptPalette.adaptive)
                    if let comparison {
                        Divider()
                        row(comparison, name: otherName, color: AdaptPalette.reference)
                    }
                    Text(
                        "Die Pfeile springen im Diagramm zum vorherigen oder nächsten Abschnitt. Auch einzelne niedrige Werte lassen sich aufrufen."
                    )
                    .font(.caption).foregroundStyle(.secondary)
                }
                .padding(.top, 10)
            }
        } label: {
            Label("Niedrige Werte · 6 Tage", systemImage: "list.bullet")
                .font(.subheadline.weight(.semibold))
        }
    }

    private func row(_ trace: TrioAdapt.Readout, name: String, color: Color) -> some View {
        VStack(alignment: .leading, spacing: 10) {
            AdaptLowRow(
                name: name, color: color, runs: Runs(trace.cgm, threshold: threshold),
                index: index, startMinute: startMinute, missing: trace.cgm[index] == nil, jump: jump
            )
            if let zones = trace.modelZones, let report = TrioAdapt.ZoneOverlap(
                cgm: trace.cgm,
                model: zones,
                threshold: threshold
            ) {
                AdaptOverlap(name: name, report: report, index: index, startMinute: startMinute, jump: jump)
            } else {
                Text("Für diese Anzeigedatei fehlt die Aufteilung nach Modellplasma.")
                    .font(.caption).foregroundStyle(.secondary)
            }
        }
    }
}

struct AdaptLowRow: View {
    typealias Runs = TrioAdapt.LowSpans
    let name: String
    let color: Color
    let runs: Runs
    let index, startMinute: Int
    let missing: Bool
    let jump: (Runs.Position) -> Void

    private var selected: Int? { runs.containing(index) }
    private var earlier: Int? { runs.previous(before: index) }
    private var later: Int? { runs.next(after: index) }

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text(name).font(.subheadline.bold()).foregroundStyle(color)
            if let longest = runs.longest {
                Text("Sensor · \(runs.minutes) min insgesamt")
                Text("Abschnitte ab 15 min · \(runs.episodes)")
                Text("Längster Abschnitt · \(runs.longestMinutes) min")
                    .foregroundStyle(.secondary)
                if let selected {
                    detail(selected)
                } else {
                    Text(missing ? "Messlücke am gewählten Zeitpunkt." : "Der gewählte Messwert liegt nicht unter der Grenze.")
                        .foregroundStyle(.secondary)
                }
                navigation(longest)
            } else {
                Text(runs.observed > 0 ? "Sensor · kein Wert unter der Grenze." : "Keine Sensormesswerte vorhanden.")
            }
        }
        .font(.footnote)
        .monospacedDigit()
        .fixedSize(horizontal: false, vertical: true)
    }

    private func position(_ i: Int) -> Runs.Position {
        Runs.Position(i, startMinute: startMinute)
    }

    private func label(_ i: Int) -> String {
        let p = position(i)
        return "Tag \(p.dayIndex + 1) · \(p.clock)"
    }

    private func detail(_ number: Int) -> some View {
        let span = runs.spans[number]
        return VStack(alignment: .leading, spacing: 5) {
            Text("Abschnitt \(number + 1) von \(runs.spans.count) · \(span.minutes) min")
                .fontWeight(.semibold)
            Text("Beginn · \(label(span.start))")
            if span.start != span.end {
                Text("Letzte Messung · \(label(span.end))")
            }
            Button {
                jump(position(span.nadir))
            } label: {
                Label("Tiefster Wert · \(span.minimum) mg/dL", systemImage: "scope")
                    .frame(minHeight: 44, alignment: .leading)
            }
            .accessibilityLabel("Tiefsten Wert anzeigen, \(name), \(span.minimum) Milligramm pro Deziliter, \(label(span.nadir))")
        }
    }

    private func navigation(_ longest: Int) -> some View {
        HStack(spacing: 8) {
            arrow(earlier, previous: true)
            Button {
                jump(position(runs.spans[longest].start))
            } label: {
                Text("Zum längsten Abschnitt").multilineTextAlignment(.center)
                    .frame(maxWidth: .infinity, minHeight: 44)
            }
            .accessibilityLabel("Zum längsten Abschnitt, \(name), \(runs.longestMinutes) Minuten")
            arrow(later, previous: false)
        }
        .fontWeight(.medium)
        .buttonStyle(.borderless)
    }

    private func arrow(_ target: Int?, previous: Bool) -> some View {
        Button {
            if let target { jump(position(runs.spans[target].start)) }
        } label: {
            Image(systemName: previous ? "chevron.backward" : "chevron.forward")
                .frame(width: 44, height: 44)
                .background(color.opacity(0.10), in: Circle())
        }
        .accessibilityLabel((previous ? "Vorheriger Abschnitt, " : "Nächster Abschnitt, ") + name)
        .disabled(target == nil)
    }
}
