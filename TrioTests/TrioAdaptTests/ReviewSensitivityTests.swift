import Testing
@testable import Trio

@Suite("TrioAdapt · Alternative daily review rules") struct ReviewSensitivityTests {
    typealias TA = TrioAdapt
    typealias Audit = TA.ReviewSensitivity
    typealias Rule = Audit.Rule
    typealias Tape = Audit.Tape
    let normal = Audit.Zones(valid: 288, inRange: 288, low: 0, veryLow: 0)
    let high = Audit.Zones(valid: 288, inRange: 215, low: 0, veryLow: 0)
    let boundary = Audit.Zones(valid: 288, inRange: 216, low: 0, veryLow: 0)
    let low = Audit.Zones(valid: 288, inRange: 276, low: 12, veryLow: 0)
    let zeros = [0, 0, 0, 0, 0]

    @Test("All 81 rules are distinct, with eight single shifts and one baseline") func grid() {
        #expect(Set(Rule.all).count == 81)
        #expect(Rule.all.count == 81)
        #expect(Rule.all.filter { $0.shifts == 1 }.count == 8)
        #expect(Rule.all.filter { $0.shifts == 0 } == [.baseline])
        #expect(Rule.baseline.code == "12_3_73_2")
        #expect(Rule.baseline.action(high, locked: false) == 1)
        #expect(Rule.baseline.action(high, locked: true) == 0)
        #expect(Rule.baseline.action(low, locked: false) == -1)
        #expect(Rule.baseline.action(boundary, locked: false) == 0)
        let both = Audit.Zones(valid: 288, inRange: 200, low: 3, veryLow: 3)
        #expect(Rule(maximumLow: 3).action(both, locked: false) == -1)
    }

    @Test("Any inconsistency on a shared day, including day six, stops the secondary comparison") func refuse() {
        let baseline = Tape(days: Array(repeating: normal, count: 6), actions: zeros)
        let bad = Audit.Zones(valid: 287, inRange: 287, low: 0, veryLow: 0)
        for day in 0 ..< 6 {
            for other in [boundary, bad] {
                var days = baseline.days
                days[day] = other
                #expect(Audit.History(fixed: baseline, daily: Tape(days: days, actions: zeros)) == nil)
            }
        }
        let falseEdit = Tape(days: baseline.days, actions: [1, 0, 0, 0, 0])
        #expect(Audit.History(fixed: falseEdit, daily: baseline) == nil)
        #expect(Audit.History(fixed: baseline, daily: falseEdit) == nil)
        #expect(Audit.History(fixed: baseline, daily: Tape(days: baseline.days, actions: [])) == nil)
    }

    @Test("New action counts are exact on day five, even with no sixth day in the evidence") func remaining() throws {
        for n in 0 ..< 5 {
            var days = Array(repeating: normal, count: 6)
            days[n] = boundary
            let same = Tape(days: days, actions: zeros)
            let history = try #require(Audit.History(fixed: same, daily: same))
            let result = history.evaluate(Rule(high: 72))
            #expect(result.observedDays == n + 1)
            #expect(result.firstChange == n + 1)
            #expect(result.lower == 1)
            #expect(result.upper == [3, 2, 2, 1, 1][n])
            #expect(!result.complete)
        }
    }

    @Test("Removing a first edit continues on the fixed history. A second divergence ends all evidence.") func noReentry() throws {
        let daily = Tape(days: [high, low, high, normal, normal, normal], actions: [1, 0, 1, 0, 0])
        let fixed = Tape(days: [high, normal, normal, normal, normal, normal], actions: zeros)
        let history = try #require(Audit.History(fixed: fixed, daily: daily))
        let same = history.evaluate(.baseline)
        #expect(same == Audit.Bound(lower: 2, upper: 2, observedDays: 6, firstChange: 0))
        #expect(history.evaluate(Rule(low: 13)) == same)
        #expect(history.evaluate(Rule(high: 74)) == Audit.Bound(lower: 0, upper: 0, observedDays: 6, firstChange: 1))
        let other = Tape(days: [high, low, normal, normal, normal, normal], actions: zeros)
        let fork = try #require(Audit.History(fixed: other, daily: daily))
        #expect(fork.evaluate(Rule(high: 74)) == Audit.Bound(lower: 1, upper: 2, observedDays: 2, firstChange: 1))
    }

    @Test("After an omitted edit when a prior one took place the fixed history is no longer available") func omitAfterChange() throws {
        let daily = Tape(days: [low, low, high, normal, normal, normal], actions: [-1, 0, 1, 0, 0])
        let fixed = Tape(days: [low, normal, normal, normal, normal, normal], actions: zeros)
        let history = try #require(Audit.History(fixed: fixed, daily: daily))
        #expect(history.evaluate(Rule(high: 74)) == Audit.Bound(lower: 1, upper: 2, observedDays: 3, firstChange: 3))
    }

    @Test("Two biased starts cannot hide opposite evidence") func starts() throws {
        let builder = CohortTests()
        let flat = try builder.readout()
        let fixed = try builder.readout(first: Array(repeating: 220, count: 73))
        let daily = try builder.readout(first: Array(repeating: 220, count: 73), edits: [TA.day])
        let records = try builder.rows(.offset) { key in
            let other = key.policy == .fixed ? fixed : daily
            return key.seed == 9301 ? (flat, other) : (other, flat)
        }
        let group = try TA.Cohort(.offset, records: records)
        let grids = try #require(group.rules)
        #expect(grids.map(\.seed) == [9301, 9302])
        let first = try #require(grids.first)
        let second = try #require(grids.last)
        #expect(first.count(.guaranteed) == 54)
        #expect(first.count(.guaranteed, single: true) == 7)
        #expect(first.count(.excluded) == 27)
        #expect(second.count(.excluded) == 81)
        #expect(first[.baseline]?.results[.up]?.upper == -4)
        #expect(second[.baseline]?.results[.down]?.lower == 4)
        #expect(first[.baseline]?.results[.up]?.example == nil)
        let example = try #require(first[Rule(high: 74)]?.results[.up]?.example)
        #expect(example.key.subject == 401 && example.key.seed == 9301)
        #expect(example.key.policy == .standard && example.key.scenario == .up)
        #expect(example.learned.firstChange == 0)
        #expect(example.original.firstChange == 1 && example.original.complete)
    }
}
