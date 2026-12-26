import Foundation

extension TrioAdapt {
    /// Compare confirmed insulin and a profile-only counterfactual after sending
    /// both through the same delay line. A meal fully covered by its declared
    /// input cancels, even when carbohydrate absorption is badly modeled.
    struct MatchedEstimate: Sendable {
        private struct Evidence: Sendable {
            var delivered = 0.0
            var scheduled = 0.0

            mutating func add(_ observed: Double, _ nominal: Double, basal: Double, horizon: Double) -> Double {
                let retention = exp(-1 / horizon)
                if scheduled == 0 {
                    scheduled = basal / (1 - retention)
                    delivered = scheduled
                }
                delivered = retention * delivered + observed
                scheduled = retention * scheduled + nominal
                return delivered / scheduled
            }
        }

        private var fast = Evidence()
        private var slow = Evidence()
        private(set) var spread = 0.15

        mutating func update(_ window: BalanceWindow, sensitivity: Double) -> Double {
            let b = window.basal
            let expected = window.scheduled
            guard expected.isFinite, expected > 0 else { return 1 }
            // Limit the influence of a single sensor offset. In a meal window a
            // transient rise is expected, and is weak evidence of a true shift.
            let mealLoad = min(2, max(0, (expected - b) / b))
            let error = window.mean - (123 + 8 * mealLoad)
            let residual = max(-0.4 * b, min(0.35 * b, error / (4 * sensitivity)))
            let corrected = max(0, window.insulin + residual)
            let brief = fast.add(corrected, expected, basal: b, horizon: 5)
            let sustained = slow.add(corrected, expected, basal: b, horizon: 15)
            spread = min(0.24, max(0.075, 0.075 + abs(brief - sustained)))
            return 0.40 * brief + 0.60 * sustained
        }
    }
}
