import Foundation

extension TrioAdapt {
    /// Set only for the synchronous synthetic replay task, never for a live delegate.
    /// Suppress synthetic oref log messages in the app's normal device log.
    @TaskLocal static var replaying = false

    enum Arm: String, Sendable, CaseIterable {
        case adapt
        case ablation
        case trio
        case original
        case daily
        case combined
        case memory
        case commonRegime
        case oppositeStart
        case zero
        case long
        case constant
        case current
        case restart
        case join
        case whole
        case bound
        case firstOpportunity
        case unlocked
        case noticeOnly
        case late
        case spacedControl
    }

    /// The app uses a closed selection of virtual inputs. No therapy settings or device stores.
    struct Replay: Sendable, Equatable {
        var subject = 3
        var seed: UInt64 = 4101
        var scenario: Scenario = .up
        var policy: ReviewPolicy = .fixed
        var procedure: Procedure
        var gapPattern: GapSchedule = .pair
        var noticeController: Coordination = .memory
        var deferralController: DeferralController = .combined
        var dailyTrio = false

        init(
            subject: Int = 3, seed: UInt64 = 4101, scenario: Scenario = .up,
            policy: ReviewPolicy = .fixed, method: ForecastMode? = nil, dailyTrio: Bool = false
        ) {
            self.subject = subject
            self.seed = seed
            self.scenario = scenario
            self.policy = policy
            procedure = Procedure(method)
            self.dailyTrio = dailyTrio
        }

        var method: ForecastMode? {
            get { procedure.forecast }
            set { procedure = Procedure(newValue) }
        }

        var predictiveArms: [Arm] {
            if procedure.infersChange {
                var options: [Arm] = procedure == .regime ? [.adapt, .combined] : [.adapt, .memory, .commonRegime]
                if family == .offset { options.append(.oppositeStart) }
                return options + [.zero, .long]
            }
            if procedure == .memory { return [.adapt, .combined, .constant, .current] }
            if procedure == .gaps { return [.adapt, .restart, .whole, .join] }
            if procedure == .deferral { return [.adapt, .daily, .bound, .firstOpportunity] }
            if procedure == .notice { return [.adapt, .daily, .bound, .unlocked, .noticeOnly, .late, .spacedControl] }
            var arms: [Arm] = [.adapt, .ablation]
            if method != nil { arms.append(.original) }
            if policy == .spaced { arms.append(.daily) }
            return arms
        }

        /// A separate selection for the reference avoids silently changing the predictive worlds.
        var referenceChoice: Replay {
            var copy = self
            if policy == .spaced, dailyTrio { copy.policy = .standard }
            copy.dailyTrio = false
            if procedure != .gaps { copy.procedure = .first }
            return copy
        }

        enum Failure: Error { case invalidSubject, incomplete, invalidSample }

