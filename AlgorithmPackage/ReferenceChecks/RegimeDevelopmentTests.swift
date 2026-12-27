import Testing
@testable import Trio

@Suite("TrioAdapt · Independent TA-10 development assignments") struct RegimeDevelopmentTests {
    typealias TA = TrioAdapt
    typealias Development = TA.RegimeDevelopment

    @Test("Reserved profiles and seeds are excluded")  func boundary() throws {
        for subject in [0, 3, 10, 106, 201, 305, 407, 900, 905] {
            #expect(throws: TA.Metabolism.Failure.invalidInput) { try Development(subject: subject, seed: 9994) }
        }
        for seed in [UInt64(9991), 10704] {
            #expect(throws: TA.Metabolism.Failure.invalidInput) { try Development(subject: 1, seed: seed) }
        }
        for subject in TA.ForecastTraining.subjects {
            for seed in UInt64(9992) ... 9999 {
                let trial = try Development(subject: subject, seed: seed)
                #expect(trial.hiddenLog(at: trial.design.onset - 1) == 0)
                #expect(trial.hiddenLog(at: 0) == 0)
                #expect(trial.design.onset >= 20 * TA.hour)
                #expect(trial.design.onset <= 75 * TA.hour)
                #expect(trial.events() == trial.events())
                #expect(trial.events().count == TA.length)
            }
        }
    }

    @Test("The first observation at a change cannot already know its effect")  func duration() throws {
        for seed in UInt64(9992) ... 9999 {
            let item = try Development(subject: 901, seed: seed)
            let d = item.design
            let change = Double(d.change) / 1000
            let second = Double(d.secondary) / 1000
            func shift(_ relative: Int) -> Double { item.hiddenLog(at: d.onset + relative) }
            switch item.shape {
            case .stable: #expect(shift(10) == 0)
            case .sustained: #expect(shift(0) == change && shift(7 * TA.day) == change)
            case .pulse: #expect(shift(d.duration - 1) == change && shift(d.duration) == 0)
            case .reversal: #expect(shift(d.duration + TA.day) == -change)
            case .gradual: #expect(shift(0) == 0 && shift(d.ramp) == change)
            case .separated:
                #expect(shift(d.duration) == 0)
                #expect(shift(d.duration + d.separation) == second)
                #expect(shift(d.duration + d.separation + d.duration2) == 0)
            case .oscillation: #expect(shift(TA.day) == 0 && shift(TA.day / 4) == change)
            case .second: #expect(shift(d.duration + TA.day) == second)
            }
        }
    }

    @Test("An independent recorder cannot alter receipt, outcome or later hidden state")  func capture() throws {
        for (number, seed) in [(1, UInt64(9993)), (903, UInt64(9995))] {
            let trial = try Development(subject: number, seed: seed)
            let (document, samples) = try TA.RegimeCapture.run(subject: number, seed: seed)
            let controller = TA.PredictiveController(learning: false)
            let original: [TA.Trial.Sample]
            switch trial.world() {
            case let .original(world): original = try world.run(controller)
            case let .additional(world): original = try world.run(controller)
            }
            let identical = samples == original
            #expect(identical)
            #expect(document.blocks.count == 191)
            #expect(document.blocks.first?.step == 12)
            #expect(document.blocks.last?.step == 2292)
            #expect(document.design == trial.design)
        }
    }
}
