import SwiftUI

/// A replay of local values only. Keep the exercise independent of all device sessions.
struct AdaptDiagnosticCard: View {
    private typealias Demo = TrioAdapt.BenchDiagnostic
    @State private var results: [Demo.Result] = []
    @State private var selection = Demo.Example.restart
    private var passed: Int { results.filter(\.passed).count }

    var body: some View {
        AdaptCard {
            Label("Selbsttest ohne Geräte", systemImage: "point.3.connected.trianglepath.dotted")
                .font(.headline)
            Text(
                "Eine virtuelle Uhr spielt feste Signalfolgen durch. Der Selbsttest liest keine Geräte aus und startet keine Funkverbindung."
            )
            .font(.subheadline)
            .foregroundStyle(.secondary)
            .fixedSize(horizontal: false, vertical: true)
            Button {
                let latest = Demo.run()
                selection = latest.first { !$0.passed }?.example ?? .restart
                results = latest
            } label: {
                Label(results.isEmpty ? "Signalkette lokal prüfen" : "Erneut prüfen", systemImage: "play.circle")
                    .frame(maxWidth: .infinity)
                    .padding(.vertical, 4)
            }
            .buttonStyle(.borderedProminent)
            .accessibilityIdentifier("trioadapt.checkSignals")
            if let result = results.first(where: { $0.example == selection }) {
                Label(
                    "\(passed) von \(results.count) wie erwartet",
                    systemImage: passed == results.count ? "checkmark.circle" : "exclamationmark.triangle"
                )
                .font(.headline)
                .foregroundStyle(passed == results.count ? AdaptPalette.adaptive : .primary)
                Text(
                    "Bei \(results.filter(\.expectedStop).count) Folgen soll die Verarbeitung anhalten. Der Test belegt keine Geräteverbindung."
                )
                .font(.footnote).foregroundStyle(.secondary)
                Picker("Signalfolge", selection: $selection) {
                    ForEach(results, id: \.example) { item in
                        Label(item.example.title, systemImage: item.passed ? "checkmark" : "exclamationmark.triangle")
                            .tag(item.example)
                    }
                }
                .pickerStyle(.menu)
                .accessibilityIdentifier("trioadapt.signalExample")
                AdaptSignalTrace(result: result)
            }
        }
    }
}

struct AdaptSignalTrace: View {
    typealias Demo = TrioAdapt.BenchDiagnostic
    let result: Demo.Result

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            Divider()
            Text(result.example.title).font(.headline)
            Text(result.example.explanation)
                .font(.subheadline)
                .fixedSize(horizontal: false, vertical: true)
            let outcome = result.expectedStop ? "Stopp" : "weiter aktiv"
            Text("Erwartet · \(outcome) · Takte \(result.expectedTicks)")
                .font(.footnote.weight(.medium))
            if !result.passed {
                Label("Abweichung im Selbsttest", systemImage: "exclamationmark.triangle").font(.headline)
            }
            if let end = result.steps.last {
                if let missed = end.status.expiredWindow {
                    AdaptWindowDetail(window: missed)
                }
                AdaptTimingDetail(history: end.status.timing)
            }
            ForEach(result.steps.indices, id: \.self) { i in
                row(result.steps[i])
            }
        }
    }

    private func row(_ step: Demo.Step) -> some View {
        HStack(alignment: .firstTextBaseline, spacing: 14) {
            Text("\(step.second) s")
                .font(.caption.monospacedDigit().weight(.medium))
                .foregroundStyle(.secondary)
            VStack(alignment: .leading, spacing: 3) {
                Text(step.action.title).font(.subheadline.weight(.medium))
                Text("\(step.status.phase.shortTitle) · Takte \(step.status.ticks)")
                    .font(.caption)
                    .foregroundStyle(step.status.phase == .stopped ? Color.primary : Color.secondary)
                if let current = step.window {
                    Text(AdaptWindowDetail.caption(current))
                        .font(.caption.monospacedDigit())
                        .foregroundStyle(.secondary)
                }
                if step.status.ignored > 0 {
                    Text("Übersprungen \(step.status.ignored)")
                        .font(.caption).foregroundStyle(.secondary)
                }
            }
        }
        .fixedSize(horizontal: false, vertical: true)
        .accessibilityElement(children: .combine)
    }
}

