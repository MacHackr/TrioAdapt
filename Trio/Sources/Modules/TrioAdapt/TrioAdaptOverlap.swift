import SwiftUI

struct AdaptOverlap: View {
    typealias Status = TrioAdapt.ZoneOverlap
    typealias Kind = Status.Kind

    let name: String
    let report: Status
    let index, startMinute: Int
    let jump: (TrioAdapt.LowSpans.Position) -> Void
    @Environment(\.dynamicTypeSize) private var size

    private var low: [Kind] {
        report.missingMinutes > 0 ? [.both, .sensorOnly, .modelOnly, .missingLow] : [.both, .sensorOnly, .modelOnly]
    }

    private var union: Int { low.reduce(0) { $0 + report.minutes($1) } }

    private func title(_ kind: Kind) -> String {
        switch kind {
        case .both: return "Beide darunter"
        case .sensorOnly: return "Nur Sensor"
        case .modelOnly: return "Nur Modellplasma"
        case .missingLow: return "Modell niedrig in Sensorlücke"
        case .missingOther: return "Modell nicht niedrig in Sensorlücke"
        case .neither: return "Beide an oder über der Grenze"
        }
    }

    private func color(_ kind: Kind) -> Color {
        switch kind {
        case .both: return .secondary
        case .sensorOnly: return AdaptPalette.reference
        case .modelOnly: return AdaptPalette.adaptive
        case .missingLow: return .orange
        case .missingOther,
             .neither: return .secondary
        }
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 7) {
            Text("Modellplasma · \(report.modelMinutes) min")
                .font(.footnote.weight(.semibold))
            if union > 0 {
                Text("Mindestens eine Unterschreitung · \(union) min")
                    .font(.caption).foregroundStyle(.secondary)
                distribution
                ForEach(low, id: \.self) { kind in
                    row(kind)
                }
                if report.missingMinutes > 0 {
                    Text("Insgesamt \(report.missingMinutes) min ohne Sensormessung. Diese Zeit zählt im Modell weiter.")
                        .font(.caption).foregroundStyle(.secondary)
                }
                if let next = report.next(after: index) {
                    let pos = TrioAdapt.LowSpans.Position(index, startMinute: startMinute)
                    Text("Tag \(pos.dayIndex + 1) · \(pos.clock) · \(title(report.states[index]))")
                        .font(.caption.weight(.medium))
                        .accessibilityAddTraits(.updatesFrequently)
                    Button {
                        jump(TrioAdapt.LowSpans.Position(next, startMinute: startMinute))
                    } label: {
                        Label("Nächste einseitige Tiefphase", systemImage: "forward.end")
                            .frame(minHeight: 44, alignment: .leading)
                    }
                    .accessibilityLabel("Nächste einseitige Tiefphase bei \(name)")
                    .accessibilityHint(
                        "Springt auch zu niedrigen Modellwerten in einer Messlücke und beginnt am Ende wieder von vorn."
                    )
                    .buttonStyle(.borderless)
                }
            } else {
                Text("In keinem der beiden Signale wurden niedrige Werte beobachtet.")
                    .font(.caption).foregroundStyle(.secondary)
                if report.missingMinutes > 0 {
                    Text("Sensorlücken · \(report.missingMinutes) min").font(.caption)
                }
            }
        }
        .font(.footnote)
        .monospacedDigit()
        .fixedSize(horizontal: false, vertical: true)
    }

    private var distribution: some View {
        GeometryReader { proxy in
            HStack(spacing: 0) {
                ForEach(low, id: \.self) { kind in
                    color(kind).frame(width: proxy.size.width * CGFloat(report.minutes(kind)) / CGFloat(max(1, union)))
                }
            }
            .clipShape(Capsule())
        }
        .frame(height: 10)
        .accessibilityHidden(true)
    }

    private func row(_ kind: Kind) -> some View {
        let layout = size.isAccessibilitySize
            ? AnyLayout(VStackLayout(alignment: .leading, spacing: 2))
            : AnyLayout(HStackLayout(alignment: .firstTextBaseline, spacing: 6))
        return layout {
            HStack(spacing: 6) {
                Circle().fill(color(kind)).frame(width: 8, height: 8)
                Text(title(kind))
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            Text("\(report.minutes(kind)) min")
                .fixedSize(horizontal: true, vertical: false)
        }
        .accessibilityElement(children: .combine)
    }
}