        func run(_ arm: Arm, progress: ((Int) -> Void)? = nil) throws -> Readout {
            // The archive uses a .first reference choice for every ungapped method.
            if family == .offset, !(procedure.infersChange || procedure == .deferral || (procedure == .first && arm == .trio)) {
                throw Failure.invalidSample
            }
            if family == .offset, !availableSeeds.contains(seed) { throw Failure.invalidSample }
            if procedure == .gaps || procedure == .memory || procedure == .notice || procedure == .deferral || procedure
                .infersChange
            {
                guard families.contains(family), family.subjects.contains(subject),
                      availableSeeds.contains(seed), availableScenarios.contains(scenario),
                      reviewChoices.contains(policy), arm == .trio || predictiveArms.contains(arm)
                else { throw Failure.invalidSample }
            }
            if procedure == .notice, noticeController != .combined, noticeController != .memory {
                throw Failure.invalidSample
            }
            if procedure == .deferral, !deferralControllers.contains(deferralController) { throw Failure.invalidSample }
            if arm == .oppositeStart {
                guard procedure.infersChange, let paired = otherOffset else { throw Failure.invalidSample }
                var copy = self
                copy.seed = paired
                return try copy.run(.adapt, progress: progress)
            }
            if arm == .daily, procedure != .notice, procedure != .deferral {
                guard policy == .spaced else { throw Failure.invalidSample }
                var copy = self
                copy.policy = .standard
                return try copy.run(.adapt, progress: progress)
            }

            var appointments: ReviewSchedule?
            var history: RegimeHistory?
            func simulate<P: VirtualPlant>(_ world: VirtualWorld<P>) throws -> [Trial.Sample] {
                if procedure.infersChange, arm != .trio {
                    if arm == .combined || arm == .memory {
                        let control: Coordination = arm == .memory ? .memory : .combined
                        return try control.simulate(world, progress: progress)
                    }
                    let loop = try regimeLoop(for: arm)
                    let result = try RegimeHistory.simulate(loop, world: world, progress: progress)
                    history = result.history
                    return result.samples
                }
                if procedure == .deferral, arm != .trio {
                    let rule = try deferralRule(for: arm)
                    let result = try DeferralLoop(controller: deferralController, rule: rule).simulate(world, progress: progress)
                    appointments = .deferral(rule, result.reviews)
                    return result.samples
                }
                if procedure == .notice, arm != .trio {
                    let result = try ReviewSchedule.simulate(arm, world: world, controller: noticeController, progress: progress)
                    appointments = result.log
                    return result.samples
                }
                if procedure == .gaps {
                    let observed = try gapPattern.applying(
                        to: world, subject: subject, seed: seed, clock: startMinute / 5
                    )
                    if arm == .trio { return try observed.run(Reference(), progress: progress) }
                    return try observed.run(
                        PredictiveController(experiment: .combined, options: .selected, continuity: arm.continuity()),
                        progress: progress
                    )
                }
                if procedure == .memory, arm != .trio {
                    return try arm.coordination().simulate(world, progress: progress)
                }
                switch arm {
                case .adapt:
                    if let method {
                        return try world.run(PredictiveController(experiment: method, options: .selected), progress: progress)
                    }
                    return try world.run(PredictiveController(learning: true), progress: progress)
                case .original:
                    return try world.run(PredictiveController(learning: true), progress: progress)
                case .ablation:
                    return try world.run(PredictiveController(learning: false), progress: progress)
                case .trio:
                    return try world.run(Reference(), progress: progress)
                default: throw Failure.invalidSample
                }
            }

            let trace: [Trial.Sample] = try TrioAdapt.$replaying.withValue(true) {
                if family == .offset {
                    let trial = try OffsetTrial(number: subject, seed: seed, scenario: scenario, policy: policy)
                    return try simulate(trial.world())
                }
                if family == .coordination {
                    let trial = try MealTrial(number: subject, seed: seed, scenario: scenario, policy: policy)
                    return try simulate(trial.world())
                }
                if family == .validation {
                    let trial = try ForecastTrial(number: subject, seed: seed, scenario: scenario, policy: policy)
                    return try simulate(trial.world())
                }
                if let transfer { return try simulate(transfer.world()) }
                guard let adult = VirtualAdult.all.first(where: { $0.number == subject }) else {
                    throw Failure.invalidSubject
                }
                let trial = Trial(subject: adult, seed: seed, scenario: scenario, policy: policy)
                return try simulate(trial.world)
            }
            let result = try Readout(samples: trace, appointments: appointments, history: history)
            _ = try result.inspections(policy)
            return result
        }
    }

    /// A synthetic timeline reduced to what the comparison view actually needs.
    /// The phone does not render meal boluses, rates or delivery quantities.
    struct Readout: Sendable, Equatable, Decodable {
        let cgm: [Int?]
        let factors: [Double]
        let preFactor: Double
        let edits: [Int]
        let rescueCount: Int
        private(set) var appointments: ReviewSchedule?
        private(set) var history: RegimeHistory?

        /// A phone reference file can supply display data only. Synthetic appointments are local and ephemeral.
        enum CodingKeys: String, CodingKey {
            case cgm
            case factors
            case preFactor
            case edits
            case rescueCount
        }

        static let count = length - warmup

        struct Summary: Equatable, Sendable {
            let measured: Int
            let inRange: Int
            let below70: Int
            let below54: Int
            let changes: Int
            let rescues: Int

            var tir: Double { 100 * Double(inRange) / Double(measured) }
            var tbr70: Double { 100 * Double(below70) / Double(measured) }
            var tbr54: Double { 100 * Double(below54) / Double(measured) }
            var coverage: Double { 100 * Double(measured) / Double(Readout.count) }
        }

