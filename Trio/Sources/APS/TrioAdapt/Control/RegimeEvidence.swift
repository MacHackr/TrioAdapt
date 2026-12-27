extension TrioAdapt {
    /// TA-10. An integer classifier of an already observed synthetic hour.
    /// Input and output use 1/10000. Weight and hidden activation resolution is 1/1000000.
    /// The output has no conversion to a pump command or a saved setting.
    struct RegimeEvidence: Sendable {
        private static let width = 25
        private static let hidden = 24
        private static let classes = 11
        private let gain, offset, w1, b1, w2, b2, table: [Int64]
        let logPrior: [Int64]

        init?(
            gain: [Int64], offset: [Int64], w1: [Int64], b1: [Int64],
            w2: [Int64], b2: [Int64], table: [Int64], logPrior: [Int64]
        ) {
            func valid(_ tensor: [Int64], _ size: Int, _ maximum: Int64) -> Bool {
                tensor.count == size && tensor.allSatisfy { $0 >= -maximum && $0 <= maximum }
            }
            guard valid(gain, Self.width, 34_000_000), gain.allSatisfy({ $0 > 0 }),
                  valid(offset, Self.width, 4_010_000_000_000),
                  valid(w1, Self.width * Self.hidden, 25_000_000),
                  valid(b1, Self.hidden, 250_000_000_000),
                  valid(w2, Self.hidden * Self.classes, 25_000_000),
                  valid(b2, Self.classes, 25_000_000_000_000),
                  valid(table, 801, 1_000_000), table.first == 0,
                  zip(table, table.dropFirst()).allSatisfy({ $0 <= $1 }),
                  valid(logPrior, Self.classes, 250_000), logPrior.allSatisfy({ $0 <= 0 })
            else { return nil }
            self.gain = gain
            self.offset = offset
            self.w1 = w1
            self.b1 = b1
            self.w2 = w2
            self.b2 = b2
            self.table = table
            self.logPrior = logPrior
        }

        /// All products and partial sums fit in 51 signed bits after the shape and magnitude checks.
        private static func rounded(_ value: Int64, by denominator: Int64) -> Int64 {
            let magnitude = (abs(value) + denominator / 2) / denominator
            return value < 0 ? -magnitude : magnitude
        }

        private func response(_ value: Int64) -> Int64 {
            let magnitude = min(80000, abs(value))
            let base = Int(magnitude / 100)
            let residual = magnitude % 100
            let blend = table[base] * (100 - residual) + table[min(base + 1, 800)] * residual
            let output = Self.rounded(blend, by: 100)
            return value < 0 ? -output : output
        }

        func logits(_ features: [Int]) -> [Int64]? {
            guard features.count == Self.width,
                  features.allSatisfy({ $0 >= -120_000 && $0 <= 120_000 }) else { return nil }
            var activations = b1
            for i in features.indices {
                let affine = Int64(features[i]) * gain[i] + offset[i]
                let term = min(50000, max(-50000, Self.rounded(affine, by: 1_000_000)))
                for j in activations.indices {
                    activations[j] += term * w1[i * Self.hidden + j]
                }
            }
            var output = b2
            for i in activations.indices {
                let value = response(Self.rounded(activations[i], by: 1_000_000))
                for j in output.indices {
                    output[j] += value * w2[i * Self.classes + j]
                }
            }
            return output.map { Self.rounded($0, by: 100_000_000) }
        }
    }
}
