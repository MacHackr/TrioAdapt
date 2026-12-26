import Foundation

extension TrioAdapt {
    /// This is a call adapter to the original generators. It does not reimplement any oref decisions.
    struct ReferenceWindow {
        let clock: Date
        let profile: Profile
        let basal: [BasalProfileEntry]
        let preferences: Preferences
        let history: [PumpHistoryEvent]
        let glucose: [BloodGlucose]
        let carbs: [CarbsEntry]
        let targets: [TempTarget]

        func autosense() throws -> Autosens {
            let treatments = glucose.count >= 72 ? try IobHistory.calcTempTreatments(
                history: history.map { $0.computedEvent() },
                profile: profile, clock: clock, autosens: nil, zeroTempDuration: nil
            ) : nil
            func estimate(_ count: Int) throws -> Autosens {
                try AutosensGenerator.generate(
                    glucose: glucose, pumpHistory: history, basalProfile: basal, profile: profile,
                    carbs: carbs, tempTargets: targets, maxDeviations: count, clock: clock,
                    precomputedTreatments: treatments
                )
            }
            let short = try estimate(96)
            let long = try estimate(288)
            return short.ratio < long.ratio ? short : long
        }

        func determine(
            using autosens: Autosens,
            current: TempBasal,
            variables: TrioCustomOrefVariables,
            recent: [BloodGlucose]
        ) throws -> Determination {
            guard let meal = try MealGenerator.generate(
                pumpHistory: history, profile: profile, basalProfile: basal, clock: clock,
                carbHistory: carbs, glucoseHistory: recent
            ) else { throw DeterminationError.missingInputs }
            let iob = try IobGenerator.generate(
                history: history.removingDuplicateSuspendResumeEvents(),
                profile: profile, clock: clock, autosens: autosens
            )
            guard let result = try DeterminationGenerator.generate(
                profile: profile, preferences: preferences, currentTemp: current, iobData: iob,
                mealData: meal, autosensData: autosens, glucose: recent, microBolusAllowed: true,
                trioCustomOrefVariables: variables, currentTime: clock
            ) else { throw DeterminationError.determinationError }
            return result
        }
    }

    /// The closed-loop configuration of Trio v1.1.0 used in TA-01.
    /// No access to Core Data, FileStorage or any device. Dates are supplied by the virtual clock.
    struct Reference: VirtualController {
        private var history: [PumpHistoryEvent] = []
        private var carbs: [CarbsEntry] = []
        private var glucose: [BloodGlucose] = []
        private var cached: Autosens?
        private var previousTime: Date?
        private(set) var autosensRuns = 0
        private(set) var decisions = 0
        private(set) var lastIOB: Double?
        var settings: Preferences

        init() {
            var configured = Preferences()
            configured.maxIOB = 6
            configured.enableSMBAlways = true
            configured.enableUAM = true
            configured.bolusIncrement = 0.05
            settings = configured
        }

        mutating func decide(_ input: Observation) throws -> BenchDecision {
            try decide(input, dynamicVariables: nil)
        }

        mutating func decide(_ input: Observation, dynamicVariables: TrioCustomOrefVariables?) throws -> BenchDecision {
            let clock = input.time
            guard clock.timeIntervalSince1970 > 86400, clock > (previousTime ?? .distantPast) else {
                throw DeterminationError.missingInputs
            }
            previousTime = clock
            recordInput(input)
            let valid = glucose.prefix(3).count == 3 &&
                clock.timeIntervalSince(glucose[0].dateString) <= 720 &&
                clock.timeIntervalSince(glucose[2].dateString) <= 3600
            guard valid else {
                return BenchDecision(factor: Double(cached?.ratio ?? 1), state: .waiting)
            }
            let window = try makeWindow(profile: input.profile, clock: clock)
            // Same 30-minute lifetime as APSManager.autosense().
            if clock.timeIntervalSince(cached?.timestamp ?? .distantPast) >= 1800 {
                cached = try window.autosense()
                cached?.timestamp = clock
                autosensRuns += 1
            }
            guard let autosens = cached else { throw DeterminationError.missingInputs }
            let current = TempBasal(
                duration: input.active?.minutes ?? 0,
                rate: Decimal(algorithmValue: input.active?.hourly ?? 0), temp: .absolute, timestamp: clock
            )
            let hours = Double(settings.maxMealAbsorptionTime) + 0.5
            let cutoff = clock.addingTimeInterval(-hours * 3600)
            let recent = Array(glucose.prefix { $0.dateString >= cutoff })
            let determination = try window.determine(
                using: autosens, current: current, variables: dynamicVariables ?? Self.variables(at: clock), recent: recent
            )
            guard determination.deliverAt != nil else { throw DeterminationError.determinationError }
            let ratio = dynamicVariables == nil ? autosens.ratio : (determination.sensitivityRatio ?? autosens.ratio)
            let decision = Self.virtualize(determination, factor: Double(ratio))
            decisions += 1
            lastIOB = determination.iob?.nearestDouble
            // VirtualPump rejects invalid commands by throwing and terminating that trial.
            // There are no uncertain or partial deliveries in the primary plant.
            recordResponse(decision, time: clock)
            return decision
        }

