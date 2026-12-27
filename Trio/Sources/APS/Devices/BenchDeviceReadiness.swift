import LoopKit

/// Snapshot only public driver flags. The value carries no device reference or identifier.
extension TrioAdapt.BenchReadiness {
    init(connection: LoopKit.DeviceManager) {
        self.init(
            onboarded: connection.isOnboarded,
            signalLoss: connection.inSignalLoss,
            inoperable: connection.isInoperable
        )
    }

    static func pump(_ manager: LoopKit.PumpManager?) -> Self {
        guard let manager else { return .missing }
        let connection = Self(connection: manager)
        guard connection == .ready else { return connection }
        return connection.pumpStatus(stable: BaseDeviceDataManager.eligibleForBench(manager.status))
    }

    static func sensor(_ manager: LoopKit.CGMManager?) -> Self {
        guard let manager else { return .missing }
        let connection = Self(connection: manager)
        guard connection == .ready else { return connection }
        return connection.applying(manager.cgmManagerStatus)
    }

    func applying(_ status: CGMManagerStatus) -> Self {
        sensorStatus(
            valid: status.hasValidSensorSession,
            warming: status.inSensorWarmup,
            inoperable: status.isInoperable
        )
    }
}
