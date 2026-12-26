import Foundation
import Swinject
import Testing
@testable import Trio

/// Host-app tests. Exercise real service registrations without pairing a device.
@Suite("TrioAdapt · App command boundary", .serialized)
struct BenchInterlockTests {
    private func resolver() async throws -> Resolver {
        let stack = try await CoreDataStack.createForTests()
        return await TrioApp.makeResolver(adding: [TestAssembly(testContext: stack.newTaskContext())])
    }

    @Test("Ordinary and automatic requests receive exactly one definitive refusal", arguments: [false, true])
    func refused(automatic: Bool) async throws {
        let services = try await resolver()
        let aps = try #require(services.resolve(APSManager.self))
        var results: [BolusEnactmentResult] = []
        await aps.enactBolus(amount: 0.05, isSMB: automatic) { (result: BolusEnactmentResult) in
            results.append(result)
        }
        #expect(results.count == 1)
        guard case let .failed(_, error) = results.first else {
            Issue.record("The physical command was not refused")
            return
        }
        #expect(error as? TrioAdapt.BenchRestriction == .noDelivery)
        #expect(!aps.isLooping.value)
    }

    @Test("Neither standalone nor simulated legacy determinations use the live profile")
    func noLiveSettings() async throws {
        let services = try await resolver()
        let aps = try #require(services.resolve(APSManager.self))
        await #expect(throws: TrioAdapt.BenchRestriction.noDelivery) {
            try await aps.determineBasalSync()
        }
        let legacy = await aps.simulateDetermineBasal(simulatedCarbsAmount: 0, simulatedBolusAmount: 0, simulatedCarbsDate: nil)
        #expect(legacy == nil)
        var cancelled: [Bool] = []
        await aps.cancelBolus { success, _ in cancelled.append(success) }
        #expect(cancelled == [false])
        let device = try #require(services.resolve(DeviceDataManager.self) as? BaseDeviceDataManager)
        #expect(!device.automaticDosingEnabled)
    }
}
