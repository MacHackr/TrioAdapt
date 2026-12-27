import Observation
import SwiftUI

extension AppDiagnostics {
    /// Diagnostics on this branch never change the sharing preferences of a regular Trio installation.
    @Observable final class StateModel: BaseStateModel<Provider> {
        override func subscribe() {}
    }
}

extension AppDiagnostics.StateModel: SettingsObserver {
    func settingsDidChange(_: TrioSettings) {}
}
