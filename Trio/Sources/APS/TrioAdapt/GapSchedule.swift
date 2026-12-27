import Foundation

extension TrioAdapt {
    /// TA-08 missingness patterns, exclusively for an eight-day synthetic bench experiment.
    enum GapSchedule: String, CaseIterable, Sendable {
        case clean
        case pair
        case block
        case split
        case random
        case shifted
        case hourly
        case dense
        case once5
        case once90
        case once115
        case once120
        case once240

        private var singleDuration: Int? {
            switch self {
            case .once5: return 1
            case .once90: return 18
            case .once115: return 23
            case .once120: return 24
            case .once240: return 48
            default: return nil
            }
        }

        func indices(subject: Int, seed: UInt64, clock: Int) throws -> Set<Int> {
            guard subject > 0, (0 ..< day).contains(clock) else { throw Metabolism.Failure.invalidInput }
            if self == .clean { return [] }
            if let count = singleDuration {
                let start = warmup + 3 * hour
                return Set(start ..< start + count)
            }
            if self == .random {
                var state = seed ^ (UInt64(subject) &* 0xD1B5_4A32_D192_ED03) ^ 0x8CB9_2BA7_2F3D_8DD7
                var indices = Set<Int>()
                for start in stride(from: warmup, to: length, by: day) {
                    var daily = Set<Int>()
                    while daily.count < 6 {
                        state &+= 0x9E37_79B9_7F4A_7C15
                        var z = state
                        z = (z ^ (z >> 30)) &* 0xBF58_476D_1CE4_E5B9
                        z = (z ^ (z >> 27)) &* 0x94D0_49BB_1331_11EB
                        z ^= z >> 31
                        daily.insert(start + Int(z % UInt64(day)))
                    }
                    indices.formUnion(daily)
                }
                return indices
            }
            return Set((warmup ..< length).filter { step in
                let local = (step - warmup + clock) % day
                switch self {
                case .pair: return (25 ..< 28).contains(local % 144)
                case .block: return (25 ..< 31).contains(local)
                case .split: return local % 48 == 25
                case .shifted: return (31 ..< 34).contains(local % 144)
                case .hourly: return local % 12 == 1
                case .dense: return local % 6 == 1
                default: return false
                }
            })
        }

        func applying<P>(
            to world: VirtualWorld<P>, subject: Int, seed: UInt64, clock: Int
        ) throws -> VirtualWorld<P> {
            guard world.tape.count == length, !world.tape.contains(where: \.missing), world.allowRescue,
                  world.policy == .fixed || world.policy == .standard else { throw Metabolism.Failure.invalidInput }
            #if TRIO_ALGORITHM_PACKAGE
                guard world.alternateRescueTape == nil else { throw Metabolism.Failure.invalidInput }
            #endif
            var tape = world.tape
            for i in try indices(subject: subject, seed: seed, clock: clock) { tape[i].missing = true }
            return VirtualWorld(
                initialPlant: world.initialPlant, tape: tape, startTime: world.startTime,
                policy: world.policy, allowRescue: world.allowRescue,
                profileAt: world.profileAt, perturbationAt: world.perturbationAt
            )
        }
    }
}
