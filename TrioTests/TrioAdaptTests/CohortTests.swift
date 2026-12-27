import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Complete local group comparisons") struct CohortTests {
    typealias TA = TrioAdapt
    typealias Group = TA.Cohort
    typealias Measure = Group.Measure
    typealias Key = Group.Key
    typealias Family = TA.Replay.Family

    func readout(
        first: [Int] = [],
        edits: [Int] = [],
        factors: [Double] = [],
        prior: Double = 1,
        missing: Bool = false
    ) throws -> TA.Readout {
        let n = TA.Readout.count
        var cgm: [Any] = first + Array(repeating: 110, count: n - first.count)
        if missing { cgm[0] = NSNull() }
        let values = factors + Array(repeating: 1.0, count: n - factors.count)
        let raw: [String: Any] = ["cgm": cgm, "edits": edits, "factors": values, "preFactor": prior, "rescueCount": 0]
        return try JSONDecoder().decode(TA.Readout.self, from: JSONSerialization.data(withJSONObject: raw))
    }

    func rows(
        _ family: Family, _ make: (Key) -> (TA.Readout, TA.Readout)
    ) throws -> [Group.Pair] {
        try Group.keys(family).map { key in
            let traces = make(key)
            return try Group.Pair(key: key, learned: Group.Counts(traces.0, key: key), original: Group.Counts(traces.1, key: key))
        }
    }

    @Test("The 720 required keys have exactly one procedure per plan and an available Trio comparator") func matrix() {
        var all = Set<Key>()
        let expected: [(Family, TA.Replay.Procedure, Int)] = [
            (.primary, .first, 320), (.transfer, .first, 160), (.validation, .combined, 80),
            (.coordination, .memory, 80), (.offset, .regime, 80)
        ]
        for (family, procedure, count) in expected {
            let keys = Group.keys(family)
            #expect(keys.count == count && Set(keys).count == count)
            #expect(keys.allSatisfy {
                $0.trial.family == family && $0.trial.procedure == procedure && $0.trial.comparators.contains(.trio)
                    && $0.trial.reviewChoices.contains($0.policy) && !$0.trial.isStress
            })
            all.formUnion(keys)
        }
        #expect(all.count == 720)
    }

    @Test("Missing, repeated or exchanged cases cannot be reported. One gap invalidates the denominator.") func integrity() throws {
        let baseline = try readout()
        let records = try rows(.validation) { _ in (baseline, baseline) }
        #expect(throws: Group.Failure.incomplete) { try Group(.validation, records: Array(records.dropLast())) }
        #expect(throws: Group.Failure.mismatched) { try Group(.validation, records: Array(records.reversed())) }
        var modified = records
        modified[0] = records[1]
        #expect(throws: Group.Failure.mismatched) { try Group(.validation, records: modified) }
        modified[0] = Group.Pair(key: records[0].key, learned: records[1].learned, original: records[0].original)
        #expect(throws: Group.Failure.mismatched) { try Group(.validation, records: modified) }
        let gap = try readout(missing: true)
        #expect(throws: Group.Failure.incomplete) { try Group.Counts(gap, key: records[0].key) }
        #expect(throws: TA.Replay.Failure.invalidSample) {
            try Group.Counts(readout(edits: [TA.day]), key: records[0].key)
        }
    }

    @Test(
        "The two strict criteria fail on a zero tie. Fewer edits plus equal or better glucose passes all fourteen."
    ) func strict() throws {
        let stable = try readout()
        let changed = try readout(first: Array(repeating: 192, count: 80), edits: [TA.day])
        let equal = try Group(.coordination, records: rows(.coordination) { _ in (stable, stable) })
        let checks = equal.checks()
        #expect(checks.count == 14 && checks.filter { $0.contrast.meets }.count == 12)
        #expect(checks.filter { !$0.contrast.meets }.allSatisfy { $0.contrast.measure == .changes })
        let improved = try Group(.coordination, records: rows(.coordination) { key in
            (stable, key.policy == .fixed ? stable : changed)
        })
        #expect(improved.checks().allSatisfy { $0.contrast.meets })
        #expect(improved.checks(subject: 301).count == 14 && improved.checks(subject: 299).isEmpty)
        let count = try #require(improved.contrast(.changes, scenario: .up, policy: .standard))
        #expect(count.delta == -8 && count.pairs.lower == 8 && count.profiles.lower == 8)
        #expect(improved.contrast(.changes, scenario: .down, policy: .fixed) == nil)
        #expect(improved.contrast(.rescues, scenario: .up, policy: .spaced) == nil)
        #expect(improved.contrast(.tir, scenario: .gap, policy: .fixed) == nil)
    }

    @Test("Opposing changes cancel within a profile. Ranking still opens the adverse seed first.") func cancellation() throws {
        let stable = try readout()
        let low = try readout(first: [53, 54, 69, 70, 180, 181])
        let group = try Group(.transfer, records: rows(.transfer) { key in
            if key.subject == 101 { return key.seed == 8101 ? (stable, low) : (low, stable) }
            return key.subject == 103 ? (stable, low) : (stable, stable)
        })
        let selected = try #require(group.contrast(.tir, scenario: .down, policy: .fixed))
        #expect(selected.delta == 8 && selected.profiles.higher == 1 && selected.profiles.equal == 7)
        #expect(selected.pairs.lower == 1 && selected.pairs.higher == 3 && selected.pairs.equal == 12)
        #expect(selected.items.first?.id.seed == 8102 && selected.items.first?.id.subject == 101)
        let lower = try #require(group.contrast(.below70, scenario: .down, policy: .fixed))
        let lowest = try #require(group.contrast(.below54, scenario: .down, policy: .fixed))
        #expect(lower.delta == -6 && lowest.delta == -2)
        #expect(lower.items.first?.id == selected.items.first?.id)
        #expect(lowest.items.first?.delta == 1)
        let subject = try #require(group.contrast(.below70, scenario: .down, policy: .fixed, subject: 101))
        #expect(subject.delta == 0 && subject.profiles.equal == 1 && subject.pairs.equal == 0)
    }

    @Test("Non-responders stay in the denominator. The end of a pulse resets the recovery clock.") func clocks() throws {
        let stable = try readout()
        let short = try readout(factors: Array(repeating: 1.2, count: TA.day))
        let prolonged = try readout(factors: Array(repeating: 1.2, count: TA.day * 3))
        let group = try Group(.offset, records: rows(.offset) { key in
            (key.seed == 9301 ? short : stable, prolonged)
        })
        let detections = try #require(group.contrast(.by24, scenario: .pulseUp, policy: .fixed))
        let recovered = try #require(group.contrast(.return24, scenario: .pulseUp, policy: .fixed))
        let falseShifts = try #require(group.contrast(.falseShift, scenario: .stable, policy: .fixed))
        #expect(detections.left == 4 && detections.right == 8)
        #expect(recovered.left == 8 && recovered.right == 0 && recovered.items.count == 8)
        #expect(falseShifts.left == 4 && falseShifts.right == 8)
        #expect(group.contrast(.return24, scenario: .up, policy: .fixed) == nil)
        #expect(group.contrast(.by48, scenario: .pulseDown, policy: .fixed) == nil)
        #expect(group.contrast(.by24, scenario: .stable, policy: .fixed) == nil)
        #expect(group.contrast(.by24, scenario: .up, policy: .standard) == nil)
    }

    @Test("Unavailable factor thresholds stay in the full denominator and out of the common subset") func rangeComparison() throws {
        let open = try readout(factors: Array(repeating: 1.2, count: TA.day))
        let closed = try readout(prior: 1.14)
        let group = try Group(.validation, records: rows(.validation) { key in
            (open, key.subject == 204 ? open : closed)
        })
        let all = try #require(group.contrast(.by24, scenario: .up, policy: .fixed))
        #expect(all.left == 8 && all.right == 1 && all.items.count == 8)
        #expect(all.common?.count == 1 && all.common?.first?.id.subject == 204)
        #expect(group.contrast(.by48, scenario: .up, policy: .fixed, subject: 201)?.common?.isEmpty == true)
        #expect(group.contrast(.by24, scenario: .down, policy: .fixed)?.common?.count == 8)
        #expect(group.contrast(.return24, scenario: .pulseUp, policy: .fixed)?.common == nil)
        let outside = try readout(factors: [1.21])
        let invalid = try rows(.validation) { _ in (open, outside) }
        #expect(throws: Group.Failure.mismatched) { try Group(.validation, records: invalid) }
    }

    @Test("Only a complete result for the active selection can be published")
    @MainActor func publications() async throws {
        let baseline = try readout()
        let valid = try Group(.validation, records: rows(.validation) { _ in (baseline, baseline) })
        let model = TrioAdaptCohorts()
        let stale = AsyncThrowingStream<Group.Event, Error>.makeStream()
        model.start(.validation, events: stale.stream)
        let fresh = AsyncThrowingStream<Group.Event, Error>.makeStream()
        model.start(.coordination, events: fresh.stream)
        stale.continuation.yield(.result(valid))
        stale.continuation.finish()
        fresh.continuation.yield(.progress(33))
        fresh.continuation.yield(.result(valid))
        fresh.continuation.finish()
        for _ in 0 ..< 1000 where model.running != nil { await Task.yield() }
        #expect(model.running == nil && model.error != nil && model.results.isEmpty)
        model.start(.validation, events: AsyncThrowingStream { stream in
            stream.yield(.progress(80))
            stream.yield(.result(valid))
            stream.finish()
        })
        for _ in 0 ..< 1000 where model.running != nil { await Task.yield() }
        #expect(model.running == nil && model.error == nil && model.results[.validation]?.family == .validation)
        model.start(.offset, events: AsyncThrowingStream { stream in
            stream.yield(.progress(50))
            stream.finish()
        })
        for _ in 0 ..< 1000 where model.running != nil { await Task.yield() }
        #expect(model.running == nil && model.error != nil && model.results[.offset] == nil)
        model.stop()
        #expect(model.progress == 0 && model.error == nil && model.results.count == 1)
    }

    @Test("A missing group never runs a partial adaptive sample") func missing() throws {
        var attempts = 0
        #expect(throws: Group.Failure.missingArchive) {
            try Group.compute(.validation, archive: { _ in throw Group.Failure.missingArchive }, simulate: { _ in
                attempts += 1
                return try readout()
            })
        }
        #expect(attempts == 0)
    }
}

