import Combine
import Foundation
import LoopKit
import LoopKitUI

extension NightscoutConfig {
    final class Provider: BaseProvider, NightscoutConfigProvider {
        private let processQueue = DispatchQueue(label: "NightscoutConfigProvider.processQueue")
        @Injected() private var broadcaster: Broadcaster!

        func checkConnection(url: URL, secret: String?) -> AnyPublisher<Void, Error> {
            NightscoutAPI(url: url, secret: secret).checkConnection()
        }

        func getPumpSettings() -> PumpSettings {
            storage.retrieve(OpenAPS.Settings.settings, as: PumpSettings.self)
                ?? PumpSettings(from: OpenAPS.defaults(for: OpenAPS.Settings.settings))
                ?? PumpSettings(insulinActionCurve: 10.0, maxBolus: 10, maxBasal: 2)
        }

        func savePumpSettings(settings: PumpSettings) -> AnyPublisher<Void, Error> {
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
