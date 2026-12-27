import CoreData
import Foundation
import Swinject
import Testing
@testable import Trio

/// No real driver or device request. Use the actual target's history spacing and sample type.
@Suite("TrioAdapt · CGM history and volatile input", .serialized) struct BenchStorageTests {
    @Test("The real Trio filter retains every fourth minute while the test clock admits every fifth") func separateCadences() async throws {
        let stack = try await CoreDataStack.createForTests()
        let context = stack.newTaskContext()
        let assembler = Assembler([
            StorageAssembly(),
            ServiceAssembly(),
            APSAssembly(),
            NetworkAssembly(),
            UIAssembly(),
            SecurityAssembly(),
            TestAssembly(testContext: context)
        ])
        let store = try #require(assembler.resolver.resolve(GlucoseStorage.self))
        try #require(store is BaseGlucoseStorage)
        let zero = Date(timeIntervalSince1970: 1_767_220_000)
        var link = TrioAdapt.BenchLink()
        link.begin(at: zero)
        let token = try #require(link.intake(from: .plugin))

        var history: [Int] = []
        var requests: [Int] = []
        var synced = zero.addingTimeInterval(-300)
        for minute in 0 ... 60 {
            let time = zero.addingTimeInterval(Double(minute * 60))
            let sample = BloodGlucose(
                sgv: 107,
                date: Decimal(Int(time.timeIntervalSince1970 * 1000)),
                dateString: time,
                glucose: 107
            )
            let previous = synced
            let filtered = store.filterTooFrequentGlucose([sample], at: previous)
            if let stored = filtered.last {
                history.append(minute)
                synced = stored.dateString
            }

            let selected = try #require(
                TrioAdapt.BenchReading([sample], after: previous, time: \.dateString, glucose: \.sgv)
            )
            let arrival = time.addingTimeInterval(1)
            if link.receive(token, value: selected.value, measured: selected.measured, now: arrival) {
                requests.append(minute)
                let pending = link.request(at: arrival)
                let ticket = try #require(pending)
                link.confirm(ticket, endpoint: .simulator, synchronized: arrival, reliable: true, now: arrival)
                link.advance(ticket, at: arrival)
            }
        }
        #expect(history == Array(stride(from: 0, through: 60, by: 4)))
        #expect(requests == Array(stride(from: 0, through: 60, by: 5)))
        #expect(link.status.ignored == 48)
        #expect(link.status.ticks == 13 && link.status.fault == nil)
    }
}