extension CohortTests {
    @Test("More offers at fifteen minutes but fewer at ten for the same unaltered pair") func lateEvidence() throws {
        let stable = try readout()
        let earlyHigh = try readout(first: Array(repeating: 192, count: 80), edits: [TA.day])
        let source = try rows(.validation) { key in
            (stable, key.policy == .fixed ? stable : earlyHigh)
        }
        let group = try Group(.validation, records: source)
        let before = try #require(group.deadline(.quarter))
        #expect(before.cases == 40 && before.daily == 200)
        #expect(before.offers == 200 && before.referenceOffers == 160)
        #expect(before.more == 40 && before.both == 0 && before.withCGM == 0)
        #expect(before.edits == 0 && before.referenceEdits == 40)
        let later = try #require(group.deadline(.ten))
        #expect(later.offers == 0 && later.referenceOffers == 40)
        #expect(later.fewer == 40 && later.both == 40 && later.withCGM == 40)
        #expect(later.edits == before.edits && later.referenceEdits == before.referenceEdits)
        #expect(later.sameRuleDelta == -40 && later.timingDelta == -160)
        #expect(group.deadline(.end) == later)
        #expect(group.deadline(.ten, scenario: .up)?.daily == 40)
        #expect(group.deadline(.ten, subject: 203)?.referenceEdits == 5)
        #expect(group.deadline(.ten, scenario: .down, subject: 203)?.fewer == 1)
        #expect(group.deadline(.ten, subject: 3) == nil)
        #expect(group.deadline(.ten, scenario: .gap) == nil)
        #expect(Group.Deadline(source, at: .ten) == nil)
        #expect(Group.Deadline([], at: .ten) == nil)
    }

