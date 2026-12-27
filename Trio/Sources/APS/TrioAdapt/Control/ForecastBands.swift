import Foundation

extension TrioAdapt {
    /// TA-22. Two delayed forecasts of *observations on the controller's own stream*.
    /// The count bound is per uninterrupted segment, context, horizon and tail.
    struct ForecastBands: Sendable {
        enum Method: String, CaseIterable, Sendable { case onlineBand, staticBand }
        enum Failure: Error, Equatable { case invalid, accounting, boundary }

        struct Triplet: Equatable, Sendable {
            let lower, middle, upper: Double
            let support: Int
            var ordered: Bool { lower <= middle && middle <= upper }
        }

        struct Pair: Equatable, Sendable {
            let near, far: Triplet
            var ordered: Bool { near.ordered && far.ordered }
            var ready: Bool { min(near.support, far.support) >= 24 }
        }

        /// Includes all forecasts, including crossings and forecasts from warm-up days.
        struct Cell: Codable, Equatable, Sendable {
            let steps: Int
            let event: Bool
            var issued = 0, pending = 0, dropped = 0, crossed = 0, scored = 0
            var below = 0, underMiddle = 0, above = 0
            var fixedBelow = 0, fixedUnderMiddle = 0, fixedAbove = 0
            var lowerLoss = 0.0, middleLoss = 0.0, upperLoss = 0.0
            var fixedLowerLoss = 0.0, fixedMiddleLoss = 0.0, fixedUpperLoss = 0.0
            var maxAbsolute = 150

            mutating func record(_ item: Ticket, measured y: Double) {
                let q = item.issued
                let l = item.anchor - 30, u = item.anchor + 30
                scored += 1
                pending -= 1
                below += y < q.lower ? 1 : 0
                underMiddle += y < q.middle ? 1 : 0
                above += y > q.upper ? 1 : 0
                fixedBelow += y < l ? 1 : 0
                fixedUnderMiddle += y < item.anchor ? 1 : 0
                fixedAbove += y > u ? 1 : 0
                lowerLoss += Self.loss(y, q.lower, 0.1)
                middleLoss += Self.loss(y, q.middle, 0.5)
                upperLoss += Self.loss(y, q.upper, 0.9)
                fixedLowerLoss += Self.loss(y, l, 0.1)
                fixedMiddleLoss += Self.loss(y, item.anchor, 0.5)
                fixedUpperLoss += Self.loss(y, u, 0.9)
            }

            private static func loss(_ y: Double, _ q: Double, _ tau: Double) -> Double {
                (tau - (y < q ? 1 : 0)) * (y - q)
            }
        }

        struct Audit: Codable, Equatable, Sendable {
            let total, valid, warming, rejected, segments: Int
            let cells: [Cell]
        }

        struct Ticket: Sendable {
            let anchor: Double
            let issued: Triplet
            let context: Int
        }

        /// Integer fifths. Never clip or re-sort the states, even if they cross.
        struct State: Equatable, Sendable {
            private(set) var n = 0, below = 0, underMiddle = 0, above = 0
            private(set) var lower = -150, middle = 0, upper = 150
            var magnitude: Int { max(abs(lower), abs(middle), abs(upper)) }

            func issue(_ anchor: Double) -> Triplet {
                Triplet(
                    lower: anchor + Double(lower) / 5,
                    middle: anchor + Double(middle) / 5,
                    upper: anchor + Double(upper) / 5, support: n
                )
            }

            mutating func score(_ issued: Triplet, _ y: Double, steps: Int, method: Method) throws {
                n += 1
                let l = y < issued.lower ? 1 : 0
                let m = y < issued.middle ? 1 : 0
                let u = y > issued.upper ? 1 : 0
                below += l
                underMiddle += m
                above += u
                if method == .onlineBand {
                    lower += 1 - 10 * l
                    middle += 5 - 10 * m
                    upper += 10 * u - 1
                    guard lower + 150 == n - 10 * below, middle == 5 * n - 10 * underMiddle,
                          upper - 150 == 10 * above - n else { throw Failure.accounting }
                    guard magnitude <= 1805 + 9 * (steps + 1) else { throw Failure.boundary }
                }
            }
        }

        /// A ring slot is read before it is occupied by the next prediction.
        private struct Lag: Sendable {
            let steps: Int
            var queue: [Ticket?]
            var cursor = 0
            var states = [State(), State()]
            var cells: [Cell]

            init(_ steps: Int) {
                self.steps = steps
                queue = .init(repeating: nil, count: steps)
                cells = [Cell(steps: steps, event: false), Cell(steps: steps, event: true)]
            }

            mutating func clear() {
                for i in cells.indices {
                    cells[i].dropped += cells[i].pending
                    cells[i].pending = 0
                }
                queue = .init(repeating: nil, count: steps)
                states = [State(), State()]
                cursor = 0
            }

            mutating func advance(
                y: Double, anchor: Double, context: Int, method: Method
            ) throws -> Triplet {
                if let item = queue[cursor] {
                    let i = item.context
                    try states[i].score(item.issued, y, steps: steps, method: method)
                    cells[i].record(item, measured: y)
                    cells[i].maxAbsolute = max(cells[i].maxAbsolute, states[i].magnitude)
                    guard cells[i].pending >= 0 else { throw Failure.accounting }
                }
                let prediction = states[context].issue(anchor)
                cells[context].issued += 1
                cells[context].pending += 1
                if !prediction.ordered { cells[context].crossed += 1 }
                queue[cursor] = Ticket(anchor: anchor, issued: prediction, context: context)
                cursor = (cursor + 1) % steps
                return prediction
            }
        }

        let method: Method
        private var filter = SensorTrack()
        private var near = Lag(12)
        private var far = Lag(30)
        private var recent = 0
        private var inSegment = false
        private var total = 0, valid = 0, warming = 0, rejected = 0, segments = 0

        init(_ method: Method) {
            self.method = method
        }

        var audit: Audit {
            Audit(
                total: total,
                valid: valid,
                warming: warming,
                rejected: rejected,
                segments: segments,
                cells: near.cells + far.cells
            )
        }

        private mutating func clear() {
            if inSegment {
                near.clear()
                far.clear()
                inSegment = false
            }
            recent = 0
        }

        /// The first two valid samples after a break only warm the filter and context.
        mutating func ingest(_ sensor: Int?, event: Bool, restart: Bool = false) throws -> Pair? {
            guard total < TrioAdapt.length else { throw Failure.invalid }
            total += 1
            if restart {
                clear()
                filter = SensorTrack()
            }
            let ready = filter.update(sensor)
            guard filter.valid > 0, let sensor else {
                // Keep SensorTrack's duplicate and spike history, including on rejected samples.
                clear()
                rejected += 1
                return nil
            }
            recent = event ? 24 : max(0, recent - 1)
            guard ready else {
                warming += 1
                return nil
            }
            if !inSegment {
                segments += 1
                inSegment = true
            }
            valid += 1
            let context = recent > 0 ? 1 : 0
            let y = Double(sensor)
            let anchor = min(400, max(39, filter.level + 4 * filter.velocity))
            let short = try near.advance(y: y, anchor: anchor, context: context, method: method)
            let long = try far.advance(y: y, anchor: anchor, context: context, method: method)
            return Pair(near: short, far: long)
        }
    }
}
