import Foundation

extension TrioAdapt {
    /// Immutable synthetic outcome contrasts. Nodes contain integers only.
    /// No executable model format, file loading, external metadata or patient profile.
    struct MealForest: Sendable {
        enum Failure: Error {
            case malformed
            case invalidVector
            case invalidSelection
        }

        static let count = 48
        static let indices = 0 ... 8

        private struct Tree: Sendable {
            /// Four integers form a split, six integers form a terminal value.
            let nodes: [[Int]]

            init(_ nodes: [[Int]], width: Int) throws {
                guard (1 ... 255).contains(nodes.count) else { throw Failure.malformed }
                var depths = Array(repeating: -1, count: nodes.count)
                depths[0] = 0
                for (i, row) in nodes.enumerated() {
                    guard (0 ... 7).contains(depths[i]) else { throw Failure.malformed }
                    switch row.count {
                    case 4:
                        let left = row[2], right = row[3]
                        guard (0 ..< width).contains(row[0]), (-1000 ... 10000).contains(row[1]),
                              i < left, left < right, right < nodes.count,
                              depths[left] == -1, depths[right] == -1
                        else { throw Failure.malformed }
                        depths[left] = depths[i] + 1
                        depths[right] = depths[i] + 1
                    case 6:
                        guard row.allSatisfy({ (-2_000_000 ... 2_000_000).contains($0) }) else { throw Failure.malformed }
                    default:
                        throw Failure.malformed
                    }
                }
                self.nodes = nodes
            }

            func leaf(_ features: [Int]) -> [Int] {
                var node = nodes[0]
                while node.count == 4 {
                    node = nodes[features[node[0]] <= node[1] ? node[2] : node[3]]
                }
                return node
            }
        }

        private let current: [Tree]
        private let memory: [Tree]

        init(_ text: String) throws {
            let payload = try JSONDecoder().decode([[[[Int]]]].self, from: Data(text.utf8))
            guard payload.count == 2, payload.allSatisfy({ $0.count == Self.count }) else { throw Failure.malformed }
            current = try payload[0].map { try Tree($0, width: 3) }
            memory = try payload[1].map { try Tree($0, width: 41) }
        }

        func sum(_ features: [Int], withMemory: Bool) throws -> [Int] {
            let width = withMemory ? 41 : 3
            guard features.count == width, features.allSatisfy({ (-999 ... 10000).contains($0) }) else {
                throw Failure.invalidVector
            }
            var result = [Int](repeating: 0, count: 6)
            for tree in withMemory ? memory : current {
                let leaf = tree.leaf(features)
                for k in result.indices {
                    result[k] += leaf[k]
                }
            }
            return result
        }

        /// The unchanged case has zero contrast. Ties always keep the lower level.
        static func minimum(_ sums: [Int], index: Int) throws -> Int {
            guard indices.contains(index), sums.count == 6,
                  sums.allSatisfy({ (-96_000_000 ... 96_000_000).contains($0) }) else { throw Failure.invalidSelection }
            let weight = [1, 3, 7][index / 3]
            let penalty = [0, 2, 6][index % 3]
            var best = 0, score = 0
            for level in 1 ... 3 {
                let start = 2 * (level - 1)
                let cost = 3 * sums[start] + weight * sums[start + 1] + 3 * 1000 * count * penalty * level
                if cost < score {
                    best = level
                    score = cost
                }
            }
            return best
        }
    }
}
