import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Local and archived reference display agreement") struct ReferenceAuditTests {
    typealias TA = TrioAdapt

    private func readout(
        first: [Int?] = [], baseline: Double = 1, factorAt: Int? = nil,
        edits: [Int] = [], rescues: Int = 0
    ) throws -> TA.Readout {
        struct Record: Encodable {
            let cgm: [Int?]
            let factors: [Double]
            let preFactor: Double
            let edits: [Int]
            let rescueCount: Int
        }
        let count = TA.Readout.count
        let image = Record(
            cgm: first + Array(repeating: 100, count: count - first.count),
            factors: (0 ..< count).map { $0 == factorAt ? 1.01 : 1 },
            preFactor: baseline, edits: edits, rescueCount: rescues
        )
        let data = try JSONEncoder().encode(image)
        let result = try JSONDecoder().decode(TA.Readout.self, from: data)
        try result.validate()
        return result
    }

    @Test("Missing observations do not become glucose or threshold differences") func zones() throws {
        let a = try readout(first: [100, 54, 53, nil, 70, 180, 181, 75])
        let b = try readout(first: [100, 53, 70, 51, nil, 181, 180, 79])
        let audit = TA.ReferenceAudit(archived: a, local: b)
        #expect(!audit.matches)
        #expect(audit.changedReadings == 5)
        #expect(audit.largestDifference == 17)
        #expect(audit.changedCoverage == 2)
        #expect(audit.differentRange == 3)
        #expect(audit.differentLow == 1)
        #expect(audit.differentVeryLow == 2)
        #expect(audit.firstStep == 1)
        #expect(audit.archived.measured == audit.local.measured)
    }

    @Test("Equal totals do not hide shifted edits, factors or a different warm-up") func timing() throws {
        let a = try readout(edits: [TA.day])
        let b = try readout(factorAt: 12, edits: [TA.day * 2])
        let audit = TA.ReferenceAudit(archived: a, local: b)
        #expect(audit.editDifference == 2)
        #expect(audit.archived == audit.local)
        #expect(audit.changedFactors == 1)
        #expect(audit.firstStep == 12)
        #expect(!audit.matches)
        let c = try readout(baseline: 1.001, edits: [TA.day])
        let warm = TA.ReferenceAudit(archived: a, local: c)
        #expect(warm.changedBaseline && !warm.matches && warm.firstStep == nil)
        let d = try readout(edits: [TA.day], rescues: 1)
        let rescue = TA.ReferenceAudit(archived: a, local: d)
        #expect(!rescue.matches && rescue.firstStep == nil)
    }

    @Test("A repeated calculation still uses the original archive") func history() throws {
        let a = try readout()
        let b = try readout(first: [65])
        var display = TA.ReferenceDisplay()
        display.receive(b, archived: false)
        #expect(display.audit == nil)
        display.receive(a, archived: true)
        #expect(display.fromArchive)
        #expect(display.audit == nil)
        display.receive(b, archived: false)
        #expect(!display.fromArchive && display.visible == b)
        #expect(display.audit?.differentLow == 1)
        display.receive(b, archived: false)
        #expect(display.audit?.matches == false)
        display.receive(a, archived: false)
        #expect(display.audit?.matches == true)
        display = TA.ReferenceDisplay()
        #expect(display.audit == nil && display.visible == nil && !display.fromArchive)
    }
}
