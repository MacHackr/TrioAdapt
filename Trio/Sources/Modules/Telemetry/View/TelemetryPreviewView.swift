import SwiftUI

/// The experimental target neither prepares a diagnostic payload for display nor offers a send action.
struct TelemetryPreviewView: View {
    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            Label("Diagnoseversand deaktiviert", systemImage: "lock.shield")
                .font(.headline)
            Text("TrioAdapt versendet keine Nutzungsstatistiken, anonymen Kontrollanfragen oder Absturzberichte.")
                .font(.subheadline)
            Text(
                "Das betrifft die App-Diagnose. Andere Dienste und Gerätetreiber können Netzwerkzugriff benötigen. Verwende nur einen isolierten Prüfstand ohne Menschen und ohne Insulin."
            )
            .font(.footnote)
            .foregroundStyle(.secondary)
        }
        .fixedSize(horizontal: false, vertical: true)
        .accessibilityIdentifier("trioadapt.diagnostics.local")
    }
}
