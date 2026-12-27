import Testing
@testable import Trio

@Suite("TrioAdapt · One prospective review deferral") struct DeferralRuleTests {
    typealias TA = TrioAdapt
    typealias Rule = TA.DeferralRule
    typealias Loop = TA.DeferralLoop
    typealias Model = TA.DeferralScore
    typealias Failure = TA.Metabolism.Failure

    let high = [Int?](repeating: 181, count: TA.day - 2)
    let flat = [Int?](repeating: 110, count: TA.day - 2)

    func model(_ threshold: Int) throws -> Model {
        try Model(weights: [-2] + [Int](repeating: 0, count: 14), threshold: threshold)
    }

    @Test("Exact integer windows, inclusive sensor bounds, clipping and coefficient limits") func features() throws {
        var prefix = [Int](repeating: 70, count: 10)
        prefix += Array(repeating: 180, count: 132)
        prefix += Array(repeating: 100, count: 71)
        prefix.append(171)
        prefix += Array(repeating: 110, count: 48)
        prefix += Array(repeating: 251, count: 18)
        prefix += Array(repeating: 399, count: 6)
        let result = try Model.features(prefix)
        #expect(result == [100, -48, 24, 10, 13, 100, 29, 100, 100, 69, 24, 0, 0, 100, 24])
        #expect(try model(-200).evaluate(result) == -200)
        #expect(try Model.features([Int](repeating: 400, count: 286)).last == 100)
        #expect(try Model.features([Int](repeating: 39, count: 286))[5] == -100)
        #expect(throws: Failure.self) { try Model.features(Array(prefix.dropFirst())) }
        #expect(throws: Failure.self) { try Model.features([401] + prefix.dropFirst()) }
        #expect(throws: Failure.self) { try Model(weights: [], threshold: 1) }
        #expect(throws: Failure.self) { try Model(weights: [Int](repeating: Int.min, count: 15), threshold: 0) }
        #expect(throws: Failure.self) { try model(Int.max) }
        #expect(throws: Failure.self) { try model(0).evaluate([99] + result.dropFirst()) }
        #expect(throws: Failure.self) { try model(0).evaluate(Array(result.dropLast()) + [101]) }
    }

    @Test("No invitation is withheld for missing, low, ambiguous, locked or late opportunities") func bounds() throws {
        var planner = Rule.Planner(.firstOpportunity)
        #expect(throws: Failure.self) { try planner.reserve(number: 2, prefix: high, locked: false) }
        #expect(throws: Failure.self) { try planner.reserve(number: 1, prefix: high + [181], locked: false) }
        #expect(throws: Failure.self) { try planner.reserve(number: 1, prefix: Array(high.dropFirst()), locked: false) }
        #expect(planner.next == 1)
        let gap = try planner.reserve(number: 1, prefix: [nil] + high.dropFirst(), locked: false)
        #expect(gap.scheduled && gap.directions == 2 && gap.features == nil)
        let low = try planner.reserve(number: 2, prefix: [69] + high.dropFirst(), locked: false)
        #expect(low.scheduled && low.directions == 2 && low.features == nil)
        let either = try planner.reserve(number: 3, prefix: [53] + high.dropFirst(), locked: false)
        #expect(either.directions == 3 && either.scheduled && either.features == nil)
        let blocked = try planner.reserve(number: 4, prefix: high, locked: true)
        #expect(!blocked.scheduled && blocked.directions == 0 && !blocked.deferred)
        let last = try planner.reserve(number: 5, prefix: high, locked: false)
        #expect(last.scheduled && !last.deferred && last.features == nil)
        #expect(!planner.considered && planner.next == 6)
        #expect(throws: Failure.self) { try planner.reserve(number: 6, prefix: high, locked: false) }
    }

