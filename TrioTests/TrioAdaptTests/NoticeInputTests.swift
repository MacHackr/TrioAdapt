import Testing
@testable import Trio

@Suite("TrioAdapt · Six-hour lead time") struct NoticeInputTests {
    typealias TA = TrioAdapt
    typealias Input = TA.NoticeInput
    typealias Rank = TA.NoticeModel.Rank

    @Test("The first 216 ticks are mandatory, gaps are neither zeros nor a shifted time axis") func values() throws {
        let last = [39, 53, 54, 69, 70, 84, 85, 160, 161, 180, 181, 251]
        var readings = [Int?](repeating: nil, count: 204) + last.map(Optional.some)
        let input = try Input(readings, locked: false)
        let expected = [12, 2, 4, 6, 4, 2, 1, last.reduce(0, +), 39, 251, 251]
        #expect(input.features.count == 44)
        #expect(input.features == Array(repeating: expected, count: 4).flatMap { $0 })
        #expect(input.insufficient)
        readings[203] = 400
        readings[215] = nil
        let changed = try Input(readings, locked: false)
        #expect(changed.features[0] == 11)
        #expect(changed.features[10] == 181)
        #expect(changed.features[11] == 12)
        #expect(changed.features[20] == 400)
        for value in [38, 401] {
            readings[1] = value
            #expect(throws: TA.Metabolism.Failure.self) { try Input(readings, locked: false) }
        }
        for size in [0, 215, 217, 288] {
            #expect(throws: TA.Metabolism.Failure.self) { try Input(Array(repeating: 100, count: size), locked: false) }
        }
    }

    @Test("Coverage, the edit lock, equality and an unavailable rank have explicit precedence") func conditions() throws {
        func input(_ count: Int, locked: Bool = false) throws -> Input {
            try Input([Int?](repeating: nil, count: 216 - count) + [Int?](repeating: 100, count: count), locked: locked)
        }
        var weights = [Int64](repeating: 0, count: 44)
        weights[33] = -2
        let high = Rank(intercept: 432, weights: weights, threshold: 1000)
        let equal = Rank(intercept: 432, weights: weights, threshold: 0)
        let absent = Rank(intercept: 432, weights: weights, threshold: nil)
        let model = TA.NoticeModel(up: high, down: high)
        #expect(try model.invite(input(194)))
        #expect(try !model.invite(input(195)))
        #expect(try !model.invite(input(0, locked: true)))
        #expect(try equal.value(input(216)) == 0)
        #expect(try TA.NoticeModel(up: equal, down: high).invite(input(216)))
        #expect(try TA.NoticeModel(up: high, down: equal).invite(input(216)))
        #expect(try TA.NoticeModel(up: absent, down: high).invite(input(216)))
        #expect(try !TA.NoticeModel(up: absent, down: absent).invite(input(216, locked: true)))
    }

    @Test("Invalid and overflowing parameters cannot silently change a ranking") func overflow() throws {
        let values = try Input(Array(repeating: 400, count: 216), locked: false)
        for rank in [
            Rank(intercept: 0, weights: [], threshold: 0),
            Rank(intercept: 0, weights: Array(repeating: Int64.max, count: 44), threshold: 0),
            Rank(intercept: .max, weights: Array(repeating: 1, count: 44), threshold: 0)
        ] {
            #expect(throws: TA.Metabolism.Failure.self) { try rank.value(values) }
        }
    }
}