        init(samples: [Trial.Sample], appointments: ReviewSchedule? = nil, history: RegimeHistory? = nil) throws {
            guard samples.count == length else { throw Replay.Failure.incomplete }
            let prior = samples[(warmup - day) ..< warmup].map(\.decision.factor).sorted()
            let observed = samples.dropFirst(warmup)
            preFactor = (prior[day / 2 - 1] + prior[day / 2]) / 2
            cgm = observed.map(\.sensor)
            factors = observed.map(\.decision.factor)
            edits = observed.compactMap { $0.review == .up || $0.review == .down ? $0.step - warmup : nil }
            rescueCount = observed.filter { $0.rescue > 0 }.count
            self.appointments = appointments
            self.history = history
            try validate()
        }

        /// Also check app-bundled, synthetic reference traces before plotting.
        func validate() throws {
            guard cgm.count == Self.count, factors.count == Self.count else { throw Replay.Failure.incomplete }
            guard appointments == nil || history == nil else { throw Replay.Failure.invalidSample }
            try history?.validate(factors: factors, edits: edits)
            guard preFactor.isFinite, preFactor > 0, cgm.contains(where: { $0 != nil }),
                  cgm.compactMap({ $0 }).allSatisfy({ (39 ... 400).contains($0) }),
                  factors.allSatisfy({ $0.isFinite && $0 > 0 }),
                  edits == Array(Set(edits)).sorted(),
                  edits.allSatisfy({ (1 ..< Self.count).contains($0) && $0.isMultiple(of: day) }),
                  edits.count <= 3,
                  zip(edits, edits.dropFirst()).allSatisfy({ $1 - $0 >= 2 * day }),
                  (0 ... (Self.count / 6)).contains(rescueCount)
            else { throw Replay.Failure.invalidSample }
        }

        var summary: Summary {
            let valid = cgm.compactMap { $0 }
            return Summary(
                measured: valid.count, inRange: valid.filter { (70 ... 180).contains($0) }.count,
                below70: valid.filter { $0 < 70 }.count, below54: valid.filter { $0 < 54 }.count,
                changes: edits.count, rescues: rescueCount
            )
        }

        /// First completed six-hour window with at least 80% of ticks on the given side.
        private func elapsed(_ indices: Range<Int>, predicate: (Double) -> Bool) -> Int? {
            let window = 6 * hour
            var count = 0
            for index in indices {
                if predicate(factors[index] / preFactor) { count += 1 }
                let span = index - indices.lowerBound + 1
                if span > window, predicate(factors[index - window] / preFactor) { count -= 1 }
                if span >= window, count * 5 >= window * 4 { return span * 5 }
            }
            return nil
        }

        func responseMinutes(_ scenario: Scenario) -> Int? {
            let stop: Int
            let rising: Bool
            let half: Double
            switch scenario {
            case .pulseDown,
                 .pulseUp: stop = day
            case .briefDown,
                 .briefUp: stop = 6 * hour
            case .reverse: stop = 3 * day
            default: stop = Self.count
            }
            switch scenario {
            case .briefUp,
                 .mildUp,
                 .pulseUp,
                 .rampUp,
                 .reverse,
                 .strongUp,
                 .up: rising = true
            case .briefDown,
                 .down,
                 .mildDown,
                 .pulseDown,
                 .rampDown,
                 .strongDown: rising = false
            default: return nil
            }
            switch scenario {
            case .mildDown,
                 .mildUp: half = 0.06
            case .strongDown,
                 .strongUp: half = 0.20
            default: half = 0.125
            }
            return elapsed(0 ..< stop) { rising ? $0 >= 1 + half : $0 <= 1 - half }
        }

        func returnMinutes(_ scenario: Scenario) -> Int? {
            let stop: Int
            switch scenario {
            case .pulseDown,
                 .pulseUp: stop = day
            case .briefDown,
                 .briefUp: stop = 6 * hour
            default: return nil
            }
            return elapsed(stop ..< Self.count) { abs($0 - 1) <= 0.10 + 1E-12 }
        }

        var falseShift: Bool {
            let all = 0 ..< Self.count
            return elapsed(all) { $0 >= 1.125 } != nil || elapsed(all) { $0 <= 0.875 } != nil
        }
    }
}
