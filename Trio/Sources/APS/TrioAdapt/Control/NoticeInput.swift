import Foundation

extension TrioAdapt {
    /// TA-09 collects only a synthetic day's first 18 hours and an edit lock.
    /// No time after the scheduling decision or hidden model state is accessible to this type.
    struct NoticeInput: Sendable, Equatable {
        static let size = 18 * hour
        static let width = 44
        let features: [Int]
        let locked: Bool

        init(_ readings: [Int?], locked: Bool) throws {
            guard readings.count == Self.size, readings.allSatisfy({ $0.map { (39 ... 400).contains($0) } ?? true })
            else { throw Metabolism.Failure.invalidInput }
            var fields: [Int] = []
            fields.reserveCapacity(Self.width)
            for span in [1, 3, 6, 18] {
                let observed = readings.suffix(span * hour).compactMap { $0 }
                fields.append(observed.count)
                for boundary in [54, 70, 85] { fields.append(observed.filter { $0 < boundary }.count) }
                for boundary in [160, 180, 250] { fields.append(observed.filter { $0 > boundary }.count) }
                fields.append(observed.reduce(0, +))
                fields.append(observed.min() ?? 0)
                fields.append(observed.max() ?? 0)
                fields.append(observed.last ?? 0)
            }
            features = fields
            self.locked = locked
        }

        var insufficient: Bool { features[33] * 10 < 9 * Self.size }
    }

    /// Integer ranks for selecting synthetic review opportunities. These are not probabilities.
    struct NoticeModel: Sendable {
        struct Rank: Sendable {
            let intercept: Int64
            let weights: [Int64]
            let threshold: Int64?

            func value(_ input: NoticeInput) throws -> Int64 {
                guard weights.count == NoticeInput.width else { throw Metabolism.Failure.invalidInput }
                var result = intercept
                for (value, weight) in zip(input.features, weights) {
                    let product = weight.multipliedReportingOverflow(by: Int64(value))
                    let sum = result.addingReportingOverflow(product.partialValue)
                    guard !product.overflow, !sum.overflow else { throw Metabolism.Failure.invalidInput }
                    result = sum.partialValue
                }
                return result
            }

            func requiresReview(_ input: NoticeInput) throws -> Bool {
                guard let threshold else { return true }
                return try value(input) >= threshold
            }
        }

        let up: Rank
        let down: Rank

        func invite(_ input: NoticeInput) throws -> Bool {
            guard !input.locked else { return false }
            if input.insufficient { return true }
            return try up.requiresReview(input) || down.requiresReview(input)
        }
    }
}
