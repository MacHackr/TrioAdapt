import Charts
import SwiftUI

/// The stable trajectory is computed only after the experiment has finished.
struct AdaptPairedView: View {
    let model: TrioAdaptComparison
    let comparator: TrioAdapt.Arm
    @State private var displayOther = false
    @State private var limit = TrioAdapt.PairedGlucose.Limit.standard
    @State private var selectedBlock: Int?

    private var name: String { model.choice.title(for: comparator) }
    private var arm: TrioAdapt.Arm { displayOther && model.paired[comparator] != nil ? comparator : .adapt }
    private var pulse: Bool { model.choice.scenario.isTemporary }
    private var color: Color { arm == .adapt ? AdaptPalette.adaptive : AdaptPalette.reference }

    var body: some View {
        AdaptCard {
            Label("Wie lange wirkt der Wechsel nach?", systemImage: "point.3.connected.trianglepath.dotted")
                .font(.headline)
            Text(
                "Eine zweite Simulation verwendet dasselbe Modell, dieselben Mahlzeiten und dieselben Messfehler. Nur der Bedarf bleibt konstant. Der Regler kennt diese zweite Kurve nicht."
            )
            .font(.footnote).foregroundStyle(.secondary)
            if let message = model.pairedMessage {
                Text(message).font(.footnote.weight(.semibold))
            }
            if model.measuring {
                if model.working == .trio {
                    ProgressView("Trio bei konstantem Bedarf", value: model.progress)
                } else {
                    ProgressView("Ungestörte Verläufe berechnen …")
                }
                Button("Berechnung abbrechen", role: .cancel) { model.stop() }
                    .buttonStyle(.bordered)
            } else if model.paired[.adapt] == nil {
                Button {
                    model.measure()
                } label: {
                    Label("Gegenprobe berechnen", systemImage: "arrow.triangle.branch")
                        .frame(maxWidth: .infinity, minHeight: 34)
                }
                .buttonStyle(.bordered)
                .disabled(model.working != nil || !model.prepared)
                .accessibilityIdentifier("trioadapt.paired.start")
            } else if let result = model.paired[arm] {
                armSelection
                details(result)
            }
        }
        .onChange(of: comparator) { _, _ in displayOther = false }
    }

    @ViewBuilder private var armSelection: some View {
        if model.paired[comparator] != nil {
            Menu {
                Picker("Jeweils eigene Gegenprobe", selection: $displayOther) {
                    Text("TrioAdapt").tag(false)
                    Text(name).tag(true)
                }
            } label: {
                AdaptPickerLabel(title: "Gegenprobe", value: model.choice.title(for: arm))
            }
            .accessibilityIdentifier("trioadapt.paired.arm")
        } else {
            Text("Gegenprobe für TrioAdapt").font(.subheadline.weight(.semibold))
            if comparator == .trio, model.reference != nil, !model.fromArchive {
                Text(
                    "Für den lokalen Trio-Lauf ist ein zweiter vollständiger Lauf auf diesem iPhone nötig. Das kann mehrere Minuten dauern."
                )
                .font(.footnote).foregroundStyle(.secondary)
                Button("Auch Trio bei konstantem Bedarf berechnen") { model.measure(recomputeReference: true) }
                    .buttonStyle(.bordered)
                    .disabled(model.working != nil)
                    .accessibilityIdentifier("trioadapt.paired.local")
            } else {
                Text("Für die ausgewählte Vergleichsvariante liegt hier keine Gegenprobe vor.")
                    .font(.footnote).foregroundStyle(.secondary)
            }
        }
    }

    @ViewBuilder private func details(_ result: TrioAdapt.PairedGlucose) -> some View {
        let clock = result.clock(limit)
        let index = min(result.blocks.count - 1, max(0, selectedBlock ?? (pulse ? 4 : 0)))
        let block = result.blocks[index]
        VStack(alignment: .leading, spacing: 6) {
            Text(pulse ? "Fünf Tage ab Rückkehr" : "Sechs Tage ab Wechsel")
                .font(.subheadline.weight(.semibold))
            Text("Mittlerer absoluter CGM-Abstand")
                .font(.footnote).foregroundStyle(.secondary)
            Text(distance(result.averageDistance))
                .font(.title2.bold()).foregroundStyle(color)
                .monospacedDigit()
            Text("Größter Abstand \(result.peak) mg/dl").font(.footnote).foregroundStyle(.secondary)
        }
        chart(result, index: index)
        Text("Stunde \(block.startHour) bis \(block.endHour) · \(distance(block.averageDistance))")
            .font(.subheadline.bold()).monospacedDigit()
        if pulse, index < 4 {
            Text("Dieser Block liegt im 24-Stunden-Puls. Die Kennzahlen beginnen erst nach seiner Rückkehr.")
                .font(.footnote).foregroundStyle(.secondary)
        }
        Slider(
            value: Binding(get: { Double(index) }, set: { selectedBlock = Int($0) }),
            in: 0 ... Double(result.blocks.count - 1), step: 1
        )
        .accessibilityLabel("Sechsstundenblock ab Wechsel")
        .accessibilityValue("Stunde \(block.startHour) bis \(block.endHour), Abstand \(distance(block.averageDistance))")
        Text("Die Balken zeigen mittlere absolute Abstände in mg/dl über alle sechs Tage.")
            .font(.footnote).foregroundStyle(.secondary)
        Divider()
        Text("Abstand im gleitenden Zeitfenster").font(.subheadline.bold())
        Picker("Technischer Vergleichsmaßstab", selection: $limit) {
            ForEach(TrioAdapt.PairedGlucose.Limit.allCases, id: \.self) { value in
                Text("\(value.rawValue) mg/dl").tag(value)
            }
        }
        .pickerStyle(.segmented)
        .accessibilityIdentifier("trioadapt.paired.distance")
        status(clock)
        Divider()
        Text(pulse ? "Glukose nach Rückkehr" : "Glukose nach Wechsel")
            .font(.subheadline.bold())
        zones(result.changed, title: "Mit Wechsel")
        zones(result.stable, title: "Bei konstantem Bedarf")
        Text(
            "Simulierte Rettungen in allen sechs Tagen mit Wechsel \(result.totalRescues), bei konstantem Bedarf \(result.stableTotalRescues)."
        )
        .font(.footnote)
        factor(result)
    }