    @Test("A possible change consumes the one opportunity, including a refusal or a tie") func threshold() throws {
        let justEnough = Array(high.prefix(71)) + flat.dropFirst(71)
        for limit in [-201, -200, -199] {
            var planner = try Rule.Planner(.learned(model(limit)))
            let first = try planner.reserve(number: 1, prefix: flat, locked: false)
            #expect(!first.scheduled && !planner.considered)
            let second = try planner.reserve(number: 2, prefix: justEnough, locked: false)
            #expect(second.score == -200 && second.directions == 2)
            #expect(second.deferred == (limit <= -200))
            #expect(second.scheduled == !second.deferred)
            #expect(planner.considered)
            let third = try planner.reserve(number: 3, prefix: high, locked: false)
            #expect(third.scheduled && third.score == nil && third.features == nil)
            var observer = TA.Reviewer()
            let end = TA.warmup + 2 * TA.day
            let values = justEnough.compactMap { $0 }
            #expect(observer.review(.standard, at: end, readings: values + [180, 180]) == .stable)
            #expect(observer.review(.standard, at: end, readings: values + [181, 181]) == .up)
        }
    }

    @Test("Full feedback matches daily and reachable baselines, including the meal policy") func compare() throws {
        let trial = TA.Trial(subject: TA.VirtualAdult.all[0], seed: 10992, scenario: .up, policy: .standard)
        for controller in TA.DeferralController.allCases {
            let world = trial.world
            var stamps: [Int] = []
            let daily = try Loop(controller: controller, rule: .daily).simulate(world) { stamps.append($0) }
            #expect(stamps == Array(stride(from: TA.hour, through: TA.length, by: TA.hour)))
            #expect(daily.reviews.allSatisfy { $0.decision.scheduled && $0.actual == $0.potential })
            let never = try Loop(controller: controller, rule: .reachable).simulate(world)
            if let source = TA.Coordination(rawValue: controller.rawValue) {
                let reference = try source.simulate(world)
                let bound = try TA.ReviewTiming.bound.simulate(world, controller: source)
                #expect(daily.samples == reference)
                #expect(never.samples == bound.samples)
            } else {
                let reference = try trial.run(TA.PredictiveController(learning: true))
                #expect(daily.samples == reference)
            }
            let always = try Loop(controller: controller, rule: .firstOpportunity).simulate(world)
            let taken = try Loop(controller: controller, rule: .learned(model(-200))).simulate(world)
            let refused = try Loop(controller: controller, rule: .learned(model(-199))).simulate(world)
            #expect(never.samples == refused.samples)
            #expect(taken.samples == always.samples)
            #expect(taken.reviews.filter { $0.decision.deferred }.count <= 1)
            #expect(taken.reviews.allSatisfy { $0.potential != "down" || $0.actual == "down" })
            if let event = taken.reviews.first(where: { $0.decision.deferred }) {
                let before = TA.warmup + event.decision.number * TA.day
                #expect(never.samples.prefix(before) == taken.samples.prefix(before))
                #expect(event.actual == "none")
                #expect(!taken.reviews[event.decision.number].decision.locked)
            }
        }
        var shifted = trial
        shifted.initialScale = 0.85
        let lower = try Loop(controller: .adapt, rule: .daily).simulate(shifted.world)
        let ordinary = try shifted.run(TA.PredictiveController(learning: true))
        #expect(lower.samples == ordinary)
        #expect(lower.samples.first?.scale == 0.85)
        let invalid = TA.Trial(subject: trial.subject, seed: 10992, scenario: .up, policy: .fixed)
        #expect(throws: Failure.self) { try Loop(controller: .adapt, rule: .daily).simulate(invalid.world) }
    }

    @Test("A cancelled request cannot publish a partial simulation") func cancel() async {
        let task = Task {
            try withUnsafeCurrentTask { current in
                current?.cancel()
                let trial = TA.Trial(subject: TA.VirtualAdult.all[0], seed: 10992, scenario: .up, policy: .standard)
                return try Loop(controller: .combined, rule: .reachable).simulate(trial.world)
            }
        }
        await #expect(throws: CancellationError.self) { try await task.value }
    }
}