    @Test("Do not conflate paired improvements with equal totals or glucose protection") func deadlineBalance() throws {
        let stable = try readout()
        let low = try readout(first: [69])
        let changed = try readout(first: Array(repeating: 195, count: 80), edits: [TA.day])
        let group = try Group(.transfer, records: rows(.transfer) { key in
            guard key.policy == .standard else { return (stable, stable) }
            if key.subject == 101 { return key.seed == 8101 ? (low, changed) : (changed, stable) }
            return (stable, stable)
        })
        let total = try #require(group.deadline(.ten))
        #expect(total.cases == 80 && total.offers == 5 && total.referenceOffers == 5)
        #expect(total.more == 5 && total.same == 70 && total.fewer == 5)
        #expect(total.both == 5 && total.withCGM == 0)
        #expect(total.sameRuleDelta == 0)
        for lead in TA.ReviewCertainty.Lead.allCases {
            let item = try #require(group.deadline(lead, subject: 101))
            #expect(item.referenceEdits == 5 && item.edits == 5)
            #expect(item.more + item.same + item.fewer == item.cases)
            #expect(item.offers - item.daily == item.timingDelta + item.sameRuleDelta)
        }
    }
}

extension CohortTests {
    @Test("Benefits in different seeds never count as a joint success") func overlap() throws {
        let baseline = try readout()
        let changed = try readout(first: Array(repeating: 195, count: 80), edits: [TA.day])
        let low = try readout(first: [53])
        let rows = try rows(.transfer) { key in
            guard key.subject == 101 else { return (baseline, baseline) }
            if key.policy == .fixed {
                let miss = (key.scenario == .up && key.seed == 8101) || (key.scenario == .down && key.seed == 8102)
                return miss ? (low, baseline) : (baseline, baseline)
            }
            return (baseline, changed)
        }
        let group = try Group(.transfer, records: rows)
        let persistent = try #require(group.overlap(pulse: false))
        #expect(persistent.cases == 16 && persistent.both == 0 && persistent.neither == 14)
        #expect(persistent.upOnly == 1 && persistent.downOnly == 1 && persistent.referenceBoth == 2)
        let pulse = try #require(group.overlap(pulse: true, subject: 101))
        #expect(pulse.cases == 2 && pulse.both == 2 && pulse.referenceBoth == 2)
        #expect(pulse.upOnly == 0 && pulse.downOnly == 0 && pulse.neither == 0)
        #expect(group.overlap(pulse: false, subject: 999) == nil)
        let source = rows.filter { $0.key.scenario == .down || $0.key.scenario == .up }
        #expect(Group.Overlap(Array(source.reversed()), pulse: false) == persistent)
        #expect(Group.Overlap(Array(source.dropLast()), pulse: false) == nil)
        #expect(Group.Overlap(Array(source.dropLast()) + [source[0]], pulse: false) == nil)
        #expect(Group.Overlap(source, pulse: true) == nil)
        #expect(Group.Overlap([], pulse: false) == nil)
    }
}
