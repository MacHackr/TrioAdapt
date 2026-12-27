import Foundation
import LoopKit
import MockKit
import Testing
@testable import Trio

@Suite("TrioAdapt · Pump status at the LoopKit boundary")
struct BenchDeviceStatusTests {
    @Test("A recent sync time and active basal do not override signal loss in MockKit")
    func lostSignal() {
        let pump = MockPumpManager()
        pump.lastSync = Date()
        #expect(TrioAdapt.BenchReadiness.pump(pump) == .ready)
        pump.state.inSignalLoss = true
        #expect(pump.lastSync != nil)
        #expect(BaseDeviceDataManager.eligibleForBench(pump.status))
        #expect(TrioAdapt.BenchReadiness.pump(pump) == .signalLoss)
        pump.state.inSignalLoss = false
        #expect(TrioAdapt.BenchReadiness.pump(pump) == .ready)
        #expect(TrioAdapt.BenchReadiness.pump(nil) == .missing)
    }

    @Test("The sensor session, connection and warmup are independent requirements")
    func sensorStatus() {
        typealias Check = TrioAdapt.BenchReadiness
        #expect(Check.sensor(nil) == .missing)
        var status = CGMManagerStatus(hasValidSensorSession: true, device: nil)
        #expect(Check.ready.applying(status) == .ready)
        #expect(Check.signalLoss.applying(status) == .signalLoss)
        status.inSensorWarmup = true
        #expect(Check.ready.applying(status) == .warming)
        status.hasValidSensorSession = false
        status.inSensorWarmup = false
        #expect(Check.ready.applying(status) == .noSession)
        status.isInoperable = true
        #expect(Check.ready.applying(status) == .unavailable)
    }

    @Test("An inoperable, changing, bolusing or uncertain pump cannot confirm a tick")
    func states() {
        var status = MockPumpManager().status
        status.deliveryIsUncertain = false
        status.bolusState = .noBolus
        status.basalDeliveryState = .suspended(Date())
        #expect(BaseDeviceDataManager.eligibleForBench(status))
        status.basalDeliveryState = .active(Date())
        #expect(BaseDeviceDataManager.eligibleForBench(status))
        status.deliveryIsUncertain = true
        #expect(!BaseDeviceDataManager.eligibleForBench(status))
        status.deliveryIsUncertain = false
        status.bolusState = .initiating
        #expect(!BaseDeviceDataManager.eligibleForBench(status))
        status.bolusState = .noBolus
        let rejected: [PumpManagerStatus.BasalDeliveryState?] = [
            nil, .initiatingTempBasal, .cancelingTempBasal, .suspending, .resuming, .pumpInoperable
        ]
        for item in rejected {
            status.basalDeliveryState = item
            #expect(!BaseDeviceDataManager.eligibleForBench(status))
        }
    }
}