        private func makeWindow(profile input: BenchProfile, clock: Date) throws -> ReferenceWindow {
            let start = "00:00:00"
            let rate = Decimal(algorithmValue: input.hourly)
            let basal = [BasalProfileEntry(start: start, minutes: 0, rate: rate)]
            let target = Decimal(algorithmValue: input.target)
            let isf = Decimal(algorithmValue: input.sensitivity)
            let ratio = Decimal(algorithmValue: input.gramsPerUnit)

            var profile = try ProfileGenerator.generate(
                pumpSettings: PumpSettings(insulinActionCurve: 6, maxBolus: 15, maxBasal: 4),
                bgTargets: BGTargets(
                    units: .mgdL, userPreferredUnits: .mgdL,
                    targets: [BGTargetEntry(low: target, high: target, start: start, offset: 0)]
                ),
                basalProfile: basal,
                isf: InsulinSensitivities(
                    units: .mgdL, userPreferredUnits: .mgdL,
                    sensitivities: [InsulinSensitivityEntry(sensitivity: isf, offset: 0, start: start)]
                ),
                preferences: settings,
                carbRatios: CarbRatios(units: .grams, schedule: [CarbRatioEntry(start: start, offset: 0, ratio: ratio)]),
                tempTargets: [], clock: clock
            )
            profile.supportedBasalRates = VirtualPump.rates
            profile.suspendOnly = false
            return ReferenceWindow(
                clock: clock, profile: profile, basal: basal, preferences: settings,
                history: history, glucose: glucose, carbs: carbs, targets: []
            )
        }

        static func virtualize(_ result: Determination, factor: Double) -> BenchDecision {
            var action = BenchDecision(micro: result.units?.nearestDouble ?? 0, factor: factor, state: .reference)
            if let rate = result.rate, let minutes = result.duration {
                action.temporary = TemporaryRate(hourly: rate.nearestDouble, minutes: Int(minutes))
            }
            return action
        }

        static func variables(at date: Date) -> TrioCustomOrefVariables {
            TrioCustomOrefVariables(
                average_total_data: 0, weightedAverage: 0, currentTDD: 0, past2hoursAverage: 0, date: date,
                overridePercentage: 100, useOverride: false, duration: 0, unlimited: false, overrideTarget: 0,
                smbIsOff: false, advancedSettings: false, isfAndCr: false, isf: false, cr: false,
                smbIsScheduledOff: false, start: 0, end: 0, smbMinutes: 30, uamMinutes: 30
            )
        }

        private mutating func recordInput(_ input: Observation) {
            let clock = input.time
            let cutoff = clock.addingTimeInterval(-86400)
            while let last = glucose.last, last.dateString < cutoff { glucose.removeLast() }
            while let last = carbs.last, last.createdAt < cutoff { carbs.removeLast() }
            while let last = history.last, last.timestamp < cutoff { history.removeLast() }
            let identifier = String(Int(clock.timeIntervalSince1970))
            if let value = input.sensor {
                glucose.insert(BloodGlucose(
                    id: "g" + identifier, sgv: value, date: Decimal(clock.timeIntervalSince1970 * 1000),
                    dateString: clock, glucose: value
                ), at: 0)
            }
            // The common meal action is already known when the loop runs.
            let prior = clock.addingTimeInterval(-1)
            let grams = input.announcedGrams + input.rescueGrams
            if grams > 0 {
                carbs.insert(CarbsEntry(
                    id: "c" + identifier, createdAt: prior, actualDate: prior,
                    carbs: Decimal(algorithmValue: grams), fat: 0, protein: 0, note: nil,
                    enteredBy: CarbsEntry.local, isFPU: false, fpuID: nil
                ), at: 0)
            }
            if input.mealUnits > 0 {
                recordBolus(input.mealUnits, time: prior, isMicro: false)
            }
        }

        private mutating func recordBolus(_ amount: Double, time: Date, isMicro: Bool) {
            // Model/Helper/PumpEvent+helper.swift uses .bolus with an isSMB flag for both kinds.
            history.insert(PumpHistoryEvent(
                id: "b" + String(Int(time.timeIntervalSince1970)), type: .bolus, timestamp: time,
                amount: Decimal(algorithmValue: amount), duration: 0, isSMB: isMicro, isExternal: false
            ), at: 0)
        }

        private mutating func recordResponse(_ response: BenchDecision, time: Date) {
            if let temp = response.temporary {
                let key = "t" + String(Int(time.timeIntervalSince1970))
                history.insert(PumpHistoryEvent(
                    id: "_" + key, type: .tempBasal, timestamp: time,
                    rate: Decimal(algorithmValue: temp.hourly), temp: .absolute
                ), at: 0)
                history.insert(PumpHistoryEvent(
                    id: key, type: .tempBasalDuration, timestamp: time, durationMin: temp.minutes
                ), at: 0)
            }
            if response.micro > 0 { recordBolus(response.micro, time: time, isMicro: true) }
        }
    }
}
