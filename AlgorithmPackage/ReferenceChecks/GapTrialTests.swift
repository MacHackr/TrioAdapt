import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Loss schedules and diagnostic evidence") struct GapTrialTests {
    typealias TA = TrioAdapt
    typealias Schedule = TA.GapSchedule

    @Test("Equal coverage with distinct fragmentation, phase and sampling patterns") func schedule() throws {
        for clock in [0, 3, 42, 105, 212, 287] {
            var drawings: [Set<Int>] = []
            let totals = [0, 36, 36, 36, 36, 36, 144, 288, 1, 18, 23, 24, 48]
            for (pattern, total) in zip(Schedule.allCases, totals) {
                let gaps = try pattern.indices(subject: 8, seed: 4101, clock: clock)
                drawings.append(gaps)
                #expect(gaps.count == total)
                #expect(gaps.allSatisfy { (TA.warmup ..< TA.length).contains($0) })
                if total == 36 {
                    for d in 0 ..< 6 {
                        let count = gaps.filter { ($0 - TA.warmup) / TA.day == d }.count
                        #expect(count == 6)
                    }
                }
            }
            #expect(Set(drawings).count == 13)
            let first = try Schedule.random.indices(subject: 8, seed: 4101, clock: 0)
            let second = try Schedule.random.indices(subject: 8, seed: 4102, clock: 0)
            #expect(drawings[4] == first)
            #expect(first != second)
        }
    }

    @Test("Only prespecified worlds are accepted") func rejects() {
        for (number, seed, scenario, policy) in [
            (1, 4101, TA.Scenario.down, TA.ReviewPolicy.fixed),
            (101, 8102, .up, .standard),
            (201, 9101, .stable, .spaced),
            (7, 4102, .reverse, .fixed),
            (201, 9201, .up, .fixed)
        ]
        {
            let attempt = {
                try TA.GapTrial.run(subject: number, seed: UInt64(seed), scenario: scenario, policy: policy)
            }
            if scenario == .reverse {
                #expect(throws: TA.GapTrial.Failure.self) { try attempt() }
            } else {
                #expect(throws: TA.Metabolism.Failure.self) { try attempt() }
            }
        }
        #expect(throws: TA.Metabolism.Failure.self) {
            try Schedule.block.indices(subject: 1, seed: 4101, clock: 288)
        }
    }

    @Test("Repeated short losses no longer prevent attempts, while long losses and intact runs agree") func observable() throws {
        let trial = TA.Trial(subject: TA.VirtualAdult.all[0], seed: 882, scenario: .up, policy: .fixed)
        let result = try TA.GapTrial.measure(
            trial.world, subject: 1, seed: trial.seed, scenario: .up, clock: 0, schedules: [.clean, .pair, .once120]
        )
        #expect(result.samples.count == 12)
        #expect(result.evidence.traces.count == 12)
        let first = TA.warmup + 25
        for (i, info) in result.evidence.traces.enumerated() {
            #expect(info.events.count == TA.length)
            let rows = result.samples[i]
            let blindUpdate = rows.contains {
                $0.sensor == nil && info.events[$0.step] == TA.EvidenceEvent.estimated.rawValue
            }
            #expect(!blindUpdate)
            if info.pattern == "pair" {
                let updated = info.events[first...].contains(TA.EvidenceEvent.estimated.rawValue)
                #expect(updated == (info.mode != "restart"))
            }
        }
    }
}
