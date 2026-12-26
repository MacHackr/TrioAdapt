import Foundation

extension TrioAdapt {
    /// TA-07 observation history. No plant state, date-derived feature or model identifier.
    /// The callback has to choose a level before its effect can enter the memory.
    struct MealMemory: Sendable {
        static let count = 41
        static let currentOnly = 3

        private struct Reading: Sendable {
            let sensor: Int?
            let rescued: Bool
            let stopped: Bool
        }

        private struct Episode: Sendable {
            let grams: Int
            let level: MealLevel
            var observations: [Reading] = []

            func summary() -> [Int]? {
                guard observations.count >= 42 else { return nil }
                let values = observations.compactMap(\.sensor)
                guard values.count * 10 >= observations.count * 9,
                      let peak = observations.prefix(24).compactMap(\.sensor).max(),
                      let last = values.last else { return nil }
                let later = observations.dropFirst(24).compactMap(\.sensor)
                guard let low = later.min() else { return nil }
                return [
                    grams, level.rawValue, peak, low, later.reduce(0, +) / later.count,
                    values.filter { $0 < 80 }.count,
                    observations.filter(\.rescued).count, observations.filter(\.stopped).count, last
                ]
            }
        }

        private var stamp: Date?
        private var profile: BenchProfile?
        private var readings: [Reading] = []
        private var active: Episode?
        private var episodes: [[Int]] = []

        private func window(_ slots: Int) -> [Int] {
            let samples = readings.suffix(slots)
            let values = samples.compactMap(\.sensor)
            let mean = values.isEmpty ? 0 : values.reduce(0, +) / values.count
            return [
                values.count, values.min() ?? 0, values.max() ?? 0, mean,
                values.filter { $0 < 80 }.count, values.filter { $0 > 180 }.count,
                samples.filter(\.rescued).count, samples.filter(\.stopped).count
            ]
        }

        private mutating func record(_ sample: Reading, announced: Bool) {
            if readings.count == 144 { readings.removeFirst() }
            readings.append(sample)
            guard active != nil else { return }
            active?.observations.append(sample)
            guard announced || active?.observations.count == 60 else { return }
            if let summary = active?.summary() {
                if episodes.count == 5 { episodes.removeFirst() }
                episodes.append(summary)
            }
            active = nil
        }

        private func features(_ sample: Reading, grams: Int, after previous: BenchDecision?) -> [Int] {
            let last = episodes.last ?? [Int](repeating: 0, count: 9)
            var weighted = last
            for item in episodes {
                for j in weighted.indices {
                    weighted[j] += item[j]
                }
            }
            let trend: Int
            if readings.count >= 7, let current = sample.sensor, let prior = readings[readings.count - 7].sensor {
                trend = current - prior
            } else {
                trend = -999
            }
            var result = [
                sample.sensor ?? 0, grams, sample.rescued ? 1 : 0,
                Int(((previous?.factor ?? 1) * 1000).rounded()),
                Int(((previous?.uncertainty ?? 0) * 1000).rounded()), trend
            ]
            result += window(24)
            result += window(144)
            result.append(episodes.count)
            result += last
            result += weighted.map { $0 / (episodes.count + 1) }
            return result
        }

        mutating func advance(
            _ request: Observation, after previous: BenchDecision?,
            decide: ([Int]) throws -> MealLevel
        ) throws -> MealLevel {
            guard request.announcedGrams.isFinite, (0 ... 1000).contains(request.announcedGrams),
                  request.rescueGrams.isFinite, request.rescueGrams >= 0,
                  request.sensor.map({ (39 ... 400).contains($0) }) ?? true,
                  (0 ... 10).contains(previous?.factor ?? 1), (0 ... 10).contains(previous?.uncertainty ?? 0)
            else { throw Metabolism.Failure.invalidInput }

            let continuous = stamp.map { request.time.timeIntervalSince($0) == 300 } == true &&
                profile == request.profile && request.previous != nil && previous != nil
            if !continuous { self = Self() }
            stamp = request.time
            profile = request.profile
            let sample = Reading(
                sensor: request.sensor, rescued: request.rescueGrams > 0,
                stopped: continuous && request.previous?.hourly == 0
            )
            let announced = request.announcedGrams > 0
            record(sample, announced: announced)
            guard announced else { return .nominal }
            let grams = Int(request.announcedGrams.rounded())
            let vector = features(sample, grams: grams, after: continuous ? previous : nil)
            let chosen = try decide(vector)
            active = Episode(grams: grams, level: chosen)
            return chosen
        }
    }
}
