import Foundation

extension TrioAdapt {
    /// One volatile candidate from a local batch, independent of the spacing used by storage.
    /// No identifier, trend, calibration, earlier value or sensor history is retained here.
    struct BenchReading: Equatable, Sendable {
        let measured: Date
        // Conflicting values at the newest instant remain invalid. Never fall back to an older value.
        let value: Int?

        init?<Sample>(_ samples: [Sample], after syncDate: Date, time: KeyPath<Sample, Date>, glucose: KeyPath<Sample, Int?>) {
            var newest: Date?
            var candidate: Int?
            for sample in samples {
                guard let reading = sample[keyPath: glucose] else { continue }
                let timestamp = sample[keyPath: time]
                guard timestamp.timeIntervalSince1970.isFinite else {
                    measured = timestamp
                    value = nil
                    return
                }
                guard timestamp > syncDate else { continue }
                if let newest {
                    if timestamp < newest { continue }
                    if timestamp == newest {
                        if candidate != reading { candidate = nil }
                        continue
                    }
                }
                newest = timestamp
                candidate = reading
            }
            guard let newest else { return nil }
            measured = newest
            value = candidate
        }
    }
}
