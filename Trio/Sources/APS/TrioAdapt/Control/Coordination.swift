import Foundation

extension TrioAdapt {
    /// TA-07 as four closed synthetic interventions. No saved therapy values or device adapters participate.
    enum Coordination: String, Sendable, CaseIterable {
        case combined
        case constant
        case current
        case memory

        /// All evolving states are local to the individual eight-day simulation. Only the integer table is shared.
        func simulate<P: VirtualPlant>(
            _ world: VirtualWorld<P>, progress: ((Int) -> Void)? = nil
        ) throws -> [Trial.Sample] {
            let prediction = PredictiveController(experiment: .combined, options: .selected)
            let method: MealCoordinator.Method
            switch self {
            case .combined:
                return try world.run(prediction, progress: progress)
            case .constant: method = .constant
            case .current: method = .current
            case .memory: method = .memory
            }
            var decisions = try MealCoordinator(
                method, forest: MealForest.compiled.get(), index: MealForest.selectedIndex
            )
            return try world.run(prediction, meals: &decisions, progress: progress)
        }
    }
}

extension TrioAdapt.MealForest {
    static let compiled: Swift.Result<TrioAdapt.MealForest, Swift.Error> = Swift.Result {
        try TrioAdapt.MealForest(TrioAdapt.MealForest.archive)
    }
}
