import Foundation

extension TrioAdapt {
    /// TA-14. An experimental invitation to a simulated profile review.
    /// No glucose prediction, therapeutic setting, device or clock is exposed here.
    struct DeferralScore: Equatable, Sendable {
        static let count = 15
        let weights: [Int]
        let threshold: Int

        init(weights: [Int], threshold: Int) throws {
            // Fixed-point units; even the worst allowed product stays inside a signed 64-bit integer.
            guard weights.count == Self.count,
                  weights.allSatisfy({ (-1_000_000_000 ... 1_000_000_000).contains($0) }),
                  (-2_000_000_000_000 ... 2_000_000_000_000).contains(threshold)
            else { throw Metabolism.Failure.invalidInput }
            self.weights = weights
            self.threshold = threshold
        }

        func evaluate(_ inputs: [Int]) throws -> Int {
            guard inputs.count == weights.count, inputs.allSatisfy({ (-100 ... 100).contains($0) }),
                  inputs.first == 100 else { throw Metabolism.Failure.invalidInput }
            return zip(weights, inputs).reduce(0) { $0 + $1.0 * $1.1 }
        }

        static func features(_ values: [Int]) throws -> [Int] {
            guard values.count == day - 2, values.allSatisfy({ (39 ... 400).contains($0) }) else {
                throw Metabolism.Failure.invalidInput
            }
            func mean(_ slice: ArraySlice<Int>) -> Int { slice.reduce(0, +) / slice.count }
            let recent = values.suffix(72)
            let previous = values.dropLast(72).suffix(72)
            guard let last = values.last, let minimum = recent.min(), let maximum = recent.max() else {
                throw Metabolism.Failure.invalidInput
            }
            let recentMean = mean(recent)
            var features: [Int] = [100, values.filter { $0 > 180 }.count - 72]
            features.append(values.filter { $0 > 250 }.count)
            features.append(values.filter { $0 < 95 }.count)
            features += [mean(values[...]) - 140, last - 140, recentMean - 140]
            features += [mean(values.suffix(24)) - 140, mean(values.suffix(6)) - 140]
            features.append(recentMean - mean(previous))
            features.append(recent.filter { $0 > 180 }.count)
            features.append(recent.filter { $0 < 110 }.count)
            features += [minimum - 110, maximum - 180]
            features.append(values.reversed().prefix(while: { $0 > 180 }).count)
            return features.map { max(-100, min(100, $0)) }
        }
    }

    /// The only permissible input at a review is the prefix already present ten minutes earlier.
    enum DeferralRule: Sendable, Equatable {
        case daily
        case reachable
        case firstOpportunity
        case learned(DeferralScore)

        struct Decision: Sendable, Equatable, Encodable {
            let number: Int
            let locked: Bool
            let directions: Int
            let features: [Int]?
            let score: Int?
            let deferred: Bool
            let scheduled: Bool
        }

        struct Planner: Sendable {
            let rule: DeferralRule
            private(set) var considered = false
            private(set) var next = 1

            init(_ rule: DeferralRule) {
                self.rule = rule
            }

            mutating func reserve(number: Int, prefix: [Int?], locked: Bool) throws -> Decision {
                guard number == next, (1 ... 5).contains(number) else { throw Metabolism.Failure.invalidInput }
                let bound = try ReviewBound(prefix: prefix, remaining: 2, locked: locked)
                let eligible = !considered && number < 5 && bound.up && !bound.down &&
                    prefix.allSatisfy { ($0 ?? 0) >= 70 }
                var features: [Int]?
                var score: Int?
                var deferred = false
                if eligible {
                    let values = try DeferralScore.features(prefix.compactMap { $0 })
                    features = values
                    switch rule {
                    case .daily,
                         .reachable: break
                    case .firstOpportunity: deferred = true
                    case let .learned(model):
                        let result = try model.evaluate(values)
                        score = result
                        deferred = result >= model.threshold
                    }
                    considered = true
                }
                next += 1
                return Decision(
                    number: number, locked: locked, directions: bound.bits, features: features, score: score,
                    deferred: deferred, scheduled: rule == .daily || (bound.possible && !deferred)
                )
            }
        }
    }
}
