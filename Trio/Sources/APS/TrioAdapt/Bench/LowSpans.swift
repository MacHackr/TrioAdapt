import Foundation

extension TrioAdapt {
    /// A description of an already finished six-day simulation. No smoothing,
    /// interpolation, overnight splitting or prospective event classification.
    struct LowSpans: Equatable, Sendable {
        enum Threshold: Int, CaseIterable, Sendable {
            case low = 70
            case veryLow = 54
        }

        struct Span: Equatable, Sendable {
            let samples: Range<Int>
            let minimum: Int
            let nadir: Int

            var start: Int { samples.lowerBound }
            var end: Int { samples.upperBound - 1 }
            var minutes: Int { samples.count * 5 }
            var qualifies: Bool { samples.count >= 3 }
        }

        /// A model day begins at the scenario's own starting clock, including
        /// when this is not midnight. 'end' refers to the last observed sample.
        struct Position: Equatable, Sendable {
            let dayIndex, minute: Int
            let clock: String

            init(_ index: Int, startMinute: Int) {
                let step = min(Readout.count - 1, max(0, index))
                dayIndex = step / day
                minute = step % day * 5
                clock = DisplayDay(dayIndex, startMinute: startMinute).clock(at: minute)
            }
        }

        let spans: [Span]
        let observed: Int
        let minutes: Int
        let episodes: Int
        let longest: Int?

        var longestMinutes: Int { longest.map { spans[$0].minutes } ?? 0 }
        var percentage: Double? {
            observed == 0 ? nil : 100 * Double(minutes / 5) / Double(observed)
        }

        /// The first occurrence wins a tie in length or minimum.
        init(_ readings: [Int?], threshold: Threshold) {
            var runs = [Span]()
            var measured = 0, count = 0, total = 0
            var longestIndex: Int?
            var i = 0
            while i < readings.count {
                guard let value = readings[i], value < threshold.rawValue else {
                    if readings[i] != nil { measured += 1 }
                    i += 1
                    continue
                }
                let first = i
                var minimum = value, position = i
                repeat {
                    if let x = readings[i], x < minimum {
                        minimum = x
                        position = i
                    }
                    i += 1
                } while i < readings.count && (readings[i] ?? threshold.rawValue) < threshold.rawValue
                let span = Span(samples: first ..< i, minimum: minimum, nadir: position)
                if span.minutes > (longestIndex.map { runs[$0].minutes } ?? 0) { longestIndex = runs.count }
                runs.append(span)
                measured += span.samples.count
                total += span.minutes
                if span.qualifies { count += 1 }
            }
            spans = runs
            observed = measured
            minutes = total
            episodes = count
            longest = longestIndex
        }

        /// Focus follows the displayed reading. Outside a low run the button
        /// offers the first longest run, without silently moving the chart.
        func containing(_ index: Int) -> Int? {
            spans.firstIndex { $0.samples.contains(index) }
        }

        func previous(before index: Int) -> Int? {
            spans.lastIndex { $0.end < index }
        }

        func next(after index: Int) -> Int? {
            spans.firstIndex { $0.start > index }
        }
    }
}
