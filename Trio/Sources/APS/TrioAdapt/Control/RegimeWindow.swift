import Foundation

extension TrioAdapt {
    /// A TA-10 landmark ends with a reading and the receipt for the *previous* interval.
    /// No label, meal at the landmark, future command, profile scale or clock appears in the features.
    struct RegimeBlock: Equatable, Sendable {
        static let width = 25
        static let resolution = 10000.0
        let observations: Int
        let minimum: Int?
        let features: [Int]
        var eligible: Bool { features.count == Self.width }
    }

    /// Adjacent hours are kept separate. The effect compartments, unlike the statistics,
    /// carry through the hour boundary. Never fill gaps, even for the slope calculation.
    struct RegimeWindow: Sendable {
        enum Event: Equatable, Sendable {
            case open
            case closed(RegimeBlock)
            case interrupted
        }

        private struct Interval: Sendable {
            let reading: Int?
            let announced: Double
            let rescue: Double
            let received: Receipt
            let expectedMeal: Double
            let basal: Double
            let impact: DelayModel.Impact
            let carbs: Double
            let reference: Double
            let balance: Double
        }

        private var previous: Observation?
        private var model: DelayModel?
        private var scheduled: DelayModel?
        private var intervals: [Interval] = []
        private var mixed = false
        private var repeated = 0

        private static func valid(_ input: Observation) -> Bool {
            let p = input.profile
            return input.time.timeIntervalSinceReferenceDate.isFinite &&
                p.hourly > 0 && p.hourly <= VirtualPump.maxRate &&
                p.sensitivity > 0 && p.sensitivity.isFinite &&
                p.gramsPerUnit > 0 && p.gramsPerUnit.isFinite &&
                input.announcedGrams.isFinite && input.announcedGrams >= 0 &&
                input.rescueGrams.isFinite && input.rescueGrams >= 0
        }

        private mutating func begin(_ input: Observation) {
            previous = input
            model = DelayModel(hourly: input.profile.hourly)
            scheduled = model
        }

        /// A broken receipt sequence invalidates the effect compartments.
        mutating func ingest(_ input: Observation) -> Event {
            guard Self.valid(input) else {
                self = Self()
                return .interrupted
            }
            guard let prior = previous else {
                begin(input)
                return .open
            }
            guard input.time.timeIntervalSince(prior.time) == 300, let receipt = input.previous,
                  receipt.hourly >= 0, receipt.micro >= 0, receipt.meal >= 0,
                  receipt.total.isFinite, receipt.hourly <= VirtualPump.maxRate,
                  receipt.micro <= VirtualPump.maxMicro, receipt.meal <= 15
            else {
                self = Self()
                begin(input)
                return .interrupted
            }
            let p = prior.profile
            let basal = p.hourly / Double(hour)
            let meal = prior.announcedGrams / p.gramsPerUnit
            let grams = prior.announcedGrams + prior.rescueGrams
            guard let impact = model?.advance(units: receipt.total, grams: grams),
                  let reference = scheduled?.advance(units: basal + meal, grams: 0).insulin,
                  impact.insulin.isFinite, impact.carbs.isFinite, reference.isFinite
            else {
                self = Self()
                return .interrupted
            }

            var sensor = input.sensor
            repeated = sensor != nil && sensor == prior.sensor ? min(8, repeated + 1) : 0
            if let value = sensor {
                let spike = prior.sensor.map { abs(Double(value) - Double($0)) > 44 } ?? false
                if !(39 ... 400).contains(value) || spike || repeated >= 8 { sensor = nil }
            }
            previous = input
            let carbs = impact.carbs / p.gramsPerUnit
            intervals.append(Interval(
                reading: sensor, announced: prior.announcedGrams, rescue: prior.rescueGrams,
                received: receipt, expectedMeal: meal, basal: basal, impact: impact, carbs: carbs,
                reference: reference, balance: p.sensitivity * (basal + carbs - impact.insulin)
            ))
            if intervals.count < hour {
                if p != input.profile { mixed = true }
                return .open
            }
            defer {
                intervals.removeAll(keepingCapacity: true)
                mixed = false
            }
            // Even when an edit takes effect now, its predecessor owns the completed interval.
            return .closed(summarize(profile: p))
        }

        private func summarize(profile: BenchProfile) -> RegimeBlock {
            let readings = intervals.enumerated().compactMap { tick, interval in
                interval.reading.map { (tick, $0) }
            }
            let count = readings.count
            let low = readings.map(\.1).min()
            let unsupported = RegimeBlock(observations: count, minimum: low, features: [])
            guard !mixed, count >= 8, let low, let high = readings.map(\.1).max(),
                  let first = readings.first, let last = readings.last,
                  first.0 < hour / 2, last.0 >= hour / 2, let model else { return unsupported }
            let n = Double(count)
            let mean = Double(readings.reduce(0) { $0 + $1.1 }) / n
            let center = Double(readings.reduce(0) { $0 + $1.0 }) / n
            var covariance = 0.0
            var variance = 0.0
            var scatter = 0.0
            var variation = 0.0
            var pairs = 0
            var early = 0.0
            var late = 0.0
            var before = 0
            for (tick, value) in readings {
                let t = Double(tick) - center
                let deviation = Double(value) - mean
                covariance += t * deviation
                variance += t * t
                scatter += deviation * deviation
                if tick > 0, let prior = intervals[tick - 1].reading {
                    variation += Double(abs(value - prior))
                    pairs += 1
                }
                if tick < hour / 2 {
                    early += Double(value)
                    before += 1
                } else {
                    late += Double(value)
                }
            }
            let slope = Double(hour) * covariance / variance
            let change = late / Double(count - before) - early / Double(before)
            let below = Double(readings.filter { $0.1 < 85 }.count)
            func sum(_ value: (Interval) -> Double) -> Double {
                intervals.reduce(0) { $0 + value($1) }
            }
            let basal = sum(\.basal)
            let insulin = sum(\.impact.insulin)
            let reference = sum(\.reference)
            let meal = sum(\.expectedMeal)
            let balance = sum(\.balance)
            let rise = insulin - 2 * intervals.prefix(hour / 2).reduce(0.0) { $0 + $1.impact.insulin }
            guard basal > 0, reference > 0, insulin > 0 else { return unsupported }
            let values: [Double] = [
                n / Double(hour), (mean - 120) / 50, (Double(low) - 120) / 50, (Double(high) - 120) / 50,
                (Double(first.1) - 120) / 50, (Double(last.1) - 120) / 50,
                slope / 50, sqrt(scatter / n) / 20, change / 50, variation / Double(max(1, pairs)) / 10, below / n,
                log1p(sum(\.announced) / 30), sum(\.rescue) / 15,
                log1p(sum(\.received.total) / basal), sum(\.received.hourly) / Double(hour) / basal,
                (sum(\.received.meal) - meal) / (basal + meal),
                log1p(reference / basal), log1p(insulin / basal), log1p(sum(\.carbs) / basal),
                insulin / reference - 1, log1p(model.pendingInsulin / basal),
                log1p(model.pendingCarbs / (profile.gramsPerUnit * basal)),
                balance / 50, (slope - balance) / (profile.sensitivity * insulin), rise / insulin
            ]
            guard values.count == RegimeBlock.width, values.allSatisfy(\.isFinite) else { return unsupported }
            let features = values.map { Int((min(12, max(-12, $0)) * RegimeBlock.resolution).rounded()) }
            return RegimeBlock(observations: count, minimum: low, features: features)
        }
    }
}
