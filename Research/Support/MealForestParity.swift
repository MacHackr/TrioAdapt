// Standalone equivalence test. Compile only with MealForest.swift and the generated MealTrees.swift.
// Input contains synthetic integer vectors and both expected sums. Never print individual choices.
import Foundation

enum TrioAdapt {}

@main
struct MealForestParity {
    enum Failure: Error {
        case columns, predictions, choices, count
    }

    static func main() throws {
        guard CommandLine.arguments.count == 2, let expected = Int(CommandLine.arguments[1]), expected > 0 else {
            throw Failure.count
        }
        let forest = try TrioAdapt.MealForest(TrioAdapt.MealForest.archive)
        let weights = [1, 3, 7]
        let penalties = [0, 2, 6]
        var n = 0
        while let line = readLine() {
            let fields = try line.split(separator: ",", omittingEmptySubsequences: false).map { part -> Int in
                guard let value = Int(part) else { throw Failure.columns }
                return value
            }
            guard fields.count == 53 else { throw Failure.columns }
            for memory in [false, true] {
                let start = memory ? 47 : 41
                let spectrum = try forest.sum(Array(fields.prefix(memory ? 41 : 3)), withMemory: memory)
                guard spectrum == Array(fields[start ..< (start + 6)]) else { throw Failure.predictions }
                var index = 0
                for weight in weights {
                    for penalty in penalties {
                        var costs = [0]
                        for delta in [0, 2, 4] {
                            let loss = 3 * fields[start + delta] + weight * fields[start + delta + 1]
                            costs.append(loss + 144000 * penalty * costs.count)
                        }
                        guard let least = costs.min(),
                              try TrioAdapt.MealForest.minimum(spectrum, index: index) == costs.firstIndex(of: least)
                        else { throw Failure.choices }
                        index += 1
                    }
                }
            }
            n += 1
        }
        guard n == expected else { throw Failure.count }
        print("Verified \(n) synthetic rows, \(n * 12) integer sums and \(n * 18) decisions.")
    }
}
