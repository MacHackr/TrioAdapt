import Foundation

extension TrioAdapt {
    /// Membership at the same clock position in two completed simulations.
    /// No time shifts, estimates of values in gaps or retrospective input to either controller.
    struct ClockAgreement: Equatable, Sendable {
        typealias Zone = PlasmaZones.Zone

        enum Signal: Int, CaseIterable, Sendable {
            case sensor
            case model
        }

        enum Area: Int, CaseIterable, Sendable {
            case target
            case low
            case veryLow

            func contains(_ zone: Zone) -> Bool {
                switch self {
                case .target: return zone == .target
                case .low: return zone.below(.low)
                case .veryLow: return zone.below(.veryLow)
                }
            }
        }

        enum Kind: Int, CaseIterable, Sendable {
            case primary
            case both
            case other
            case neither
            case missing
        }

        private let offset: Int
        private let flags: [Kind]
        private let durations: [Int]
        private let starts: [[Int]]
        let signal: Signal
        let area: Area

        var difference: Int { minutes(.primary) - minutes(.other) }
        var separate: Int { minutes(.primary) + minutes(.other) }
        var observed: Int { flags.count * 5 - minutes(.missing) }

        func minutes(_ kind: Kind) -> Int { durations[kind.rawValue] }

        func state(at index: Int) -> Kind? {
            guard index >= offset, index < offset + flags.count else { return nil }
            return flags[index - offset]
        }

        /// A block crossing midnight has a start in each selected day, but only
        /// one when looking at all six days. Wrap to the first block after the last.
        func next(_ kind: Kind, after index: Int) -> Int? {
            let positions = starts[kind.rawValue]
            return positions.first(where: { $0 > index }) ?? positions.first
        }

        init?(_ primary: Readout, _ other: Readout, signal: Signal, area: Area, dayIndex: Int? = nil) {
            func bands(_ data: Readout) throws -> [Zone?] {
                switch signal {
                case .sensor:
                    return try data.cgm.map { try $0.map { try Zone(Double($0)) } }
                case .model:
                    guard let model = data.modelZones else { throw Replay.Failure.incomplete }
                    return model.points.map(Optional.some)
                }
            }
            guard let first = try? bands(primary), let second = try? bands(other) else { return nil }
            self.init(first, second, signal: signal, area: area, dayIndex: dayIndex)
        }

        init?(_ first: [Zone?], _ second: [Zone?], signal: Signal, area: Area, dayIndex: Int? = nil) {
            guard first.count == Readout.count, second.count == first.count else { return nil }
            let range: Range<Int>
            if let dayIndex {
                guard (0 ..< Readout.count / day).contains(dayIndex) else { return nil }
                range = dayIndex * day ..< (dayIndex + 1) * day
            } else {
                range = first.indices
            }
            var observations = [Kind]()
            observations.reserveCapacity(range.count)
            var amounts = Array(repeating: 0, count: Kind.allCases.count)
            var positions = Array(repeating: [Int](), count: Kind.allCases.count)
            for i in range {
                let item: Kind
                switch (first[i], second[i]) {
                case let (a?, b?):
                    if area.contains(a) {
                        item = area.contains(b) ? .both : .primary
                    } else {
                        item = area.contains(b) ? .other : .neither
                    }
                case (nil, nil) where signal == .sensor: item = .missing
                default: return nil
                }
                if observations.last != item { positions[item.rawValue].append(i) }
                observations.append(item)
                amounts[item.rawValue] += 5
            }
            offset = range.lowerBound
            flags = observations
            durations = amounts
            starts = positions
            self.signal = signal
            self.area = area
        }
    }
}
