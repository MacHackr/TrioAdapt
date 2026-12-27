import SwiftUI

struct AdaptBandClock: View {
    private typealias Horizon = TrioAdapt.BandComparison.Horizon
    private typealias Moment = TrioAdapt.BandComparison.Moment
    let pair: TrioAdapt.BandComparison
    @State private var horizon = Horizon.near
    @State private var selectedStep: Int?

    private var series: [Moment] { pair.moments(horizon) }
    private var index: Int {
        let start = selectedStep ?? (TrioAdapt.warmup + horizon.rawValue)
        return series.lastIndex { $0.id <= start } ?? 0
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            Text("Eine Prognose überprüfen").font(.headline)
            Text("Die App zeigt nur Prognosen, für die die spätere Messung ohne Unterbrechung eingetroffen ist.")
                .font(.footnote).foregroundStyle(.secondary)
            Picker("Prognosezeitraum", selection: $horizon) {
                ForEach(Horizon.allCases, id: \.self) { value in
                    Text("\(value.minutes) min").tag(value)
                }
            }
            .pickerStyle(.segmented)
            .accessibilityIdentifier("trioadapt.bands.horizon")
            if !series.isEmpty {
                let point = series[index]
                controls(point)
                AdaptBandReading(point: point)
                if let cell = pair.cell(horizon, event: point.event) {
                    AdaptBandCell(cell: cell)
                }
            } else {
                Text("Für diesen Zeitraum liegt keine vollständig beobachtete Prognose vor.")
                    .font(.footnote)
            }
        }
        .fixedSize(horizontal: false, vertical: true)
    }

    private func relative(_ minutes: Int) -> String {
        if minutes == 0 { return "Beginn der Auswertung" }
        let amount = abs(minutes)
        let time = String(format: "%d h %02d min", amount / 60, amount % 60)
        return time + (minutes < 0 ? " vor Beginn" : " nach Beginn")
    }

    private func step(_ delta: Int) {
        let next = min(series.count - 1, max(0, index + delta))
        selectedStep = series[next].id
    }

    @ViewBuilder private func controls(_ point: Moment) -> some View {
        Text("Prognose \(index + 1) von \(series.count)")
            .font(.subheadline.weight(.semibold))
            .monospacedDigit()
        if series.count > 1 {
            HStack(spacing: 4) {
                Button { step(-1) } label: {
                    Image(systemName: "chevron.left").frame(width: 44, height: 44)
                }
                .disabled(index == 0)
                .accessibilityLabel("Vorherige Prognose")
                Slider(
                    value: Binding(get: { Double(index) }, set: {
                        let position = min(series.count - 1, max(0, Int($0.rounded())))
                        if series.indices.contains(position) { selectedStep = series[position].id }
                    }), in: 0 ... Double(series.count - 1), step: 1
                )
                .accessibilityIdentifier("trioadapt.bands.time")
                .accessibilityLabel("Zeitpunkt der späteren Beobachtung")
                .accessibilityValue(relative(point.elapsed))
                Button { step(1) } label: {
                    Image(systemName: "chevron.right").frame(width: 44, height: 44)
                }
                .disabled(index + 1 >= series.count)
                .accessibilityLabel("Nächste Prognose")
            }
            .buttonStyle(.borderless)
        }
        VStack(alignment: .leading, spacing: 5) {
            Text("Vorhergesagt · \(relative(point.elapsed - horizon.minutes))")
            Text("Gemessen · \(relative(point.elapsed))")
            Text(point.event ? "Meldung in den letzten zwei Stunden" : "Keine kürzliche Meldung")
                .fontWeight(.medium)
            Text("\(point.prediction.support) frühere Ergebnisse in diesem Kontext")
                .foregroundStyle(.secondary)
        }
        .font(.footnote)
        .monospacedDigit()
    }
}

private struct AdaptBandReading: View {
    let point: TrioAdapt.BandComparison.Moment

    private var prediction: TrioAdapt.ForecastBands.Triplet { point.prediction }

    private var result: String {
        if !prediction.ordered { return "Grenzen überkreuzt · Zusatzsuche gesperrt" }
        if point.below { return "Unterhalb der Prognosegrenze" }
        if point.above { return "Oberhalb der Prognosegrenze" }
        return "Innerhalb der Prognosegrenzen"
    }

