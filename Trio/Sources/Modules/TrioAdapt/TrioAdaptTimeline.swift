import Charts
import SwiftUI

struct AdaptTimeline: View {
    private struct Sample: Identifiable {
        let id: String
        let minute: Int
        let segment: String
        let value: Double
        let main: Bool
    }

    let primary: TrioAdapt.Readout
    let comparison: TrioAdapt.Readout?
    let otherName: String
    let scenario: TrioAdapt.Scenario
    @State private var selectedDay = 0
    @State private var showFactor = false
    @State private var cursor: Int?

    private var start: Int { selectedDay * TrioAdapt.day }
    private var minute: Int { max(0, min(1435, ((cursor ?? 720) + 2) / 5 * 5)) }
    private var index: Int { start + minute / 5 }

    var body: some View {
        AdaptCard {
            HStack {
                Text("Verlauf").font(.headline)
                Spacer()
                Button {
                    selectedDay -= 1
                } label: {
                    Image(systemName: "chevron.left").frame(width: 40, height: 44)
                }
                .disabled(selectedDay == 0)
                .accessibilityLabel("Voriger Tag")
                Text("Tag \(selectedDay + 1)").font(.subheadline.bold()).monospacedDigit()
                Button {
                    selectedDay += 1
                } label: {
                    Image(systemName: "chevron.right").frame(width: 40, height: 44)
                }
                .disabled(selectedDay == 5)
                .accessibilityLabel("Nächster Tag")
            }
            Picker("Messgröße", selection: $showFactor) {
                Text("Glukose").tag(false)
                Text("Faktor").tag(true)
            }
            .pickerStyle(.segmented)
            Text(showFactor ? "Faktor relativ zum letzten Einlauftag" : "Glukose in mg/dl · Zielband 70–180")
                .font(.footnote).foregroundStyle(.secondary)
            plot
            HStack(alignment: .firstTextBaseline, spacing: 10) {
                Text(String(format: "%02d:%02d", minute / 60, minute % 60))
                    .font(.subheadline.weight(.semibold))
                Spacer()
                VStack(alignment: .trailing, spacing: 5) {
                    readout(primary, name: "TrioAdapt", color: AdaptPalette.adaptive, dashed: false)
                    if let comparison {
                        readout(comparison, name: otherName, color: AdaptPalette.reference, dashed: true)
                    }
                }
            }
            .monospacedDigit()
            Slider(value: Binding(
                get: { Double(minute) },
                set: { cursor = Int($0) }
            ), in: 0 ... 1435, step: 5)
                .accessibilityLabel("Messzeit")
                .accessibilityValue(String(format: "%02d Uhr %02d", minute / 60, minute % 60))
            if scenario.isTemporary, selectedDay <= 1 {
                Text(pulseNote).font(.footnote).foregroundStyle(.secondary)
            }
            if showFactor {
                Text(
                    "Faktor 1 entspricht dem eigenen Ausgangsniveau. Unterschiedliche interne Größen können trotz ähnlicher Kurven zu verschiedenen Ergebnissen führen."
                )
                .font(.footnote).foregroundStyle(.secondary)
            }
            if primary.edits.contains(start) || comparison?.edits.contains(start) == true {
                Label("Profiländerung zum Tagesbeginn", systemImage: "slider.horizontal.3")
                    .font(.footnote)
            }
        }
    }

    private var pulseNote: String {
        if selectedDay == 1 { return "Der vorübergehende Bedarf ist wieder auf dem Ausgangsniveau." }
        let brief = scenario == .briefUp || scenario == .briefDown
        return brief ? "Der Impuls endet heute nach 6 Stunden." : "Der Impuls endet mit diesem Tag."
    }

    private func readout(_ trace: TrioAdapt.Readout, name: String, color: Color, dashed: Bool) -> some View {
        let text = showFactor
            ? (trace.factors[index] / trace.preFactor).formatted(.number.precision(.fractionLength(2)))
            : (trace.cgm[index].map { String($0) } ?? "Lücke")
        return HStack(spacing: 5) {
            Image(systemName: dashed ? "line.diagonal" : "circle.fill")
                .font(.caption2).accessibilityHidden(true)
            Text(name).font(.caption)
            Text(text).font(.subheadline.weight(.semibold))
        }
        .foregroundStyle(color)
        .accessibilityElement(children: .combine)
    }

    /// Missing samples split the line. No interpolation across an outage.
    private func points(_ series: TrioAdapt.Readout, main: Bool) -> [Sample] {
        let key = main ? "a" : "b"
        var group = 0
        var output: [Sample] = []
        output.reserveCapacity(TrioAdapt.day)
        for k in 0 ..< TrioAdapt.day {
            let i = start + k
            let value: Double
            if showFactor {
                value = series.factors[i] / series.preFactor
            } else if let reading = series.cgm[i] {
                value = Double(reading)
            } else {
                group += 1
                continue
            }
            output.append(Sample(
                id: key + String(k), minute: k * 5, segment: key + String(group), value: value, main: main
            ))
        }
        return output
    }

    private var plot: some View {
        let items = points(primary, main: true) + (comparison.map { points($0, main: false) } ?? [])
        let peak = items.map(\.value).max() ?? 0
        let minimum = items.map(\.value).min() ?? 1
        let floor = showFactor ? min(0.65, minimum - 0.05) : 30.0
        let ceiling = showFactor ? max(1.35, peak + 0.05) : max(220, (peak / 20).rounded(.up) * 20 + 10)
        return Chart {
            if showFactor {
                RuleMark(y: .value("Ausgangspunkt", 1.0))
                    .foregroundStyle(Color.secondary.opacity(0.6))
            } else {
                RectangleMark(
                    xStart: .value("Beginn", 0), xEnd: .value("Ende", 1440),
                    yStart: .value("Untergrenze", 70.0), yEnd: .value("Obergrenze", 180.0)
                )
                .foregroundStyle(AdaptPalette.adaptive.opacity(0.09))
                RuleMark(y: .value("Niedrig", 70.0))
                    .foregroundStyle(Color.orange.opacity(0.7))
            }
            ForEach(items) { sample in
                LineMark(
                    x: .value("Minute", sample.minute),
                    y: .value("Wert", sample.value),
                    series: .value("Abschnitt", sample.segment)
                )
                .foregroundStyle(sample.main ? AdaptPalette.adaptive : AdaptPalette.reference)
                .lineStyle(StrokeStyle(lineWidth: sample.main ? 2 : 1.6, dash: sample.main ? [] : [5, 3]))
                .accessibilityLabel(sample.main ? "TrioAdapt" : otherName)
            }
            RuleMark(x: .value("Messzeit", minute))
                .foregroundStyle(Color.secondary)
                .lineStyle(StrokeStyle(lineWidth: 1))
        }
        .chartXScale(domain: 0 ... 1440)
        .chartYScale(domain: floor ... ceiling)
        .chartXAxis {
            AxisMarks(values: [0, 360, 720, 1080, 1440]) { item in
                AxisGridLine()
                AxisValueLabel {
                    if let t = item.as(Int.self) { Text("\(t / 60) h") }
                }
            }
        }
        .chartYAxis { AxisMarks(position: .leading) }
        .chartLegend(.hidden)
        .chartXSelection(value: $cursor)
        .frame(height: 215)
        .accessibilityLabel(showFactor ? "Relative Faktoren" : "Glukoseverlauf")
    }
}
