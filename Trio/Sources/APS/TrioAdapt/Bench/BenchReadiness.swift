extension TrioAdapt {
    /// A timestamp and a nominally stable delivery state can outlive a driver connection.
    /// Keep connection loss separate from the state of the most recent measurement.
    enum BenchReadiness: Equatable, Sendable {
        case ready
        case missing
        case external
        case incomplete
        case unavailable
        case signalLoss
        case warming
        case noSession
        case unstable

        init(onboarded: Bool, signalLoss: Bool, inoperable: Bool) {
            if !onboarded {
                self = .incomplete
            } else if inoperable {
                self = .unavailable
            } else if signalLoss {
                self = .signalLoss
            } else {
                self = .ready
            }
        }

        func sensorStatus(valid: Bool, warming: Bool, inoperable: Bool) -> Self {
            guard self == .ready else { return self }
            if inoperable { return .unavailable }
            if warming { return .warming }
            return valid ? .ready : .noSession
        }

        func pumpStatus(stable: Bool) -> Self {
            guard self == .ready else { return self }
            return stable ? .ready : .unstable
        }
    }
}
