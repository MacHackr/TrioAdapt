import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Auditable integer regression trees") struct MealForestTests {
    typealias TA = TrioAdapt
    typealias Forest = TA.MealForest

    private let neutral = [0, 0, 0, 0, 0, 0]
    private let less = [-1000, 0, 1000, 0, 1000, 0]

    private func archive(_ tree: [[Int]], other: [[Int]]? = nil, count: Int = 48) throws -> String {
        let data = [Array(repeating: tree, count: count), Array(repeating: other ?? tree, count: count)]
        return try String(decoding: JSONEncoder().encode(data), as: UTF8.self)
    }

    @Test("Missing, shared, backwards, overdeep and out-of-scope nodes fail closed")  func malformed() throws {
        for tree in [
            [], [[-1, 0, 1, 2], neutral, less], [[3, 0, 1, 2], neutral, less],
            [[0, 3, 0, 2], neutral, less], [[1, 2, 1, 3], neutral, less],
            [[0, 2, 1, 2], [1, 4, 2, 3], neutral, less],
            [neutral, less], [[Int.min, 0, 0, 0, 0, 0]], [[0, 0, 0, 0, 0]]
        ] {
            let text = try archive(tree)
            #expect(throws: Forest.Failure.self) { try Forest(text) }
        }
        let incomplete = try archive([neutral], count: 47)
        #expect(throws: Forest.Failure.self) { try Forest(incomplete) }
        var deep = (0 ..< 8).map { [0, 1, $0 + 1, 16 - $0] }
        deep += Array(repeating: neutral, count: 9)
        let text = try archive(deep)
        #expect(throws: Forest.Failure.self) { try Forest(text) }
    }

    @Test("The current model sees exactly three features and integer equality goes left")  func inference() throws {
        let forest = try Forest(archive([[1, 12, 1, 2], neutral, less], other: [[40, 4, 1, 2], less, neutral]))
        let left = try forest.sum([120, 12, 0], withMemory: false)
        let right = try forest.sum([120, 13, 0], withMemory: false)
        #expect(left == neutral)
        #expect(right == less.map { 48 * $0 })
        let other = try forest.sum(Array(repeating: 4, count: 41), withMemory: true)
        #expect(other == right)
        #expect(throws: Forest.Failure.self) { try forest.sum([120, 12, 0, 1], withMemory: false) }
        #expect(throws: Forest.Failure.self) { try forest.sum([120, 12, 0], withMemory: true) }
    }

    @Test("Exact integer costs, stable ties and the full candidate matrix")  func cost() throws {
        #expect(try Forest.minimum(neutral, index: 8) == 0)
        #expect(try Forest.minimum([-96000, 0, 0, 0, 0, 0], index: 1) == 0)
        #expect(try Forest.minimum([-96001, 0, 0, 0, 0, 0], index: 1) == 1)
        #expect(try Forest.minimum([-10, 0, -10, 0, -10, 0], index: 0) == 1)
        #expect(try Forest.minimum([0, 0, 0, 0, 20, -10], index: 6) == 3)
        #expect(throws: Forest.Failure.self) { try Forest.minimum([], index: 0) }
        #expect(throws: Forest.Failure.self) { try Forest.minimum(neutral, index: 9) }
        #expect(throws: Forest.Failure.self) { try Forest.minimum([Int.max, 0, 0, 0, 0, 0], index: 0) }
    }

    @Test("No learned choice on missing data, no additional input without a meal")  func coordinator() throws {
        let model = try Forest(archive([less]))
        let profile = TA.BenchProfile(TA.VirtualAdult.all[0])
        for method in TA.MealCoordinator.Method.allCases {
            var policy = try TA.MealCoordinator(method, forest: model, index: 0)
            for i in 0 ..< 3 {
                let grams = i == 0 ? 0.0 : 25.0
                let request = TA.Observation(
                    time: TA.VirtualClock.baseline.addingTimeInterval(Double(i) * 300),
                    sensor: i == 1 ? nil : 120, announcedGrams: grams, rescueGrams: 0,
                    mealUnits: profile.mealInput(announcedGrams: grams), profile: profile, active: nil, previous: nil
                )
                let chosen = try policy.select(request, after: nil)
                let expected: TA.MealLevel = i == 0 || (i == 1 && method != .constant) ? .nominal : .first
                #expect(chosen == expected)
            }
            #expect(policy.counts == (method == .constant ? [0, 2, 0, 0] : [1, 1, 0, 0]))
        }
    }
}
