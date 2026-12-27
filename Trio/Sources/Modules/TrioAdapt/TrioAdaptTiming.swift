import SwiftUI

/// The device path displays elapsed time only, even after an unsuccessful attempt.
struct AdaptTimingDetail: View {
    private typealias Limit = TrioAdapt.BenchTiming.Limit
    private typealias Tick = TrioAdapt.BenchTiming.Tick
    let history: TrioAdapt.BenchTiming
    @State private var expanded: Bool

    init(history: TrioAdapt.BenchTiming, expanded: Bool = false) {
        self.history = history
        _expanded = State(initialValue: expanded)
    }

    var body: some View {
        if let latest = history.latest, let tightest = history.tightest {
            DisclosureGroup(isExpanded: $expanded) {
                VStack(alignment: .leading, spacing: 10) {
                    detail(latest, name: "Letzter vollständiger Takt")
                    if latest.number != tightest.number {
                        Divider()
                        detail(tightest, name: "Geringste Zeitreserve")
                    }
                    Text(
                        "Der Abruf umfasst die Prüfung der Verbindung, die Treiberantwort und die Wartezeit in der App. Die Zeitreserve gilt am APS-Eingang. Sie endet an der früheren der beiden Fristen."
                    )
                    Text(
                        "Beide Grenzen schließen den letzten zulässigen Zeitpunkt ein. Ein abgebrochener Takt verändert die Übersicht nicht."
                    )
                }
                .font(.footnote)
                .foregroundStyle(.secondary)
                .padding(.top, 8)
            } label: {
                VStack(alignment: .leading, spacing: 3) {
                    Text("Zeiten pro Abschnitt")
                        .font(.subheadline.weight(.semibold))
                    Text("Kleinste Reserve " + seconds(tightest.intervals.remaining))
                        .font(.footnote)
                        .foregroundStyle(.secondary)
                }
                .fixedSize(horizontal: false, vertical: true)
            }
            .accessibilityIdentifier("trioadapt.timing.detail")
        }
    }

    private func detail(_ tick: Tick, name: String) -> some View {
        let span = tick.intervals
        return VStack(alignment: .leading, spacing: 6) {
            Text(name + " · " + String(tick.number)).fontWeight(.semibold).foregroundStyle(.primary)
            cell("Messalter bei Annahme", span.atAdmission)
            cell("Bis zur Geräteabfrage", span.untilClaim)
            cell("Abruf mit Statusprüfung", span.untilReply)
            cell("Bestätigung bis APS", span.untilAPS)
            cell("Annahme bis APS", span.elapsed)
            cell("Verbleibende Zeit", span.remaining)
            Text(limit(span.limiting))
                .fixedSize(horizontal: false, vertical: true)
        }
    }

    private func cell(_ title: String, _ interval: TimeInterval) -> some View {
        LabeledContent(title) {
            Text(seconds(interval))
                .monospacedDigit()
                .fixedSize(horizontal: true, vertical: false)
        }
        .accessibilityElement(children: .combine)
    }

    private func seconds(_ time: TimeInterval) -> String {
        if time > 0, time < 0.01 { return "< 0,01 s" }
        return time.formatted(.number.precision(.fractionLength(2))) + " s"
    }

    private func limit(_ bound: Limit) -> String {
        switch bound {
        case .sensor: return "Die 120 Sekunden ab Messung enden zuerst."
        case .callback: return "Die 60 Sekunden ab Annahme enden zuerst."
        case .both: return "Beide Fristen enden gleichzeitig."
        }
    }
}

/// The same relative intervals appear in the local walkthrough and the isolated timing view.
struct AdaptWindowDetail: View {
    typealias Window = TrioAdapt.BenchLink.Window
    let window: Window
    private var expired: Bool { window.remaining < 0 }

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            Label(Self.caption(window), systemImage: expired ? "clock.badge.exclamationmark" : "clock")
                .font(.subheadline.monospacedDigit().weight(.semibold))
            Text(bound)
                .font(.footnote)
                .foregroundStyle(.secondary)
            if !expired {
                Text("Momentaufnahme bis zur Abbruchgrenze. Der letzte Zeitpunkt zählt noch.")
                    .font(.caption)
                    .foregroundStyle(.secondary)
            }
        }
        .fixedSize(horizontal: false, vertical: true)
        .padding(12)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(.secondary.opacity(0.08), in: RoundedRectangle(cornerRadius: 12))
        .accessibilityElement(children: .combine)
        .accessibilityIdentifier("trioadapt.timing.window")
    }

    static func caption(_ window: Window) -> String {
        let stage: String
        switch window.stage {
        case .firstSensor: stage = "Erste Messung"
        case .nextSensor: stage = "Nächste Messung"
        case .queue: stage = "Gerätewarteschlange"
        case .reply: stage = "Treiberantwort"
        case .aps: stage = "APS-Takt"
        }
        let seconds = window.remaining
        if seconds < 0 { return stage + " · Frist verpasst" }
        if seconds == 0 { return stage + " · Grenze erreicht" }
        if seconds < 1 { return stage + " · unter 1 s übrig" }
        return stage + " · " + seconds.rounded(.down).formatted(.number.precision(.fractionLength(0))) + " s übrig"
    }

    private var bound: String {
        switch window.limiting {
        case .sensor: return "Maßgeblich sind die 120 Sekunden seit der Messung."
        case .callback: return "Maßgeblich sind die 60 Sekunden seit Annahme der Messung in Trio."
        case .both: return "Die 120 Sekunden ab Messung und die 60 Sekunden ab Annahme enden zusammen."
        case nil:
            if window.stage == .firstSensor { return "Bis zu 465 Sekunden ab Sitzungsstart." }
            return "Die Wartezeit endet 165 Sekunden nach dem nächsten Sollzeitpunkt im Fünf-Minuten-Raster."
        }
    }
}
