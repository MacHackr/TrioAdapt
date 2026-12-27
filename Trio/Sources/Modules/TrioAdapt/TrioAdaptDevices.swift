import LoopKit
import LoopKitUI
import MockKit
import SwiftUI
import Swinject

struct AdaptDeviceView: View {
    private typealias Link = TrioAdapt.BenchLink
    let resolver: Resolver
    @State private var acknowledged = false
    @State private var confirming = false
    @State private var unavailable = false
    private let runtime = TrioAdapt.BenchRuntime.shared

    private struct Equipment {
        let cgm: String
        let pump: String
        let ready: Bool
    }

    /// Keep driver references in Trio. Neither a reference nor an identifier enters the test state.
    private var equipment: Equipment {
        let cgm = resolver.resolve(FetchGlucoseManager.self)
        let pump = resolver.resolve(DeviceDataManager.self)?.pumpManager
        let sensorLabel: String
        let sensorReady: Bool
        switch cgm?.cgmGlucoseSourceType {
        case .some(.simulator):
            sensorLabel = "Simulator"
            sensorReady = cgm?.glucoseSource is GlucoseSimulatorSource
        case .some(.plugin):
            sensorLabel = "Lokales Plugin"
            if let status = cgm?.cgmManager?.cgmManagerStatus {
                sensorReady = status.hasValidSensorSession && !status.inSensorWarmup && !status.isInoperable
            } else {
                sensorReady = false
            }
        case .some(.nightscout),
             .some(.xdrip):
            sensorLabel = "Externe Quelle"
            sensorReady = false
        default:
            sensorLabel = "Nicht verbunden"
            sensorReady = false
        }
        let pumpLabel = pump == nil ? "Nicht verbunden" : pump is MockPumpManager ? "Simulator" : "Gerätetreiber"
        let pumpReady = pump.map { BaseDeviceDataManager.eligibleForBench($0.status) } ?? false
        return Equipment(cgm: sensorLabel, pump: pumpLabel, ready: sensorReady && pumpReady)
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            AdaptCard {
                Label("Nur isolierter Prüfstand", systemImage: "lock.shield")
                    .font(.headline)
                Text(
                    "Keine Verbindung zu Menschen, kein Insulin, keine Therapiehardware. Gerätetreiber können bei Einrichtung und Statusabfragen mit der Pumpe kommunizieren."
                )
                .fixedSize(horizontal: false, vertical: true)
                Text(
                    "Der Test prüft Zeitstempel und die Verarbeitung in Trio. Die Rückmeldung an den Algorithmus kommt ausschließlich aus einer virtuellen Pumpe."
                )
                .font(.subheadline)
                .foregroundStyle(.secondary)
                Toggle("Die physische Trennung ist gewährleistet.", isOn: $acknowledged)
                    .onChange(of: acknowledged) { _, accepted in
                        if !accepted { runtime.stop() }
                    }
            }
            if !acknowledged {
                AdaptDiagnosticCard()
            } else {
                TimelineView(.periodic(from: .now, by: 1)) { _ in
                    let state = runtime.status
                    let devices = equipment
                    VStack(alignment: .leading, spacing: 16) {
                        configuration(devices, active: state.active)
                        timing(state, ready: devices.ready)
                    }
                    .onChange(of: devices.ready, initial: true) { _, ready in
                        if !ready { runtime.stop(.unavailable) }
                    }
                }
            }
        }
        .onDisappear {
            runtime.stop(.interrupted)
            acknowledged = false
        }
        .confirmationDialog("Zeitprüfung starten?", isPresented: $confirming, titleVisibility: .visible) {
            Button("Isolierten Test starten") {
                guard acknowledged, equipment.ready else {
                    unavailable = true
                    return
                }
                runtime.begin()
            }
            Button("Abbrechen", role: .cancel) {}
        } message: {
            Text(
                "Ausschließlich lokale Testsignale ohne Personenbezug. Die Messung endet im Hintergrund oder beim Verlassen des Gerätetests."
            )
        }
        .alert("Gerätestatus hat sich geändert", isPresented: $unavailable) {
            Button("OK", role: .cancel) {}
        }
    }

    private func configuration(_ devices: Equipment, active: Bool) -> some View {
        AdaptCard {
            Text("Trio-Geräteeinstellungen").font(.headline)
            NavigationLink {
                Screen.cgm.view(resolver: resolver)
                    .toolbar(.visible, for: .navigationBar)
            } label: {
                LabeledContent("Sensor", value: devices.cgm)
                Image(systemName: "chevron.right").font(.footnote.weight(.bold))
            }
            .frame(minHeight: 44)
            .disabled(active)
            Divider()
            NavigationLink {
                Screen.pumpConfig.view(resolver: resolver)
                    .toolbar(.visible, for: .navigationBar)
            } label: {
                LabeledContent("Pumpe", value: devices.pump)
                Image(systemName: "chevron.right").font(.footnote.weight(.bold))
            }
            .frame(minHeight: 44)
            .disabled(active)
            Text("Zuerst mit den Simulatoren prüfen. Externe Datenquellen wie Nightscout und xDrip liefern keinen Prüftakt.")
                .font(.footnote).foregroundStyle(.secondary)
        }
    }

    private func timing(_ state: Link.Status, ready: Bool) -> some View {
        AdaptCard {
            Text("Vom Sensor zum APS-Takt").font(.headline)
            Label(phaseText(state.phase), systemImage: state.active ? "waveform.path.ecg" : "pause.circle")
                .font(.subheadline.weight(.semibold))
                .foregroundStyle(AdaptPalette.adaptive)
            if let cause = state.fault {
                Text(reason(cause)).foregroundStyle(.secondary)
            }
            if let result = state.confirmation {
                Text(confirmation(result))
                    .font(.subheadline)
                    .fixedSize(horizontal: false, vertical: true)
            }
            if let offset = state.syncOffset {
                LabeledContent(
                    "Pumpenzeit relativ zum Sensor",
                    value: offset.formatted(.number.precision(.fractionLength(1))) + " s"
                )
            }
            LabeledContent("Verarbeitete Takte", value: String(state.ticks))
            LabeledContent("Davon mit Wartephase", value: String(state.waiting))
            LabeledContent("Übersprungene Werte", value: String(state.ignored))
            if let latency = state.latency {
                LabeledContent("Letzte Latenz", value: latency.formatted(.number.precision(.fractionLength(2))) + " s")
            }
            if let date = state.lastTick {
                LabeledContent("Letzter Takt", value: date.formatted(date: .omitted, time: .standard))
            }
            Divider()
            if state.active {
                Button("Sitzung beenden und leeren", role: .destructive) {
                    runtime.stop()
                }
                .buttonStyle(.bordered)
            } else {
                if !ready {
                    Text("Benötigt werden eine verfügbare lokale Sensorquelle und ein stabiler Pumpenstatus.")
                        .font(.footnote).foregroundStyle(.secondary)
                }
                Button {
                    confirming = true
                } label: {
                    Label("Zeitprüfung starten", systemImage: "timer")
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, 4)
                }
                .buttonStyle(.borderedProminent)
                .disabled(!ready)
                .accessibilityIdentifier("trioadapt.startTiming")
            }
            Text(
                "Ein Takt benötigt eine neue Sensormessung und eine frische Synchronisierung. Ein erfolgreicher Takt belegt keine Abgabe und keine Glukosewirkung."
            )
            .font(.footnote).foregroundStyle(.secondary)
        }
    }

    private func phaseText(_ phase: Link.Phase) -> String {
        switch phase {
        case .off: return "Ausgeschaltet"
        case .sensor: return "Warte auf neuen Sensorwert"
        case .refresh: return "Warte auf Pumpenstatus"
        case .awaitingLoop: return "Warte auf APS-Takt"
        case .running: return "Letzter Takt verarbeitet"
        case .stopped: return "Sitzung unterbrochen"
        }
    }

    private func confirmation(_ result: Link.Confirmation) -> String {
        switch result {
        case .current: return "Synchronisierung liegt im Messfenster."
        case .uncertain: return "Kein eindeutiger, stabiler Pumpenstatus."
        case .missing: return "Der Treiber lieferte keinen Zeitstempel."
        case .invalid: return "Der Zeitstempel ist ungültig."
        case .future: return "Die Synchronisierung liegt in der Zukunft."
        case .repeated: return "Der Treiber meldet keine neuere Synchronisierung als im letzten Takt."
        case .cached: return "Die letzte Synchronisierung liegt vor der Sensormessung."
        case .tooOld: return "Die letzte Synchronisierung ist mehr als zwei Minuten alt."
        }
    }

    private func reason(_ fault: Link.Fault) -> String {
        switch fault {
        case .changed: return "Mindestens eine Quelle wurde gewechselt."
        case .clock: return "Die Zeitstempel sind widersprüchlich."
        case .sensor: return "Der Sensorwert oder die Sitzung ist ungültig."
        case .expired: return "Das Zeitfenster für den nächsten Messpunkt oder die Antwort ist verstrichen."
        case .missingPump: return "Die Pumpenverbindung fehlt."
        case .pump: return "Die Pumpenbestätigung ist veraltet, fehlt oder ist nicht eindeutig."
        case .unavailable: return "Die Quelle ist nicht verfügbar."
        case .interrupted: return "Der Test wurde unterbrochen. Der interne Zustand ist gelöscht."
        case .model: return "Die virtuelle Rückmeldung wurde verworfen."
        }
    }
}