private extension TrioAdapt.BenchDiagnostic.Example {
    var title: String {
        switch self {
        case .regular: return "Fünf-Minuten-Takt"
        case .fast: return "Ein-Minuten-Takt"
        case .inFlight: return "Neuer Wert vor der Antwort"
        case .alternating: return "Wechselnde Verzögerungen"
        case .duplicate: return "Doppelte Antwort"
        case .restart: return "Antwort nach Neustart"
        case .absent: return "Ohne Pumpenzeit"
        case .cached: return "Zwischenspeicher"
        case .repeated: return "Wiederholte Pumpenzeit"
        case .future: return "Pumpe in der Zukunft"
        case .uncertain: return "Unklarer Status"
        case .old: return "Abgelaufener Status"
        case .timeout: return "Späte Antwort"
        case .aged: return "Später APS-Takt"
        case .silent: return "Ausbleibender Messwert"
        case .changed: return "Andere Quelle"
        case .clock: return "Sensor in der Zukunft"
        }
    }

    var explanation: String {
        switch self {
        case .regular: return "Drei Messungen im Abstand von fünf Minuten erhalten jeweils eine eigene Bestätigung."
        case .fast: return "Vier zusätzliche Messungen zwischen zwei Takten werden übersprungen."
        case .inFlight: return "Der zusätzliche Wert bei Sekunde 61 ersetzt den ersten Wert nicht. Dessen ursprüngliche Frist gilt weiter."
        case .alternating:
            return "Nach 45 Sekunden Vorlauf folgt ein Messwert mit 45 Sekunden Verspätung. Beim letzten Takt ist er genau 120 Sekunden alt."
        case .duplicate: return "Die wiederholte Antwort darf keinen zweiten Takt erzeugen."
        case .restart:
            return "Bei Sekunde 22 trifft die Antwort aus der ersten Sitzung ein. Nur die Antwort der neuen Sitzung darf den Takt freigeben."
        case .absent: return "Der Antwort fehlt der Zeitstempel der letzten Synchronisierung."
        case .cached: return "Die Pumpenzeit liegt eine Sekunde vor der Sensormessung."
        case .repeated: return "Die zweite Antwort nennt die bereits verwendete Pumpenzeit aus dem ersten Takt."
        case .future: return "Die Pumpenzeit liegt eine Sekunde nach dem Eingang der Antwort."
        case .uncertain: return "Die Zeit stimmt. Der gemeldete Pumpenstatus ist jedoch nicht eindeutig."
        case .old: return "Beim Eingang der Antwort liegt die Synchronisierung bereits 132 Sekunden zurück."
        case .timeout: return "Die Bestätigung trifft 61 Sekunden nach dem Sensorwert ein. Zulässig sind höchstens 60."
        case .aged: return "Die Messung ist beim Empfang 110 Sekunden alt. Beim APS-Takt nach weiteren 11 Sekunden ist das Zeitlimit überschritten."
        case .silent: return "Die dritte Messung fehlt. Für die Frist zählt der ursprüngliche Takt ab der ersten Messung."
        case .changed: return "Die zweite Messung stammt von einer anderen Sensorquelle."
        case .clock: return "Der Zeitstempel der Messung liegt eine Sekunde nach ihrem Empfang."
        }
    }
}

private extension TrioAdapt.BenchDiagnostic.Action {
    var title: String {
        switch self {
        case .begin: return "Sitzung beginnen"
        case .input: return "Sensorwert"
        case .request: return "Status anfordern"
        case .reply: return "Pumpenantwort"
        case .oldReply: return "Frühere Antwort"
        case .loop: return "APS-Takt"
        case .wait: return "Frist prüfen"
        }
    }
}

private extension TrioAdapt.BenchLink.Phase {
    var shortTitle: String {
        switch self {
        case .off: return "Aus"
        case .sensor: return "Warte auf Sensor"
        case .refresh: return "Warte auf Status"
        case .awaitingLoop: return "Warte auf APS"
        case .running: return "Verarbeitet"
        case .stopped: return "Gestoppt"
        }
    }
}
