import Foundation

extension TrioAdapt {
    struct RegimeParameters: Sendable, Equatable {
        let index: Int
        let power: Double
        let onset, brief, sustained: Int
        let diffuse: Bool

        var valid: Bool {
            let powers = [0.12, 0.25, 0.45, 0.8, 1]
            let onsets = [48, 120, 240]
            guard (0 ..< 120).contains(index) else { return false }
            return power == powers[index / 24] && onset == onsets[index / 8 % 3] &&
                brief == (index / 4 % 2 == 0 ? 6 : 15) &&
                sustained == (index / 2 % 2 == 0 ? 80 : 192) &&
                diffuse == !index.isMultiple(of: 2)
        }
    }

    /// The two duration classes have exactly the same instantaneous observation law.
    /// Their posterior masses differ through time only. Synthetic bench experiments only.
    struct RegimePosterior: Sendable {
        enum Method: String, Sendable {
            case joint
            case long
            case zero
        }

        struct Estimate: Sendable, Equatable {
            let bias, change, spread: Double
            let down, neutral, up: Double
            let brief, sustained: Double
        }

        enum Failure: Error {
            case invalidObservation
        }

        private static let biases = [-0.18, -0.09, 0.0, 0.09, 0.18]
        private static let shifts = [0.0, -0.36, -0.24, -0.12, 0.12, 0.24, 0.36, -0.36, -0.24, -0.12, 0.12, 0.24, 0.36]
        private static let stationary = [1.0, 2, 1, 1, 2, 1]
        private static let redraw = 1.0 / 120
        private let p: RegimeParameters
        private let draw: [Double]
        private let start: [Double]
        private var first = true
        private(set) var unsupported = 0
        private(set) var mass: [Double]

        init?(_ parameters: RegimeParameters, method: Method = .joint) {
            guard parameters.valid else { return nil }
            p = parameters
            let narrow = [1.0, 4, 6, 4, 1].map { $0 / 16 }
            let prior = parameters.diffuse ? Array(repeating: 0.2, count: 5) : narrow
            let baseline = method == .zero ? [0.0, 0, 1, 0, 0] : prior
            let part = method == .long ? 0.0 : 0.5
            let brief = Self.stationary.map { $0 * part / 8 }
            let persistent = Self.stationary.map { $0 * (1 - part) / 8 }
            draw = [0] + brief + persistent
            let origin = [0.96] + (brief + persistent).map { $0 * 0.04 }
            start = baseline.flatMap { weight in origin.map { $0 * weight } }
            mass = start
        }

        mutating func reset() {
            first = true
            unsupported = 0
            mass = start
        }

        /// All transitions stay at the same static baseline. Simultaneous updates prevent
        /// a newly activated hypothesis from returning again within the same hour.
        private mutating func advance() {
            for b in 0 ..< 5 {
                let base = b * 13
                var next = [Double](repeating: 0, count: 13)
                var fresh = mass[base] / Double(p.onset)
                next[0] = mass[base] - fresh
                for state in 1 ... 12 {
                    let amount = mass[base + state]
                    let returned = amount / Double(state <= 6 ? p.brief : p.sustained)
                    let restarted = amount * Self.redraw
                    next[0] += returned
                    fresh += restarted
                    next[state] = amount - returned - restarted
                }
                for state in 0 ... 12 {
                    mass[base + state] = next[state] + draw[state] * fresh
                }
            }
        }

        /// edit is the known log change of the active virtual profile since initialization.
        /// Use the profile that produced the observed block, even if a new one begins now.
        mutating func observe(logits: [Int64]?, count: Int, prior: [Int64], edit: Double) throws {
            guard (0 ... 12).contains(count), edit.isFinite, abs(edit) <= 2,
                  prior.count == 11, prior.allSatisfy({ $0 >= -250_000 && $0 <= 0 }),
                  logits.map({ count >= 8 && $0.count == 11 && $0.allSatisfy { $0 >= -6_250_000 && $0 <= 6_250_000 } })
                  ?? true else { throw Failure.invalidObservation }

            if !first { advance() }
            first = false
            if let logits {
                unsupported = 0
                let score = zip(logits, prior).map { Double($0 - $1) / 10000 }
                let largest = score.max() ?? 0
                let centered = score.map { max(-6, $0 - largest) }
                for b in 0 ..< 5 {
                    for j in 0 ... 12 {
                        let amount = Self.biases[b] + Self.shifts[j] - edit
                        let position = min(10, max(0, amount / 0.12 + 5))
                        let low = Int(position)
                        let rest = position - Double(low)
                        let evidence = (1 - rest) * centered[low] + rest * centered[min(10, low + 1)]
                        mass[b * 13 + j] *= exp(p.power * evidence * Double(count) / 12)
                    }
                }
            } else {
                unsupported = min(6, unsupported + 1)
                if unsupported >= 6 {
                    mass = start
                    first = true
                    return
                }
            }

            let norm = mass.reduce(0, +)
            guard norm > 0, norm.isFinite else {
                reset()
                throw Failure.invalidObservation
            }
            for index in mass.indices { mass[index] /= norm }
        }

        var estimate: Estimate {
            var bias = 0.0
            var change = 0.0
            var second = 0.0
            var brief = 0.0
            var sustained = 0.0
            var down = 0.0
            var neutral = 0.0
            var up = 0.0
            for b in 0 ..< 5 {
                for j in 0 ... 12 {
                    let weight = mass[b * 13 + j]
                    let z = Self.shifts[j]
                    let total = Self.biases[b] + z
                    bias += weight * Self.biases[b]
                    change += weight * z
                    second += weight * total * total
                    if j == 0 {
                        neutral += weight
                    } else {
                        if j <= 6 { brief += weight } else { sustained += weight }
                        if z < 0 { down += weight } else { up += weight }
                    }
                }
            }
            let mean = bias + change
            return Estimate(
                bias: bias, change: change, spread: sqrt(max(0, second - mean * mean)),
                down: down, neutral: neutral, up: up, brief: brief, sustained: sustained
            )
        }
    }
}
