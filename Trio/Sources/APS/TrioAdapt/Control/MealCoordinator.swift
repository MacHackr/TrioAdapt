import Foundation

extension TrioAdapt {
    /// Bounded choices only in VirtualWorld. Never instantiated by the device timing path.
    struct MealCoordinator: MealPolicy, Sendable {
        enum Method: String, CaseIterable, Sendable {
            case constant
            case current
            case memory
        }

        private let method: Method
        private let forest: MealForest
        private let index: Int
        private var history = MealMemory()
        private(set) var counts = [Int](repeating: 0, count: 4)

        init(_ method: Method, forest: MealForest, index: Int) throws {
            guard MealForest.indices.contains(index) else { throw MealForest.Failure.invalidSelection }
            self.method = method
            self.forest = forest
            self.index = index
        }

        mutating func select(_ request: Observation, after previous: BenchDecision?) throws -> MealLevel {
            let action = try history.advance(request, after: previous) { features in
                if method == .constant { return .first }
                guard request.sensor != nil else { return .nominal }
                let useHistory = method == .memory
                let vector = useHistory ? features : Array(features.prefix(MealMemory.currentOnly))
                let sums = try forest.sum(vector, withMemory: useHistory)
                let value = try MealForest.minimum(sums, index: index)
                guard let level = MealLevel(rawValue: value) else { throw MealForest.Failure.invalidSelection }
                return level
            }
            if request.announcedGrams > 0 { counts[action.rawValue] += 1 }
            return action
        }
    }
}
