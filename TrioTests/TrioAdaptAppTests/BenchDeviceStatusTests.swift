import Foundation
import LoopKit
import MockKit
import Testing
@testable import Trio

@Suite("TrioAdapt · Pump status at the LoopKit boundary")
struct BenchDeviceStatusTests {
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