    private func chart(_ result: TrioAdapt.PairedGlucose, index: Int) -> some View {
        Chart(result.blocks) { block in
            BarMark(
                x: .value("Zeitblock", block.id),
                y: .value("Abstand", block.averageDistance)
            )
            .foregroundStyle(color.opacity(block.id == index ? 1 : (pulse && block.id < 4 ? 0.18 : 0.46)))
            .cornerRadius(2)
            if block.id == index {
                RuleMark(x: .value("Auswahl", block.id))
                    .foregroundStyle(color).lineStyle(StrokeStyle(lineWidth: 1, dash: [3, 3]))
            }
        }
        .chartXAxis {
            AxisMarks(values: [0, 4, 8, 12, 16, 20]) { value in
                if let bin = value.as(Int.self) {
                    AxisValueLabel { Text("T\(bin / 4 + 1)") }
                }
            }
        }
        .chartXSelection(value: $selectedBlock)
        .frame(height: 126)
        .accessibilityHidden(true)
    }

    private func status(_ clock: TrioAdapt.PairedGlucose.Clock) -> some View {
        VStack(alignment: .leading, spacing: 7) {
            if let settled = clock.permanent {
                if settled == 0 {
                    Text("Alle Fenster erfüllen den Maßstab.").fontWeight(.semibold)
                } else {
                    Text("Dauerhaft angenähert nach " + duration(settled * 5)).fontWeight(.semibold)
                }
            } else {
                Text("Nach \(clock.horizon / TrioAdapt.hour) Stunden noch offen.").fontWeight(.semibold)
            }
            if clock.relapse {
                Text("Auf ein passendes Fenster folgte erneut eine größere Abweichung.")
            }
            Text("\(clock.violations) von \(clock.windows) Fenstern verfehlen den Maßstab.")
            Text(
                "In sechs Stunden müssen mindestens 58 von 72 Abständen innerhalb der gewählten Grenze liegen. Der Zeitpunkt ist erst rückblickend bekannt. Auch zwei ungünstige Kurven können dicht zusammenliegen."
            )
            .foregroundStyle(.secondary)
        }
        .font(.footnote)
        .fixedSize(horizontal: false, vertical: true)
    }

    private func zones(_ z: TrioAdapt.PairedGlucose.Zones, title: String) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(title).fontWeight(.semibold)
            Text(
                "Im Ziel \(z.tir.formatted(.number.precision(.fractionLength(1)))) % · Unter 70 für \(z.low * 5) min · Unter 54 für \(z.veryLow * 5) min"
            )
            .monospacedDigit()
        }
        .font(.footnote)
        .accessibilityElement(children: .combine)
    }

    private func factor(_ result: TrioAdapt.PairedGlucose) -> some View {
        DisclosureGroup("Faktor zur gleichen Uhrzeit") {
            VStack(alignment: .leading, spacing: 8) {
                Text("Der Faktor wird durch seinen Wert im ungestörten Lauf zur selben Zeit geteilt.")
                Text("Reaktion ab Wechsel · " + duration(result.responseMinutes))
                if pulse {
                    Text("Rückkehr ab Pulsende · " + duration(result.returnMinutes))
                    if result.responseMinutes == nil {
                        Text(
                            "Die Reaktionsschwelle wurde vorher nicht erreicht. Ein Rückkehrfenster allein zeigt hier keine gelungene Anpassung."
                        )
                    }
                }
                Text(
                    "Reaktion ab 12,5 % in Wechselrichtung, Rückkehr innerhalb ±10 %. Jeweils mindestens 58 von 72 Werten in sechs Stunden."
                )
            }
            .font(.footnote)
            .padding(.top, 8)
        }
        .font(.subheadline)
    }

    private func distance(_ value: Double) -> String {
        value.formatted(.number.precision(.fractionLength(1))) + " mg/dl"
    }

    private func duration(_ minutes: Int?) -> String {
        guard let minutes else { return "nicht beobachtet" }
        return "\(minutes / 60) h \(minutes % 60) min"
    }
}
