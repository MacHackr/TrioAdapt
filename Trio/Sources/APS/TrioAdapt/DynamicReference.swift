#if TRIO_ALGORITHM_PACKAGE
    import Foundation

    extension TrioAdapt {
        /// TA-02. Synthetic replacement for querying asynchronous pump and TDD stores.
        /// This supplies inputs. All ISF, TDD-dependent basal and bolus logic remains upstream.
        struct DoseHistory {
            private struct Window {
                var values: [Decimal]
                var next = 0
                var sum: Decimal

                init(count: Int, fill: Decimal) {
                    values = Array(repeating: fill, count: count)
                    sum = fill * Decimal(count)
                }

                mutating func append(_ value: Decimal) {
                    sum += value - values[next]
                    values[next] = value
                    next = (next + 1) % values.count
                }

                var mean: Decimal { sum / Decimal(values.count) }
            }

            private var delivered: Window
            private var meals = Array(repeating: Decimal(0), count: day)
            private var short: Window
            private var long: Window
            private var previousTime: Date?
            private var previousMeal: Double?

            init(profile: BenchProfile) {
                let historical = Decimal(1800) / Decimal(algorithmValue: profile.sensitivity)
                delivered = Window(count: day, fill: historical / Decimal(day))
                short = Window(count: 2 * hour + 1, fill: historical)
                long = Window(count: 10 * day, fill: historical)
            }

            mutating func observe(_ input: Observation, weight: Decimal) throws -> TrioCustomOrefVariables {
                if let previousTime {
                    guard input.time.timeIntervalSince(previousTime) == 300, let receipt = input.previous,
                          receipt.meal == previousMeal, receipt.total.isFinite, receipt.total >= 0
                    else { throw DeterminationError.missingInputs }
                    meals[delivered.next] = Decimal(algorithmValue: receipt.meal)
                    delivered.append(Decimal(algorithmValue: receipt.total))
                } else if input.previous != nil {
                    throw DeterminationError.missingInputs
                }
                // A meal bolus precedes a determination by one second. Shift the left
                // edge accordingly, retaining only the basal and micro interval there.
                let current = delivered.sum - meals[delivered.next] + Decimal(algorithmValue: input.mealUnits)
                guard current > 0 else { throw DeterminationError.missingInputs }
                previousTime = input.time
                previousMeal = input.mealUnits
                short.append(current)
                long.append(current)
                var output = Reference.variables(at: input.time)
                output.currentTDD = current
                output.average_total_data = long.mean
                output.past2hoursAverage = short.mean
                output.weightedAverage = weight * short.mean + (1 - weight) * long.mean
                return output
            }
        }

        struct DynamicReference: VirtualController {
            private(set) var reference = Reference()
            private var history: DoseHistory?

            init(sigmoid: Bool) {
                reference.settings.useNewFormula = true
                reference.settings.sigmoid = sigmoid
                reference.settings.useWeightedAverage = true
                reference.settings.tddAdjBasal = true
            }

            mutating func decide(_ input: Observation) throws -> BenchDecision {
                if history == nil { history = DoseHistory(profile: input.profile) }
                guard let variables = try history?.observe(input, weight: reference.settings.weightPercentage) else {
                    throw DeterminationError.missingInputs
                }
                return try reference.decide(input, dynamicVariables: variables)
            }
        }
    }
#endif
