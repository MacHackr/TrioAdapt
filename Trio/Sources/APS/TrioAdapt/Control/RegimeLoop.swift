import Foundation

extension TrioAdapt {
    /// A complete TA-10 virtual arm. No state persists across worlds.
    struct RegimeLoop: Sendable {
        let parameters: RegimeParameters
        let method: RegimePosterior.Method
        let response: RegimeResponse
        let memory: Bool

        func controller() throws -> RegimeController {
            guard let classifier = RegimeEvidence.learned,
                  let posterior = RegimePosterior(parameters, method: method)
            else { throw Metabolism.Failure.invalidInput }
            return RegimeController(classifier: classifier, posterior: posterior, response: response)
        }

        func simulate<P: VirtualPlant>(
            _ world: VirtualWorld<P>, progress: ((Int) -> Void)? = nil
        ) throws -> [Trial.Sample] {
            let prediction = try controller()
            if memory {
                var policy = try MealCoordinator(
                    .memory, forest: MealForest.compiled.get(), index: MealForest.selectedIndex
                )
                return try world.run(prediction, meals: &policy, progress: progress)
            }
            return try world.run(prediction, progress: progress)
        }
    }
}
