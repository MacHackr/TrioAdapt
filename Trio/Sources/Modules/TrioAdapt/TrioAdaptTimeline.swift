import Charts
import SwiftUI

struct AdaptTimeline: View {
    let primary: TrioAdapt.Readout
    let comparison: TrioAdapt.Readout?
    let otherName: String
    let scenario: TrioAdapt.Scenario
    var startMinute = 0
    var primaryTitle = "TrioAdapt"
    @State private var selectedDay = 0
    @State private var showFactor = false
    @State private var cursor: Int?

    private var day: TrioAdapt.DisplayDay { TrioAdapt.DisplayDay(selectedDay, startMinute: startMinute) }
    private var start: Int { day.start }
    private var minute: Int { day.snapped(cursor) }
    private var index: Int { day.index(at: cursor) }

    var body: some View {
        AdaptCard {
            HStack {
                Text("Verlauf").font(.headline)
                Spacer()
                Button {
                    selectedDay = max(0, selectedDay - 1)
                } label: {
                    Image(systemName: "chevron.left").frame(width: 40, height: 44)
                }
                .disabled(selectedDay == 0)
                .accessibilityLabel("Voriger Tag")
                Text("Tag \(selectedDay + 1)").font(.subheadline.bold()).monospacedDigit()
                Button {
                    selectedDay = min(5, selectedDay + 1)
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
                Text(day.clock(at: cursor))
                    .font(.subheadline.weight(.semibold))
                Spacer()
                VStack(alignment: .trailing, spacing: 5) {
                    readout(primary, name: primaryTitle, color: AdaptPalette.adaptive, dashed: false)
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
                .accessibilityValue(day.clock(at: cursor) + " Uhr")
            if let point = primary.history?.point(at: index) {
                Divider()
                AdaptRegimeDetail(point: point, day: day)
            }
            if !showFactor {
                Divider()
                dayReport(primary, name: primaryTitle, color: AdaptPalette.adaptive)
                if let comparison { dayReport(comparison, name: otherName, color: AdaptPalette.reference) }
                Divider()
                if let comparison {
                    AdaptClockAgreement(
                        primary: primary, comparison: comparison, primaryTitle: primaryTitle,
                        otherName: otherName, index: index, startMinute: startMinute
                    ) { position in
                        selectedDay = position.dayIndex
                        cursor = position.minute
                    }
                    Divider()
                }
                AdaptLowSpans(
                    primary: primary, comparison: comparison, primaryTitle: primaryTitle,
                    otherName: otherName, index: index, startMinute: startMinute
                ) { position in
                    selectedDay = position.dayIndex
                    cursor = position.minute
                }
            }
            if scenario.isTemporary, selectedDay <= 1 {
                Text(pulseNote).font(.footnote).foregroundStyle(.secondary)
            }
            if showFactor {
                Text(
                    "Faktor 1 entspricht dem eigenen Ausgangsniveau. Unterschiedliche interne Größen können trotz ähnlicher Kurven zu verschiedenen Ergebnissen führen."
                )
                .font(.footnote).foregroundStyle(.secondary)
            }
            if primary.edits.contains(start) {
                Label(primaryTitle + " · Profiländerung am Tagesanfang", systemImage: "slider.horizontal.3")
                    .font(.footnote)
            }
            if comparison?.edits.contains(start) == true {
                Label(otherName + " · Profiländerung am Tagesanfang", systemImage: "slider.horizontal.3")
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

    private func dayReport(_ trace: TrioAdapt.Readout, name: String, color: Color) -> some View {
        let zones = day.zones(trace)
        let tir = zones.timeInRange.map { $0.formatted(.number.precision(.fractionLength(1))) + " %" } ?? "–"
        return VStack(alignment: .leading, spacing: 3) {
            Text(name + " · Tag " + String(day.number + 1))
                .font(.footnote.weight(.semibold))
                .foregroundStyle(color)
            Text("Im Ziel \(tir) · Unter 70 für \(zones.low * 5) min · Unter 54 für \(zones.veryLow * 5) min")
                .font(.footnote).monospacedDigit()
                .fixedSize(horizontal: false, vertical: true)
            if zones.valid < TrioAdapt.day {
                Text("\((TrioAdapt.day - zones.valid) * 5) Minuten ohne Messwert").font(.caption)
            }
        }
        .accessibilityElement(children: .combine)
    }

    private var plot: some View {
        let a = day.points(primary, main: true, factor: showFactor)
        let b = comparison.map { day.points($0, main: false, factor: showFactor) } ?? []
        let items = a + b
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
                .accessibilityLabel(sample.main ? primaryTitle : otherName)
            }
            RuleMark(x: .value("Messzeit", minute))
                .foregroundStyle(Color.secondary)
                .lineStyle(StrokeStyle(lineWidth: 1))
        }
        .chartXScale(domain: 0 ... 1440)
        .chartYScale(domain: floor ... ceiling)
        .chartXAxis {
            AxisMarks(values: [0, 480, 960, 1440]) { item in
                AxisGridLine()
                AxisValueLabel {
                    if let t = item.as(Int.self) {
                        Text(day.clockLabel(at: t)).monospacedDigit()
                    }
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