    private func value(_ x: Double) -> String {
        x.formatted(.number.precision(.fractionLength(1)))
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 7) {
            Text("Späterer Sensorwert · \(point.observed) mg/dL")
                .font(.subheadline.weight(.semibold))
                .foregroundStyle(AdaptPalette.reference)
            if prediction.ordered { strip }
            Text(
                "Untergrenze \(value(prediction.lower)) · Mitte \(value(prediction.middle)) · Obergrenze \(value(prediction.upper))"
            )
            .font(.footnote)
            Text(result).font(.footnote.weight(.medium))
            Text(
                prediction.ordered
                    ?
                    "Balken und Strich zeigen Bereich und Mitte der Vorhersage. Der Punkt ist die spätere Messung. Diese Grenzen sind kein Glukoseziel."
                    : "Die Reihenfolge der Grenzen ist ungültig. Deshalb wird hier kein Vorhersagebereich gezeichnet."
            )
            .font(.caption).foregroundStyle(.secondary)
        }
        .monospacedDigit()
        .accessibilityElement(children: .combine)
    }

    private var strip: some View {
        let y = Double(point.observed)
        let start = min(39, prediction.lower, y) - 5
        let span = max(400, prediction.upper, y) + 5 - start
        return GeometryReader { proxy in
            let width = max(1, proxy.size.width - 16)
            let x = { (value: Double) in 8 + width * CGFloat((value - start) / span) }
            ZStack(alignment: .leading) {
                Capsule().fill(Color.secondary.opacity(0.15)).frame(height: 4)
                Capsule()
                    .fill(AdaptPalette.adaptive.opacity(0.45))
                    .frame(width: max(1, x(prediction.upper) - x(prediction.lower)), height: 14)
                    .offset(x: x(prediction.lower))
                Rectangle()
                    .fill(AdaptPalette.adaptive)
                    .frame(width: 2, height: 23)
                    .offset(x: x(prediction.middle) - 1)
                Circle()
                    .fill(AdaptPalette.reference)
                    .overlay(Circle().stroke(Color(uiColor: .secondarySystemGroupedBackground), lineWidth: 2))
                    .frame(width: 16, height: 16)
                    .offset(x: x(y) - 8)
            }
            .frame(height: 28)
        }
        .frame(height: 28)
        .accessibilityHidden(true)
    }
}

private struct AdaptBandCell: View {
    let cell: TrioAdapt.ForecastBands.Cell

    private func score(_ value: Double) -> String {
        (value / (3 * Double(cell.scored))).formatted(.number.precision(.fractionLength(2)))
    }

    var body: some View {
        DisclosureGroup("Alle Prognosen in diesem Kontext") {
            VStack(alignment: .leading, spacing: 7) {
                Text("\(cell.steps * 5) Minuten · \(cell.event ? "mit" : "ohne") vorherige Mahlzeiten- oder Rettungsmeldung")
                    .fontWeight(.medium)
                Text(
                    "\(cell.issued) abgegeben, \(cell.scored) ausgewertet, \(cell.dropped) verworfen und \(cell.pending) am Ende offen."
                )
                Text(
                    "\(cell.crossed) bei Ausgabe überkreuzt. Diese gehen bei einer späteren Messung ebenfalls in die Fehlerrechnung ein."
                )
                if cell.scored > 0 {
                    Text("Unter der unteren Grenze · \(cell.below) von \(cell.scored)")
                    Text("Über der oberen Grenze · \(cell.above) von \(cell.scored)")
                    Text("Mittlerer Quantilverlust").fontWeight(.medium)
                    LabeledContent("Gelernt", value: score(cell.lowerLoss + cell.middleLoss + cell.upperLoss))
                    LabeledContent(
                        "Feste Abstände",
                        value: score(cell.fixedLowerLoss + cell.fixedMiddleLoss + cell.fixedUpperLoss)
                    )
                }
                Text(
                    "Beide Fehlerwerte verwenden dieselben Messungen des lernenden Verlaufs einschließlich des Einlaufs. Kleinere Fehler garantieren keine bessere Zielzeit."
                )
                .foregroundStyle(.secondary)
            }
            .monospacedDigit()
            .padding(.top, 6)
        }
        .font(.footnote)
        .accessibilityIdentifier("trioadapt.bands.cell")
    }
}

struct AdaptBandDecisions: View {
    let pair: TrioAdapt.BandComparison

    var body: some View {
        DisclosureGroup("Wann griff die Zusatzsuche ein?") {
            VStack(alignment: .leading, spacing: 12) {
                Text("Alle Schritte mit Einlauf. Der jeweilige Grundvorschlag entsteht auf dem eigenen virtuellen Verlauf.")
                    .font(.footnote).foregroundStyle(.secondary)
                counts("Gelernte Grenzen", pair.learnedReport.choices)
                counts("Feste Grenzen", pair.fixedReport.choices)
                Text(
                    "Diese Zählung betrifft virtuelle Rechenschritte. Die Profiländerungen bei der Tagesprüfung stehen im Ergebnis oben."
                )
                .font(.footnote).foregroundStyle(.secondary)
            }
            .padding(.top, 8)
        }
        .accessibilityIdentifier("trioadapt.bands.decisions")
    }

    private func counts(_ name: String, _ q: TrioAdapt.BandController.Choices) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(name).font(.subheadline.weight(.semibold))
            Text("In \(q.searched) von \(q.total) Schritten geprüft")
            Text("\(q.smaller) kleiner · \(q.unchanged) unverändert · \(q.larger) größer")
            Text(
                "Keine Suche in \(q.noSignal + q.protected + q.noProposal) Schritten ohne Signal, bei Schutz oder ohne freigegebenen Vorschlag."
            )
            Text("\(q.shortHistory) mit zu wenig Vorgeschichte · \(q.unordered) mit überkreuzten Grenzen")
        }
        .font(.footnote)
        .monospacedDigit()
    }
}
