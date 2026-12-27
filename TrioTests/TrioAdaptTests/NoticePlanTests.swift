import Testing
@testable import Trio

@Suite("TrioAdapt · Prospective review interventions") struct NoticePlanTests {
    typealias TA = TrioAdapt
    typealias Plan = TA.NoticePlan
    typealias Model = TA.NoticeModel

    private func constant(_ answer: Bool) -> Model {
        let rank = Model.Rank(intercept: 0, weights: Array(repeating: 0, count: 44), threshold: answer ? 0 : 1)
        return Model(up: rank, down: rank)
    }

    @Test("The six-hour block is inaccessible to all but the separate late experiment") func separation() throws {
        let day = [Int?](repeating: 115, count: 216)
        var calls = 0
        func future() -> [Int?] {
            calls += 1
            return Array(repeating: 55, count: 72)
        }
        for kind in Plan.allCases {
            for locked in [true, false] {
                for predicts in [true, false] {
                    let before = calls
                    let reservation = try kind.reserve(number: 3, prefix: day, locked: locked, model: constant(predicts))
                    let invitation = try reservation.resolve(future())
                    let usesLate = kind == .late && !locked && !predicts
                    #expect(calls == before + (usesLate ? 1 : 0))
                    #expect((invitation == .short) == usesLate)
                    if kind == .notice { #expect(invitation == (!locked && predicts ? .advance : .omitted)) }
                }
            }
        }
        #expect(calls == 1)
        let check = try Plan.late.reserve(number: 1, prefix: day, locked: false, model: constant(false))
        #expect(try check.resolve(Array(repeating: 70, count: 72)) == .omitted)
        #expect(try check.resolve(Array(repeating: nil, count: 72)) == .short)
        #expect(throws: TA.Metabolism.Failure.self) { try check.resolve([60]) }
        #expect(throws: TA.Metabolism.Failure.self) {
            try Plan.notice.reserve(number: 6, prefix: day, locked: false, model: constant(false))
        }
    }

    @Test("Calendar controls exactly reproduce their original trajectories") func controls() throws {
        func world(_ policy: TA.ReviewPolicy) -> TA.VirtualWorld<TA.Metabolism> {
            TA.Trial(subject: TA.VirtualAdult.all[0], seed: 9067, scenario: .down, policy: policy).world
        }
        let daily = world(.standard)
        let spaced = world(.spaced)
        for controller in [TA.Coordination.combined, .memory] {
            let reference = try controller.simulate(daily)
            let other = try controller.simulate(spaced)
            let dailyRun = try Plan.daily.simulate(daily, controller: controller, model: constant(false))
            let spacedRun = try Plan.spaced.simulate(daily, controller: controller, model: constant(true))
            #expect(dailyRun.samples == reference)
            #expect(spacedRun.samples == other)
            #expect(dailyRun.reviews.filter(\.scheduled).count == 5)
            #expect(spacedRun.reviews.filter(\.scheduled).map(\.reservation.number) == [2, 4])
            let unlocked = try Plan.unlocked.simulate(daily, controller: controller, model: constant(false))
            let always = try Plan.notice.simulate(daily, controller: controller, model: constant(true))
            #expect(unlocked.samples == always.samples)
            let equivalent = zip(unlocked.samples, reference).allSatisfy {
                $0.scale == $1.scale && $0.sensor == $1.sensor && $0.plasma == $1.plasma &&
                    $0.receipt == $1.receipt && $0.decision == $1.decision
            }
            #expect(equivalent)
        }
        #expect(throws: TA.Metabolism.Failure.self) {
            try Plan.daily.simulate(spaced, controller: .combined, model: constant(true))
        }
        #expect(throws: TA.Metabolism.Failure.self) {
            try Plan.notice.simulate(daily, controller: .current, model: constant(true))
        }
    }

    /// Scheduling fixture only. It guarantees five potential changes regardless of controller performance.
    private struct ConstantSignal: TA.VirtualPlant {
        let plasma = 69.0
        let interstitial = 69.0
        mutating func advance(unitsPerMinute _: Double, newMeal _: Double, perturbation _: TA.Perturbation) {}
    }

    @Test("Even repeated missed opportunities cannot change a suppressed world") func omissions() throws {
        func setup(_ policy: TA.ReviewPolicy) -> TA.VirtualWorld<ConstantSignal> {
            let source = TA.Trial(subject: TA.VirtualAdult.all[1], seed: 9068, scenario: .stable, policy: policy).world
            return TA.VirtualWorld(
                initialPlant: ConstantSignal(), tape: Array(repeating: TA.Stimulus(), count: TA.length),
                startTime: source.startTime, policy: policy, allowRescue: true, profileAt: source.profileAt,
                perturbationAt: source.perturbationAt
            )
        }
        let outcome = try Plan.notice.simulate(setup(.standard), controller: .combined, model: constant(false))
        let fixedWorld = try TA.Coordination.combined.simulate(setup(.fixed))
        let unchanged = outcome.samples == fixedWorld
        #expect(unchanged)
        #expect(outcome.reviews.allSatisfy { !$0.scheduled && $0.actual == "none" && !$0.reservation.locked })
        #expect(outcome.reviews.count == 5)
        #expect(outcome.reviews.allSatisfy { $0.potential == "down" })
    }
}
