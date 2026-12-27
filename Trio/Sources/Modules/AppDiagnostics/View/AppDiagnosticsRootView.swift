import SwiftUI
import Swinject

extension AppDiagnostics {
    struct RootView: BaseView {
        let resolver: Resolver
        @State var state = StateModel()
        @Environment(\.colorScheme) var colorScheme
        @Environment(AppState.self) var appState

        var body: some View {
            ScrollView {
                VStack(alignment: .leading, spacing: 18) {
                    AdaptCard { TelemetryPreviewView() }
                    AdaptDiagnosticCard()
                }
                .padding()
            }
            .background(appState.trioBackgroundColor(for: colorScheme))
            .onAppear(perform: configureView)
            .navigationTitle("App-Diagnose")
            .navigationBarTitleDisplayMode(.inline)
        }
    }
}
