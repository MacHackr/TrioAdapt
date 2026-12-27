import Testing
@testable import Trio

@Suite("TrioAdapt · Stable twins in a complete group") struct StableContrastTests {
    typealias Group = TrioAdapt.Cohort

    @Test("Equal totals with opposite ranks have two different changes per profile") func ranks() throws {
        let fixtures = CohortTests()
        let normal = try fixtures.readout()
        let low = try fixtures.readout(first: [52])
        let group = try Group(.transfer, records: fixtures.rows(.transfer) { key in
            (key.scenario == .stable) == (key.seed == 8101) ? (normal, low) : (low, normal)
        })
        let all = try #require(group.stableContrast(.below70, scenario: .up, policy: .fixed))
        #expect(all.cases == 16 && all.lower == 8 && all.higher == 8 && all.equal == 0)
        #expect(all.extra == 0 && all.stable == 0 && all.observed == 0)
        let one = try #require(group.stableContrast(.tir, scenario: .pulseDown, policy: .standard, subject: 105))
        #expect(one.cases == 2 && one.lower == 1 && one.higher == 1)
        #expect(group.stableContrast(.below70, scenario: .up, policy: .standard, subject: 1) == nil)
        #expect(group.stableContrast(.rescues, scenario: .up, policy: .standard) == nil)
        #expect(group.stableContrast(.by24, scenario: .up, policy: .fixed) == nil)
        #expect(group.stableContrast(.tir, scenario: .stable, policy: .fixed) == nil)
        #expect(group.stableContrast(.changes, scenario: .pulseUp, policy: .fixed) == nil)
    }

    @Test("An advantage in stable conditions disappears after subtracting the matched difference") func edits() throws {
        let fixtures = CohortTests()
        let normal = try fixtures.readout()
        let changed = try fixtures.readout(first: Array(repeating: 192, count: 80), edits: [TrioAdapt.day])
        let group = try Group(.primary, records: fixtures.rows(.primary) { key in
            if key.policy == .fixed { return (normal, normal) }
            return key.scenario == .pulseUp ? (changed, normal) : (normal, changed)
        })
        let both = try #require(group.stableContrast(.changes, scenario: .down, policy: .standard))
        #expect(both.observed == -32 && both.stable == -32 && both.extra == 0 && both.equal == 32)
        let pulse = try #require(group.stableContrast(.changes, scenario: .pulseUp, policy: .standard, subject: 3))
        #expect(pulse.observed == 4 && pulse.stable == -4 && pulse.extra == 8 && pulse.higher == 4)
        let other = try Group(.validation, records: fixtures.rows(.validation) { _ in (normal, normal) })
        #expect(other.stableContrast(.changes, scenario: .up, policy: .standard) == nil)
    }
}
