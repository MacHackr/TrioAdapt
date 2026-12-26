import Foundation

extension TrioAdapt {
    static let hour = 12
    static let day = 288
    static let warmup = 2 * day
    static let length = warmup + 6 * day

    enum Scenario: String, CaseIterable, Sendable {
        case stable, up, down, pulseUp, pulseDown
        case rampUp, rampDown, briefUp, briefDown, reverse
        case peripheral, hepatic, slowAbsorption
        case bias, compression, gap, unannounced
        case mildUp, mildDown, strongUp, strongDown

        /// Elapsed time in 5-minute steps since the end of the run-in. Never passed to a controller.
        func change(at elapsed: Int) -> Perturbation {
            guard elapsed >= 0 else { return Perturbation() }
            let ramp = min(1.0, Double(elapsed) / Double(3 * day))
            switch self {
            case .stable, .bias, .compression, .gap, .unannounced: return Perturbation()
            case .up: return Perturbation(1.25)
            case .down: return Perturbation(0.75)
            case .pulseUp: return Perturbation(elapsed < day ? 1.25 : 1)
            case .pulseDown: return Perturbation(elapsed < day ? 0.75 : 1)
            case .briefUp: return Perturbation(elapsed < 6 * hour ? 1.25 : 1)
            case .briefDown: return Perturbation(elapsed < 6 * hour ? 0.75 : 1)
            case .rampUp: return Perturbation(1 + 0.25 * ramp)
            case .rampDown: return Perturbation(1 - 0.25 * ramp)
            case .reverse: return Perturbation(elapsed < 3 * day ? 1.25 : 0.75)
            case .peripheral: return Perturbation(1.25, hepatic: 1)
            case .hepatic: return Perturbation(1, hepatic: 1.25)
            case .slowAbsorption: return Perturbation(1, absorption: elapsed < day ? 0.60 : 1)
            case .mildUp: return Perturbation(1.12)
            case .mildDown: return Perturbation(0.88)
            case .strongUp: return Perturbation(1.4)
            case .strongDown: return Perturbation(0.6)
            }
        }
    }

    /// SplitMix64 for repeatable simulation stimuli. Draws are consumed before either arm starts.
    private struct Generator {
        var state: UInt64

        mutating func uniform() -> Double {
            state &+= 0x9E37_79B9_7F4A_7C15
            var z = state
            z = (z ^ (z >> 30)) &* 0xBF58_476D_1CE4_E5B9
            z = (z ^ (z >> 27)) &* 0x94D0_49BB_1331_11EB
            return (Double((z ^ (z >> 31)) >> 11) + 0.5) / 9_007_199_254_740_992
        }

        mutating func normal() -> Double {
            let r = sqrt(-2 * log(uniform()))
            return r * cos(2 * Double.pi * uniform())
        }
    }

    struct Stimulus: Equatable, Sendable {
        var meal = 0.0
        var reported = 0.0
        var noise = 0.0
        var missing = false
    }

    /// All exogenous draws are paired across controllers AND scenarios. No exposure of the tape to a policy.
    static func stimuli(subject: Int, seed: UInt64, scenario: Scenario) -> [Stimulus] {
        var rng = Generator(state: seed ^ (UInt64(subject) &* 0xD1B5_4A32_D192_ED03))
        var tape = [Stimulus](repeating: Stimulus(), count: length)
        for start in stride(from: 0, to: length, by: day) {
            for (slot, nominal) in [(90, 43.0), (156, 63.0), (228, 70.0)] {
                let step = start + slot + Int(rng.uniform() * 17) - 8
                let amount = (nominal * (0.65 + 0.70 * rng.uniform())).rounded()
                let declared = (amount * min(1.3, max(0.7, 1 + 0.12 * rng.normal()))).rounded()
                let missed = scenario == .unannounced && start >= warmup && slot == 156
                tape[step].meal = amount
                tape[step].reported = missed ? 0 : declared
            }
        }
        let bias = 2 * rng.normal()
        var noise = 6 * rng.normal()
        let rho = 0.84
        for step in tape.indices {
            noise = rho * noise + 6 * sqrt(1 - rho * rho) * rng.normal()
            tape[step].noise = noise + bias
            let elapsed = step - warmup
            guard elapsed >= 0 else { continue }
            let local = elapsed % day
            switch scenario {
            case .bias where elapsed < 2 * day: tape[step].noise += 25
            case .compression where (30 ..< 39).contains(local):
                tape[step].noise -= 55 * sin(Double(local - 29) * .pi / 10)
            case .gap where (5 * hour ..< 9 * hour).contains(local): tape[step].missing = true
            default: break
            }
        }
        return tape
    }

    enum ReviewPolicy: String, CaseIterable, Sendable {
        case fixed, standard, strict, lenient, spaced

        /// Programmed study opportunities only. This never schedules a real reminder or changes an app setting.
        func available(at step: Int) -> Bool {
            guard self != .fixed, step > warmup, step < length, step.isMultiple(of: day) else { return false }
            return self != .spaced || (step - warmup).isMultiple(of: 2 * day)
        }
    }

    enum ReviewEvent: String, Sendable {
        case none, inadequate, stable, blocked, limit, up, down
    }

    struct Reviewer: Sendable {
        private var tenths = 10
        private var previousEdit: Int?
        var scale: Double { Double(tenths) / 10 }

        /// A synthetic observer. It sees neither the controller's internal estimate nor the true perturbation.
        mutating func review(_ policy: ReviewPolicy, at step: Int, readings: [Int]) -> ReviewEvent {
            guard policy.available(at: step) else { return .none }
            guard readings.count * 10 >= day * 9 else { return .inadequate }
            let low = readings.filter { $0 < 70 }.count * 100
            let veryLow = readings.filter { $0 < 54 }.count * 100
            let high = readings.filter { $0 > 180 }.count * 100
            let n = readings.count
            let lowLimit = policy == .strict ? 2 : policy == .lenient ? 6 : 4
            let highLimit = policy == .strict ? 20 : policy == .lenient ? 30 : 25
            let direction: Int
            if low > lowLimit * n || veryLow > n {
                direction = -1
            } else if high > highLimit * n, low < n {
                direction = 1
            } else {
                return .stable
            }
            if let previousEdit, step - previousEdit < 2 * day { return .blocked }
            guard (7 ... 13).contains(tenths + direction) else { return .limit }
            tenths += direction
            previousEdit = step
            return direction > 0 ? .up : .down
        }
    }
}
