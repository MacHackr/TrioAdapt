import Testing
@testable import Trio

@Suite("TrioAdapt · Reachable review events") struct ReviewTimingTests {
    typealias TA = TrioAdapt
    typealias Time = TA.ReviewTiming
    typealias Bound = TA.ReviewBound

    @Test("The lead time is measured before the next observed sample") func thresholds() throws {
        for minutes in [360, 60, 30, 15, 10, 5, 0] {
            let r = minutes / 5
            let values = [Int?](repeating: 110, count: TA.day - r)
            let flags = try Bound(prefix: values, remaining: r, locked: false)
            #expect(flags.possible == (r >= 3))
            #expect(!flags.up)
            #expect(try Bound(prefix: values, remaining: r, locked: true).bits == 0)
        }

        let high = [Int?](repeating: 181, count: 71)
        let flat = [Int?](repeating: 110, count: 215)
        let either = high + [53] + flat.dropLast()
        #expect(try Bound(prefix: high + flat, remaining: 2, locked: false).bits == 2)
        #expect(try Bound(prefix: either, remaining: 2, locked: false).bits == 3)
        let incomplete = [Int?](repeating: nil, count: 29)
        #expect(try Bound(prefix: incomplete + either.dropFirst(29), remaining: 2, locked: false).bits == 0)
        #expect(try Bound(prefix: Array(incomplete.dropFirst()) + either.dropFirst(28), remaining: 2, locked: false).bits == 1)
        #expect(throws: TA.Metabolism.Failure.self) { try Bound(prefix: [110], remaining: -1, locked: false) }
        #expect(throws: TA.Metabolism.Failure.self) { try Bound(prefix: either + [99], remaining: 2, locked: false) }
        #expect(throws: TA.Metabolism.Failure.self) { try Bound(prefix: [401], remaining: 287, locked: false) }
    }

    @Test("Ten-minute decisions agree with the original daily observer for every two-tick suffix category") func witnesses() throws {
        let options: [Int?] = [nil, 39, 54, 70, 181]
        let stamp = TA.warmup + TA.day
        for high in [0, 64, 70, 71, 72, 73] {
            for very in [0, 1, 2, 3] {
                for missing in [0, 28, 29] {
                    var prefix = [Int?](repeating: 190, count: high)
                    prefix += Array(repeating: 53, count: very)
                    prefix += Array(repeating: nil, count: missing)
                    prefix += Array(repeating: 120, count: 286 - prefix.count)
                    var mask = 0
                    for a in options {
                        for b in options {
                            var observer = TA.Reviewer()
                            let ending = (prefix + [a, b]).compactMap { $0 }
                            let event = observer.review(.standard, at: stamp, readings: ending)
                            if event == .down { mask |= 1 }
                            if event == .up { mask |= 2 }
                        }
                    }
                    #expect(try Bound(prefix: prefix, remaining: 2, locked: false).bits == mask)
                }
            }
        }
    }

    @Test("The late-only plan does not touch the rank input and an early invitation cannot be withdrawn") func proposals() throws {
        var seen = 0
        func early() -> [Int?] {
            seen += 1
            return Array(repeating: nil, count: 216)
        }
        let plain = try Time.bound.plan(number: 1, prefix: early(), locked: false)
        #expect(seen == 0)
        let earlyPlan = try Time.hybrid.plan(number: 1, prefix: early(), locked: false)
        #expect(seen == 1)
        let flat = [Int?](repeating: 110, count: 286)
        #expect(try plain.close(prefix: flat).invitation == .omitted)
        #expect(try earlyPlan.close(prefix: [Int?](repeating: nil, count: 286)).invitation == .advance)
        let possible = [Int?(49)] + flat.dropFirst()
        #expect(try plain.close(prefix: possible).invitation == .short)
        let locked = try Time.hybrid.plan(number: 2, prefix: early(), locked: true)
        #expect(try locked.close(prefix: possible).invitation == .omitted)
        #expect(throws: TA.Metabolism.Failure.self) { try earlyPlan.close(prefix: flat + [110]) }
        #expect(throws: TA.Metabolism.Failure.self) { try Time.bound.plan(number: 6, prefix: [], locked: false) }
        #expect(TA.NoticeModel.priority.up.threshold == -402_398_903)
        #expect(TA.NoticeModel.priority.down.threshold == -675_523_009)
        #expect(TA.NoticeModel.selected.up.threshold == nil)
    }

    @Test("Timing alone cannot change any glucose value or any profile change") func feedback() throws {
        let trial = TA.Trial(subject: TA.VirtualAdult.all[0], seed: 9067, scenario: .down, policy: .standard)
        let original = try TA.Coordination.memory.simulate(trial.world)
        for timing in Time.allCases {
            let run = try timing.simulate(trial.world, controller: .memory)
            let equal = zip(run.samples, original).allSatisfy {
                $0.step == $1.step && $0.sensor == $1.sensor && $0.plasma == $1.plasma &&
                    $0.scale == $1.scale && $0.decision == $1.decision && $0.receipt == $1.receipt
            }
            #expect(equal)
            #expect(run.reviews.count == 5)
            for item in run.reviews {
                #expect(item.potential == original[TA.warmup + item.decision.proposal.number * TA.day].review.rawValue)
                if !item.decision.scheduled {
                    #expect(item.actual == "none" && item.potential != "down" && item.potential != "up")
                }
            }
        }
        #expect(throws: TA.Metabolism.Failure.self) { try Time.bound.simulate(trial.world, controller: .current) }
        let invalid = TA.Trial(subject: TA.VirtualAdult.all[0], seed: 9067, scenario: .down, policy: .spaced)
        #expect(throws: TA.Metabolism.Failure.self) { try Time.hybrid.simulate(invalid.world, controller: .memory) }
    }
}
