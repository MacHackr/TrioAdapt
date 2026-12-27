import SwiftUI

struct AdaptClockAgreement: View {
    private typealias Clock = TrioAdapt.ClockAgreement

    let primary, comparison: TrioAdapt.Readout
    let primaryTitle, otherName: String
    let index, startMinute: Int
    let jump: (TrioAdapt.LowSpans.Position) -> Void
    @State private var area = Clock.Area.target
    @State private var signal = Clock.Signal.sensor
    @State private var daily = false
    @State private var expanded = false

    var body: some View {
        DisclosureGroup(isExpanded: $expanded) {
            if expanded {
                VStack(alignment: .leading, spacing: 12) {
                    Picker("Bereich in mg/dL", selection: $area) {
                        Text("70–180").tag(Clock.Area.target)
                        Text("Unter 70").tag(Clock.Area.low)
                        Text("Unter 54").tag(Clock.Area.veryLow)
                    }
                    .pickerStyle(.segmented)
                    .accessibilityIdentifier("trioadapt.clock.area")
                    Picker("Beobachtung", selection: $signal) {
                        Text("Sensor").tag(Clock.Signal.sensor)
                        Text("Modellplasma").tag(Clock.Signal.model)
                    }
                    .pickerStyle(.segmented)
                    .accessibilityIdentifier("trioadapt.clock.signal")
                    Toggle("Nur Tag \(index / TrioAdapt.day + 1)", isOn: $daily)
                        .accessibilityIdentifier("trioadapt.clock.day")
                    if let report = Clock(
                        primary, comparison, signal: signal, area: area, dayIndex: daily ? index / TrioAdapt.day : nil
                    ) {
                        AdaptClockDetail(
                            report: report, primaryTitle: primaryTitle, otherName: otherName,
                            index: index, startMinute: startMinute, jump: jump
                        )
                    } else {
                        Text("Für diese Auswahl fehlen zwei vergleichbare Zeitreihen.")
                            .foregroundStyle(.secondary)
                    }
                }
                .font(.subheadline)
                .padding(.top, 10)
            }
        } label: {
            Text("Zur selben Zeit im Bereich?").font(.subheadline.weight(.semibold))
        }
        .accessibilityIdentifier("trioadapt.clock")
    }
}

struct AdaptClockDetail: View {
    typealias Clock = TrioAdapt.ClockAgreement

    let report: Clock
    let primaryTitle, otherName: String
    let index, startMinute: Int
    let jump: (TrioAdapt.LowSpans.Position) -> Void

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text("Zeit \(rangeTitle)")
                .font(.headline)
            Text("\(report.separate) min nur in einem Verlauf")
                .font(.title3.bold().monospacedDigit())
                .fixedSize(horizontal: false, vertical: true)
            Text("Differenz \(net) min · \(primaryTitle) minus \(otherName)")
                .font(.subheadline.weight(.medium))
            if report.signal == .model {
                Text(
                    "Die Modellwerte stammen aus der Simulation. Das Diagramm oben zeigt weiterhin den Sensor am selben Zeitpunkt."
                )
                .font(.footnote).foregroundStyle(.secondary)
            }
            if report.observed > 0 {
                Text("Der Balken teilt die \(report.observed) beobachteten Minuten auf.")
                    .font(.footnote).foregroundStyle(.secondary)
                bar
                ForEach(Clock.Kind.allCases, id: \.self) { kind in
                    if kind != .missing || report.minutes(.missing) > 0 {
                        row(kind)
                    }
                }
                Text("Der Pfeil springt zum nächsten Abschnitt dieser Art. Nach dem letzten beginnt die Suche wieder vorn.")
                    .font(.footnote).foregroundStyle(.secondary)
            } else {
                Text("In diesem Zeitraum fehlen alle Messungen beider Sensoren.")
                    .font(.footnote)
            }
        }
        .fixedSize(horizontal: false, vertical: true)
    }

    private var rangeTitle: String {
        switch report.area {
        case .target: return "von 70 bis 180 mg/dL"
        case .low: return "unter 70 mg/dL"
        case .veryLow: return "unter 54 mg/dL"
        }
    }

    private var net: String {
        let n = report.difference
        if n == 0 { return "0" }
        return (n > 0 ? "+" : "−") + String(n.magnitude)
    }

    private func title(_ kind: Clock.Kind) -> String {
        switch kind {
        case .primary: return "Nur \(primaryTitle)"
        case .other: return "Nur \(otherName)"
        case .both: return "Beide gleichzeitig"
        case .neither: return "Keiner von beiden"
        case .missing: return "Messlücke, außerhalb des Balkens"
        }
    }

    private func color(_ kind: Clock.Kind) -> Color {
        switch kind {
        case .primary: return AdaptPalette.adaptive
        case .other: return AdaptPalette.reference
        case .both: return .orange
        case .neither: return .secondary.opacity(0.35)
        case .missing: return .clear
        }
    }

    private var bar: some View {
        GeometryReader { proxy in
            HStack(spacing: 0) {
                ForEach(Clock.Kind.allCases, id: \.self) { kind in
                    if kind != .missing {
                        color(kind)
                            .frame(width: proxy.size.width * CGFloat(report.minutes(kind)) / CGFloat(max(1, report.observed)))
                    }
                }
            }
        }
        .frame(height: 12)
        .clipShape(Capsule())
        .accessibilityHidden(true)
    }

    private func row(_ kind: Clock.Kind) -> some View {
        let position = report.next(kind, after: index)
        let active = report.state(at: index) == kind
        return HStack(spacing: 9) {
            Circle().fill(color(kind))
                .overlay(Circle().strokeBorder(.secondary, lineWidth: kind == .missing ? 1 : 0))
                .frame(width: 11, height: 11)
                .accessibilityHidden(true)
            VStack(alignment: .leading, spacing: 3) {
                Text(title(kind)).font(.footnote)
                Text("\(report.minutes(kind)) min")
                    .font(.subheadline.bold().monospacedDigit())
                if active {
                    Text("Am gewählten Zeitpunkt")
                        .font(.caption.weight(.semibold))
                        .foregroundStyle(.secondary)
                }
            }
            .accessibilityElement(children: .combine)
            Spacer(minLength: 0)
            if let position {
                Button {
                    jump(TrioAdapt.LowSpans.Position(position, startMinute: startMinute))
                } label: {
                    Image(systemName: "arrow.right.to.line")
                        .frame(width: 44, height: 44)
                }
                .buttonStyle(.borderless)
                .disabled(position == index)
                .accessibilityLabel("Nächster Abschnitt. " + title(kind))
                .accessibilityIdentifier("trioadapt.clock.jump.\(kind.rawValue)")
            }
        }
    }
}
