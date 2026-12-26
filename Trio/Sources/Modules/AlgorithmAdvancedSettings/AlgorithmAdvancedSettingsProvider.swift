import Combine
import Foundation
import LoopKit
import LoopKitUI

extension AlgorithmAdvancedSettings {
    final class Provider: BaseProvider, AlgorithmAdvancedSettingsProvider {
        private let processQueue = DispatchQueue(label: "AlgorithmAdvancedSettingsProvider.processQueue")
        @Injected() private var broadcaster: Broadcaster!

        func settings() -> PumpSettings {
            storage.retrieve(OpenAPS.Settings.settings, as: PumpSettings.self)
                ?? PumpSettings(from: OpenAPS.defaults(for: OpenAPS.Settings.settings))
                ?? PumpSettings(insulinActionCurve: 10.0, maxBolus: 10, maxBasal: 2)
        }

        func savePreferences(_ preferences: Preferences) {
            storage.save(preferences, as: OpenAPS.Settings.preferences)
            processQueue.async {
                self.broadcaster.notify(PreferencesObserver.self, on: self.processQueue) {
                    $0.preferencesDidChange(preferences)
                }
            }
        }

        func save(settings: PumpSettings) -> AnyPublisher<Void, Error> {
            func save(_ settings: PumpSettings) {
                storage.save(settings, as: OpenAPS.Settings.settings)
                processQueue.async {
                    self.broadcaster.notify(PumpSettingsObserver.self, on: self.processQueue) {
                        $0.pumpSettingsDidChange(settings)
                    }
                }
            }

            guard deviceManager?.pumpManager == nil else {
                return Fail<Void, Error>(error: TrioAdapt.BenchRestriction.noDelivery).eraseToAnyPublisher()
            }
            save(settings)
            return Just(()).setFailureType(to: Error.self).eraseToAnyPublisher()
        }
    }
}
