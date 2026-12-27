import Testing
@testable import Trio

@Suite("TrioAdapt · Integrated filter, meal controls and local ablations") struct RegimeExperimentTests {
    typealias TA = TrioAdapt
    typealias Replay = TA.Replay

    @Test("Switching procedures keeps one legal comparator, family and review policy at every step")  func selection() throws {
        var replay = Replay(policy: .spaced, method: .combined, dailyTrio: true)
        replay.procedureChoice = .regime
        #expect(replay.studyName == "TA‑10c")
        #expect(replay.policy == .fixed && !replay.dailyTrio)
        #expect(replay.family == .primary && replay.seed == 4101)
        #expect(replay.comparators == [.trio, .combined, .zero, .long])
        #expect(replay.preferredComparator == .combined)
        #expect(throws: Replay.Failure.invalidSample) { try replay.regimeLoop(for: .commonRegime) }
        #expect(throws: Replay.Failure.invalidSample) { try replay.run(.memory) }
        replay.scenarioChoice = .compression
        #expect(replay.seed == 5101 && replay.reviewChoices == [.fixed])
        replay.procedureChoice = .regimeMemory
        #expect(replay.preferredComparator == .memory)
        #expect(replay.comparators == [.trio, .memory, .commonRegime, .zero, .long])
        replay.family = .coordination
        #expect(replay.scenario == .up && replay.seed == 9201)
        #expect(replay.reviewChoices == [.fixed, .standard])
        #expect(replay.referenceChoice.resourceName == "TA07-301-9201")
        #expect(replay.referenceChoice.procedure == .first)
        #expect(throws: Replay.Failure.invalidSample) { try replay.run(.combined) }
        replay.procedureChoice = .first
        #expect(replay.family == .validation && replay.seed == 9101)
        #expect(replay.regimeNote(for: .trio) == nil)
        #expect(throws: Replay.Failure.invalidSample) { try replay.regimeLoop(for: .adapt) }
        #expect(throws: Replay.Failure.invalidSample) { try replay.run(.zero) }
    }

    @Test(
        "Names and model settings distinguish both possible changes",
        arguments: [false, true]
    )  func controls(memory: Bool) throws {
        var selection = Replay()
        selection.procedureChoice = memory ? .regimeMemory : .regime
        let labels = selection.comparators.map { selection.title(for: $0) }
        #expect(Set(labels).count == labels.count)
        #expect(selection.comparators.allSatisfy { selection.regimeNote(for: $0) != nil })
        for arm in [TA.Arm.adapt, .long, .zero] {
            let loop = try selection.regimeLoop(for: arm)
            #expect(loop.memory == memory)
            #expect(loop.response.index == 1)
            #expect(loop.parameters.index == 31)
            let mode: TA.RegimePosterior.Method = arm == .adapt ? .joint : (arm == .zero ? .zero : .long)
            #expect(loop.method == mode)
        }
        if memory {
            let loop = try selection.regimeLoop(for: .commonRegime)
            #expect(!loop.memory && loop.method == .joint)
        }
        selection.policy = .spaced
        #expect(throws: Replay.Failure.invalidSample) { try selection.run(.adapt) }
        selection.policy = .standard
        selection.seed = 9201
        #expect(throws: Replay.Failure.invalidSample) { try selection.run(.adapt) }
    }

    @Test("Phone, standalone filter and the actual previous controller agree for every displayed sample")  func integrated() throws {
        var replay = Replay(subject: 302, seed: 9201, scenario: .pulseDown, policy: .standard)
        replay.procedureChoice = .regime
        let trial = try TA.MealTrial(number: 302, seed: 9201, scenario: .pulseDown, policy: .standard)
        let world = trial.world()
        let response = try #require(TA.RegimeResponse(1))
        let loop = TA.RegimeLoop(parameters: .selected, method: .joint, response: response, memory: false)
        let adaptive = try replay.run(.adapt)
        let history = try #require(adaptive.history)
        #expect(history.points.count == 144)
        #expect(adaptive.appointments == nil)
        let sameWorld = try TA.Readout(samples: loop.simulate(world), history: history)
        #expect(adaptive == sameWorld)
        let prior = try TA.Readout(samples: TA.Coordination.combined.simulate(world))
        #expect(try replay.run(.combined) == prior)
        replay.procedureChoice = .regimeMemory
        #expect(try replay.run(.commonRegime) == adaptive)
        let memory = try TA.Readout(samples: TA.Coordination.memory.simulate(world))
        #expect(try replay.run(.memory) == memory)
        let withMemory = try replay.run(.adapt)
        let overlay = try #require(withMemory.history)
        let remembered = TA.RegimeLoop(parameters: .selected, method: .joint, response: response, memory: true)
        let standalone = try TA.Readout(samples: remembered.simulate(world), history: overlay)
        #expect(withMemory == standalone)
    }

    @Test("Local controls remove only the designated part of the estimator") func components() throws {
        var selection = Replay(scenario: .pulseUp)
        selection.procedureChoice = .regime
        let long = try #require(selection.run(.long).history)
        let zero = try #require(selection.run(.zero).history)
        #expect(long.points.allSatisfy { $0.estimate.brief == 0 })
        #expect(zero.points.allSatisfy { $0.estimate.bias == 0 })
        #expect(long.points.contains { abs($0.estimate.bias) > 0 })
        #expect(zero.points.contains { $0.estimate.brief > 0 })
    }
}
