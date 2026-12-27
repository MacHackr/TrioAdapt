import Foundation

extension TrioAdapt {
    /// TA-21. The loss is for a delayed proxy on one synthetic stream. No bound on a
    /// glucose outcome, a treatment decision or another controller's stream follows.
    struct ForecastPool: Sendable {
        enum Method: String, Sendable, CaseIterable { case pool, equal }
        enum Failure: Error, Equatable { case invalid, expired, bound }

        static let count = 5
        static let rates = [0.0, 1.0 / 96, 1.0 / 24, 1.0 / 6]
        static let lower = 1.0 / 1.45
        static let upper = 1.0 / 0.65
        static let uniform = [Double](repeating: 1.0 / Double(count), count: count)

        struct Label: Equatable, Sendable {
            let value, weight: Double

            init(value: Double, weight: Double) throws {
                guard (0 ... 1).contains(value), (0 ... 1).contains(weight) else { throw Failure.invalid }
                self.value = value
                self.weight = weight
            }

            init(basal: Double, meal: Double, activity: Double, change: Double, sensitivity: Double) throws {
                guard [basal, meal, activity, change, sensitivity].allSatisfy(\.isFinite),
                      basal > 0, meal >= 0, activity >= 0, sensitivity > 0,
                      (basal + meal).isFinite else { throw Failure.invalid }
                if activity == 0 {
                    try self.init(value: 0.5, weight: 0)
                    return
                }
                let inverse = (basal + meal - change / sensitivity) / activity
                guard inverse.isFinite else { throw Failure.invalid }
                let scaled = (inverse - lower) / (upper - lower)
                try self.init(value: min(1, max(0, scaled)), weight: min(1, activity / basal) * (basal / (basal + meal)))
            }

            func loss(_ issued: Double) -> Double {
                let error = value - issued
                return weight * error * error
            }
        }

        struct Ticket: Sendable, Equatable {
            let hour: Int
            let inputs: [Double]
            let weights: [Double]
            let forecast, unweighted: Double
            var factor: Double { 1 / (lower + forecast * (upper - lower)) }
        }

        struct Score: Sendable, Equatable {
            let ticket: Ticket
            let label: Label
            let bound: Double
            var loss: Double { label.loss(ticket.forecast) }
            var unweightedLoss: Double { label.loss(ticket.unweighted) }
        }

        let method: Method
        private(set) var hours = 0
        private var pending: Ticket?
        private var mass = [Double](repeating: 1.0 / Double(count * rates.count), count: count * rates.count)

        init(_ method: Method) {
            self.method = method
        }

        var weights: [Double] {
            var result = [Double](repeating: 0, count: Self.count)
            for i in mass.indices { result[i % Self.count] += mass[i] }
            return result
        }

        /// The square-loss substitution. Mix the two endpoint likelihoods, not the factors.
        static func combine(_ inputs: [Double], _ weights: [Double]) throws -> Double {
            guard inputs.count == count, weights.count == count, abs(weights.reduce(0, +) - 1) < 1E-12,
                  inputs.allSatisfy({ (0 ... 1).contains($0) }), weights.allSatisfy({ (0 ... 1).contains($0) })
            else { throw Failure.invalid }
            var left = 0.0, right = 0.0
            for i in inputs.indices {
                let a = inputs[i], b = 1 - a
                left += weights[i] * exp(-2 * a * a)
                right += weights[i] * exp(-2 * b * b)
            }
            let answer = 0.5 + 0.25 * log(right / left)
            guard let low = inputs.min(), let high = inputs.max(), answer >= low - 1E-12, answer <= high + 1E-12
            else { throw Failure.invalid }
            return min(high, max(low, answer))
        }

        mutating func issue(factors: [Double]) throws -> Ticket {
            guard pending == nil, hours < TrioAdapt.length / TrioAdapt.hour else { throw Failure.expired }
            guard factors.count == Self.count, factors.allSatisfy({ (0.65 ... 1.45).contains($0) })
            else { throw Failure.invalid }
            let inputs = factors.map { (1 / $0 - Self.lower) / (Self.upper - Self.lower) }
            let q = weights
            let ticket = try Ticket(
                hour: hours, inputs: inputs, weights: q, forecast: Self.combine(inputs, q),
                unweighted: Self.combine(inputs, Self.uniform)
            )
            pending = ticket
            return ticket
        }

        /// Scores a single outstanding hour. At most 192 complete blocks per eight-day trial.
        /// Even a path with unit loss every hour has representable likelihood exp(-384).
        mutating func record(_ ticket: Ticket, against label: Label) throws -> Score {
            guard ticket == pending, ticket.hour == hours, ticket.weights == weights, hours < TrioAdapt.length / TrioAdapt.hour
            else { throw Failure.expired }
            let p = Self.count
            let likelihood = ticket.inputs.map { exp(-2 * label.loss($0)) }
            var update = mass
            for i in mass.indices { update[i] *= likelihood[i % p] }
            let z = update.reduce(0, +)
            guard z.isFinite, z > 0 else { throw Failure.invalid }
            let result = Score(ticket: ticket, label: label, bound: -0.5 * log(z))
            guard result.loss <= result.bound + 1E-10 else { throw Failure.bound }
            if method == .pool {
                for (j, rate) in Self.rates.enumerated() {
                    let indices = (j * p) ..< ((j + 1) * p)
                    let share = rate * update[indices].reduce(0, +) / Double(p)
                    for i in indices { update[i] = ((1 - rate) * update[i] + share) / z }
                }
                guard update.allSatisfy({ $0.isFinite && $0 > 0 }), abs(update.reduce(0, +) - 1) < 1E-12
                else { throw Failure.invalid }
                mass = update
            }
            pending = nil
            hours += 1
            return result
        }
    }
}
