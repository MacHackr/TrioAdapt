#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    extension TrioAdapt {
        /// Several independent worlds may have exactly the same observation history.
        /// This synchronous pool is local to one batch and requires a value-semantic controller.
        /// Parent membership is never discarded when determining the next history class.
        final class PrefixPool<C: VirtualController> {
            enum Failure: Error {
                case invalidStep
                case incompleteStep
            }

            struct Cursor: VirtualController {
                fileprivate let pool: PrefixPool
                private var parent = 0
                private var step = 0

                fileprivate init(_ pool: PrefixPool) {
                    self.pool = pool
                }

                mutating func decide(_ input: Observation) throws -> BenchDecision {
                    let child = try pool.transition(input, parent: parent, at: step)
                    step += 1
                    parent = child
                    return pool.children[child].decision
                }
            }

            private struct Child {
                let parent: Int
                let input: Observation
                let state: C
                let decision: BenchDecision
            }

            private let width: Int
            private var step = 0
            private var states: [C]
            private var children: [Child] = []
            private var classes: [Int] = []

            init(_ initial: C, width: Int) throws {
                guard width > 0 else { throw Failure.incompleteStep }
                self.width = width
                states = [initial]
            }

            func cursor() -> Cursor { Cursor(self) }

            private func transition(_ input: Observation, parent: Int, at current: Int) throws -> Int {
                guard current == step, states.indices.contains(parent), classes.count < width else {
                    throw Failure.invalidStep
                }
                if let index = children.firstIndex(where: { $0.parent == parent && $0.input == input }) {
                    classes.append(index)
                    return index
                }
                var state = states[parent]
                let decision = try state.decide(input)
                let index = children.count
                children.append(Child(parent: parent, input: input, state: state, decision: decision))
                classes.append(index)
                return index
            }

            func finish() throws -> [Int] {
                guard classes.count == width, !children.isEmpty else { throw Failure.incompleteStep }
                let result = classes
                states = children.map(\.state)
                children.removeAll(keepingCapacity: true)
                classes = []
                step += 1
                return result
            }
        }

        enum ReferenceBatch {
            struct Evidence: Encodable {
                let subject: Int
                let seed: UInt64
                let arm: String
                let scenarios: [String]
                let policies: [String]
                let classes: [[Int]]
                let calls: Int
            }

            struct Result {
                let evidence: Evidence
                let traces: [[Trial.Sample]]
            }

            static var cells: [(Scenario, ReviewPolicy)] {
                TransferTrial.scenarios.flatMap { [($0, .fixed), ($0, .standard)] }
            }

            static func run(arm: String, subject: Int, seed: UInt64) throws -> Result {
                if (3 ... 10).contains(subject), (4101 ... 4104).contains(seed) {
                    let worlds = cells.map { scenario, policy in
                        Trial(
                            subject: VirtualAdult.all[subject - 1], seed: seed, scenario: scenario, policy: policy
                        ).world
                    }
                    if arm == "sigmoid" {
                        return try simulate(
                            worlds, controller: DynamicReference(sigmoid: true), arm: arm, subject: subject, seed: seed
                        )
                    }
                    if arm == "trio" {
                        return try simulate(worlds, controller: Reference(), arm: arm, subject: subject, seed: seed)
                    }
                }
                if arm == "trio", let profile = Hovorka.Parameters.all.first(where: { $0.number == subject }) {
                    let worlds = try cells.map { scenario, policy in
                        try TransferTrial(subject: profile, seed: seed, scenario: scenario, policy: policy).world()
                    }
                    return try simulate(worlds, controller: Reference(), arm: arm, subject: subject, seed: seed)
                }
                if arm == "trio", (201 ... 208).contains(subject) {
                    let worlds = try cells.map { scenario, policy in
                        try ForecastTrial(number: subject, seed: seed, scenario: scenario, policy: policy).world()
                    }
                    return try simulate(worlds, controller: Reference(), arm: arm, subject: subject, seed: seed)
                }
                if arm == "trio", (301 ... 308).contains(subject) {
                    let worlds = try cells.map { scenario, policy in
                        try MealTrial(number: subject, seed: seed, scenario: scenario, policy: policy).world()
                    }
                    return try simulate(worlds, controller: Reference(), arm: arm, subject: subject, seed: seed)
                }
                throw Metabolism.Failure.invalidInput
            }

            static func simulate<P, C: VirtualController>(
                _ worlds: [VirtualWorld<P>], controller: C, arm: String, subject: Int, seed: UInt64,
                steps: Int = length
            ) throws -> Result {
                guard worlds.count == cells.count else { throw Metabolism.Failure.invalidInput }
                let pool = try PrefixPool(controller, width: worlds.count)
                var states = try worlds.map { try VirtualWorld<P>.Evolution($0, initial: pool.cursor(), steps: steps) }
                var meals = ProfileMeals()
                var traces = Array(repeating: [Trial.Sample](), count: states.count)
                var classes: [[Int]] = []
                var calls = 0
                for _ in 0 ..< steps {
                    for i in states.indices {
                        traces[i].append(try states[i].next(meals: &meals))
                    }
                    let groups = try pool.finish()
                    classes.append(groups)
                    calls += Set(groups).count
                }
                let evidence = Evidence(
                    subject: subject, seed: seed, arm: arm,
                    scenarios: cells.map(\.0.rawValue), policies: cells.map(\.1.rawValue),
                    classes: classes, calls: calls
                )
                return Result(evidence: evidence, traces: traces)
            }
        }
    }
#endif
