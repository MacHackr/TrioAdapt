import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Reduced synthetic review opportunities")
struct CadenceTests {
    typealias TA = TrioAdapt

    @Test("Exact review boundaries, no extra opportunity at either end")
    func boundaries() {
        for policy in TA.ReviewPolicy.allCases {
            let actual = (-TA.day ... TA.length + TA.day).filter { policy.available(at: $0) }
            let days = policy == .fixed ? [] : policy == .spaced ? [2, 4] : [1, 2, 3, 4, 5]
            #expect(actual == days.map { TA.warmup + $0 * TA.day })
        }
    }

    @Test("A one-off evaluation of a skipped day has no effect on future decisions")
    func skipped() {
        let high = [Int](repeating: 182, count: TA.day)
        let low = [Int](repeating: 62, count: TA.day)
        var reviewer = TA.Reviewer()
        var hypothetical = reviewer
        #expect(hypothetical.review(.standard, at: 3 * TA.day, readings: high) == .up)
        #expect(reviewer.review(.spaced, at: 3 * TA.day, readings: high) == .none)
        #expect(reviewer.scale == 1)
        #expect(reviewer.review(.spaced, at: 4 * TA.day, readings: low) == .down)
        var next = reviewer
        #expect(next.review(.standard, at: 5 * TA.day, readings: high) == .blocked)
        #expect(reviewer.review(.spaced, at: 5 * TA.day, readings: high) == .none)
        #expect(reviewer.review(.spaced, at: 6 * TA.day, readings: high) == .up)
        #expect(reviewer.scale == 1)
        #expect(reviewer.review(.spaced, at: 7 * TA.day, readings: low) == .none)
        #expect(reviewer.review(.spaced, at: 8 * TA.day, readings: low) == .none)
    }

    /// Controlled sequence for examination of the observer only, without inference about glucose control.
    private struct Alternating: TA.VirtualPlant {
        var minute = 0
        var plasma: Double {
            let day = minute / (TA.day * 5)
            return day == 2 || day == 4 ? 198 : 120
        }

        var interstitial: Double { plasma }

        mutating func advance(
            unitsPerMinute _: Double, newMeal _: Double, perturbation _: TA.Perturbation
        ) throws {
            minute += 1
        }
    }

    private struct Neutral: TA.VirtualController {
        mutating func decide(_: TA.Observation) throws -> TA.BenchDecision {
            .init(state: .waiting)
        }
    }

    @Test("The reduced schedule examines one past day only and cannot catch up omitted data")
    func observer() throws {
        func run(_ policy: TA.ReviewPolicy) throws -> [TA.Trial.Sample] {
            let trial = TA.VirtualWorld(
                initialPlant: Alternating(), tape: Array(repeating: TA.Stimulus(), count: TA.length),
                startTime: TA.VirtualClock.baseline, policy: policy, allowRescue: false,
                profileAt: { TA.BenchProfile(TA.VirtualAdult.all[0], scale: $0) },
                perturbationAt: { _ in TA.Perturbation() }
            )
            return try trial.run(Neutral())
        }
        let daily = try run(.standard)
        let spaced = try run(.spaced)
        let fixed = try run(.fixed)
        #expect(daily.filter { $0.review != .none }.map(\.review) == [.up, .stable, .up, .stable, .stable])
        #expect(spaced.filter { $0.review != .none }.map(\.review) == [.stable, .stable])
        #expect(fixed.allSatisfy { $0.review == .none })
        #expect(zip(spaced, fixed).allSatisfy { $0.scale == $1.scale && $0.receipt == $1.receipt })
        #expect(zip(daily, spaced).prefix(TA.warmup + TA.day).allSatisfy { $0.receipt == $1.receipt })
        #expect(daily[TA.warmup + TA.day].scale != spaced[TA.warmup + TA.day].scale)
    }
}
