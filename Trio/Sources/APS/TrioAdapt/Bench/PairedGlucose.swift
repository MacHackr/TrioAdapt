import Foundation

extension TrioAdapt.Replay {
    /// TA-13 is a second, independent run with no change. Only the display can pair its output.
    var undisturbed: Self? {
        guard policy == .fixed, [.up, .down, .pulseUp, .pulseDown].contains(scenario),
              [.first, .combined, .memory, .regime, .regimeMemory].contains(procedure),
              families.contains(family), family.subjects.contains(subject), availableSeeds.contains(seed)
        else { return nil }
        var copy = self
        copy.scenario = .stable
        return copy
    }

    /// Keep diagnostic variants without a TA-13 measurement out of the matching cohort.
    var pairedArms: [TrioAdapt.Arm] {
        guard undisturbed != nil else { return [] }
        let allowed: [TrioAdapt.Arm] = [.adapt, .ablation, .original, .combined, .memory, .commonRegime, .oppositeStart]
        return predictiveArms.filter(allowed.contains) + [.trio]
    }
}

extension TrioAdapt {
    /// A retrospective, display-only analysis of a complete pair. No input from physical sensors.
    struct PairedGlucose: Equatable, Sendable {
        enum Limit: Int, Sendable, CaseIterable {
            case narrow = 5
            case standard = 10
            case wide = 20
        }

        struct Zones: Equatable, Sendable {
            let count, inRange, low, veryLow: Int

            var tir: Double { Double(100 * inRange) / Double(count) }

            init(_ values: ArraySlice<Int>) {
                count = values.count
                inRange = values.filter { (70 ... 180).contains($0) }.count
                low = values.filter { $0 < 70 }.count
                veryLow = values.filter { $0 < 54 }.count
            }
        }

        struct Block: Equatable, Sendable, Identifiable {
            let id: Int
            let absoluteSum: Int
            let signedSum: Int
            let changed: Zones
            let stable: Zones

            var startHour: Int { id * 6 }
            var endHour: Int { startHour + 6 }
            var averageDistance: Double { Double(absoluteSum) / Double(changed.count) }
        }

        struct Clock: Equatable, Sendable {
            let windows, violations: Int
            let firstPass, lastMiss, permanent: Int?
            let horizon: Int

            var relapse: Bool {
                guard let firstPass, let lastMiss else { return false }
                return firstPass < lastMiss
            }

            /// Each time is a count of completed 5-minute steps, relative to the selected origin.
            /// Nil means the last window still failed. Zero means no window ever failed.
            init(_ distances: [Int], limit: Limit) throws {
                let width = 6 * hour
                guard distances.count >= width, distances.allSatisfy({ (0 ... 361).contains($0) }) else {
                    throw Replay.Failure.invalidSample
                }
                var matched = 0
                var failed = 0
                var first, last: Int?
                for i in distances.indices {
                    if distances[i] <= limit.rawValue { matched += 1 }
                    if i >= width, distances[i - width] <= limit.rawValue { matched -= 1 }
                    guard i + 1 >= width else { continue }
                    if 5 * matched < 4 * width {
                        last = i + 1
                        failed += 1
                    } else if first == nil {
                        first = i + 1
                    }
                }
                horizon = distances.count
                windows = distances.count - width + 1
                violations = failed
                firstPass = first
                lastMiss = last
                if let last {
                    permanent = last == distances.count ? nil : last + 1
                } else {
                    permanent = 0
                }
            }
        }

        let begin: Int
        let changed, stable: Zones
        let blocks: [Block]
        let peak: Int
        let averageDistance: Double
        let responseMinutes, returnMinutes: Int?
        let totalRescues, stableTotalRescues: Int
        private let narrow, standard, wide: Clock

        func clock(_ limit: Limit) -> Clock {
            switch limit {
            case .narrow: return narrow
            case .standard: return standard
            case .wide: return wide
            }
        }

        private static func sustained(_ values: ArraySlice<Double>, test: (Double) -> Bool) -> Int? {
            let width = 6 * hour
            var matches = 0
            for i in values.indices {
                if test(values[i]) { matches += 1 }
                let span = i - values.startIndex + 1
                if span > width, test(values[i - width]) { matches -= 1 }
                if span >= width, matches * 5 >= width * 4 { return span * 5 }
            }
            return nil
        }

        init(selection: Replay, changed a: Readout, stable b: Readout) throws {
            try a.validate()
            try b.validate()
            guard selection.undisturbed != nil, a.edits.isEmpty, b.edits.isEmpty,
                  a.appointments == nil, b.appointments == nil, a.preFactor == b.preFactor,
                  a.cgm.first == b.cgm.first, a.factors.first == b.factors.first
            else { throw Replay.Failure.invalidSample }
            let x = a.cgm.compactMap { $0 }
            let y = b.cgm.compactMap { $0 }
            guard x.count == Readout.count, y.count == x.count else { throw Replay.Failure.incomplete }
            let start = selection.scenario.isTemporary ? day : 0
            let difference = zip(x, y).map { $0 - $1 }
            let distance = difference[start...].map { abs($0) }
            begin = start
            changed = Zones(x[start...])
            stable = Zones(y[start...])
            totalRescues = a.rescueCount
            stableTotalRescues = b.rescueCount
            averageDistance = Double(distance.reduce(0, +)) / Double(distance.count)
            peak = distance.max() ?? 0
            narrow = try Clock(distance, limit: .narrow)
            standard = try Clock(distance, limit: .standard)
            wide = try Clock(distance, limit: .wide)
            let width = 6 * hour
            blocks = stride(from: 0, to: Readout.count, by: width).map { i in
                let interval = i ..< (i + width)
                let delta = difference[interval]
                return Block(
                    id: i / width, absoluteSum: delta.reduce(0) { $0 + abs($1) }, signedSum: delta.reduce(0, +),
                    changed: Zones(x[interval]), stable: Zones(y[interval])
                )
            }
            let ratios = zip(a.factors, b.factors).map { $0 / $1 }
            guard ratios.allSatisfy({ $0.isFinite && $0 > 0 }) else { throw Replay.Failure.invalidSample }
            let rising = selection.scenario == .up || selection.scenario == .pulseUp
            let period = start > 0 ? start : Readout.count
            responseMinutes = Self.sustained(ratios[..<period]) { rising ? $0 >= 1.125 : $0 <= 0.875 }
            returnMinutes = start > 0 ? Self.sustained(ratios[start...]) { abs($0 - 1) <= 0.10 + 1E-12 } : nil
        }
    }
}
