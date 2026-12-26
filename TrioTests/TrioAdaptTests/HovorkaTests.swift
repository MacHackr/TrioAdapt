import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Transfer model") struct HovorkaTests {
    typealias Plant = TrioAdapt.Hovorka

    @Test("Independent DOP853 values cover fasting, meals, two clearance steps and low values") func reference() throws {
        let meals: [Int: Double] = [25: 70, 255: 33, 410: 21]
        let controls = Set(HovorkaReference.times)
        var largest = 0.0
        var fastingError = 0.0
        var count = 0
        #expect(Plant.Parameters.all.map(\.number) == Array(101 ... 108))
        #expect(HovorkaReference.values.count == 8)
        for (index, p) in Plant.Parameters.all.enumerated() {
            let expected = HovorkaReference.values[index]
            var model = Plant(p)
            var seen: [Double] = []
            fastingError = max(fastingError, abs(model.stationaryHourlyInput - expected[0]))
            for m in 0 ..< 720 {
                let need: Double = (60 ..< 235).contains(m) ? 1.25 : (235 ..< 420).contains(m) ? 0.75 : 1
                let base = (180 ..< 236).contains(m) ? 0 : model.stationaryHourlyInput / 60
                let impulse: Double = (45 ..< 50).contains(m) ? 0.44 : (318 ..< 323).contains(m) ? 0.72 : 0
                try model.advance(unitsPerMinute: base + impulse, newMeal: meals[m] ?? 0, need: need)
                if controls.contains(m + 1) {
                    seen += [model.plasma, model.interstitial]
                }
            }
            #expect(seen.count + 1 == expected.count)
            for (sample, value) in zip(seen, expected.dropFirst()) {
                largest = max(largest, abs(sample - value))
                count += 1
            }
        }
        print("TA-03 DOP853 max error in mg/dL", largest, "fasting input error", fastingError)
        #expect(count == 288)
        #expect(fastingError < 6E-9)
        #expect(largest < 0.01)
    }

    @Test("Flux identities cover renal overflow, suppressed production and reduced utilization") func fluxes() {
        for p in Plant.Parameters.all {
            let model = Plant(p)
            for g in [2.4, 4.5, 6, 9.0, 14] {
                for action in [0.1, 0.8, 1, 1.4] {
                    var x = model.state
                    x[0] = g * p.vg
                    x[1] = 12.35
                    x[4] = action
                    x[5] = 5
                    x[6] = 7
                    x[8] = 45
                    x[9] = 9
                    let v = model.derivative(x, input: 12, need: 1.25)
                    let independent = p.f01 * (g < 4.5 ? g / 4.5 : 1)
                    let escaped = g < 9 ? 0 : 0.003 * (g - 9) * p.vg
                    let net = p.endogenous * (action > 1 ? 0 : 1 - action) - independent - escaped - x[1] * x[3]
                    let balance = v[0] + v[1] + v[8] + v[9]
                    #expect(abs(balance - net) < 1E-12)
                    let clearance = 0.138 * 1.25 * x[7] * p.vi
                    #expect(abs(v[5] + v[6] + v[7] * p.vi + clearance - 12) < 1E-12)
                }
            }
        }
    }

    @Test("Two transit pools reproduce the analytic gamma response to a single meal") func gut() throws {
        for p in Plant.Parameters.all {
            var model = Plant(p)
            for i in 1 ... 240 {
                try model.advance(unitsPerMinute: model.stationaryHourlyInput / 60, newMeal: i == 1 ? 27 : 0, need: 1)
                if i.isMultiple(of: 30) {
                    let t = Double(i) / p.mealTime
                    let first = 27 * 0.8 / 0.180156 * exp(-t)
                    #expect(abs(model.state[8] - first) < 1E-8)
                    #expect(abs(model.state[9] - first * t) < 1E-8)
                }
            }
        }
    }

    @Test("Fasting state is stationary and compensating a clearance change restores equilibrium") func equilibrium() throws {
        var largest = 0.0
        var remaining = 0.0
        var integrationError = 0.0
        for (i, p) in Plant.Parameters.all.enumerated() {
            let base = Plant(p)
            let input = base.stationaryHourlyInput / 60
            let flux = base.derivative(base.state, input: input * 1000, need: 1)
            for i in 0 ... 10 { #expect(abs(flux[i]) < 1E-12) }
            for (j, d) in [0.75, 1.25].enumerated() {
                var uncorrected = base
                var restored = base
                for _ in 0 ..< 480 {
                    try uncorrected.advance(unitsPerMinute: input, newMeal: 0, need: d)
                }
                #expect((uncorrected.plasma - base.plasma) * (d - 1) > 0)

                // The slowest tissue-exchange mode still matters at 120 h. Compare both time
                // points with a separate solver, retaining the original 0.01 mg/dL tolerance.
                for (k, duration) in [7200, 10080].enumerated() {
                    for _ in 0 ..< duration {
                        try restored.advance(unitsPerMinute: input * d, newMeal: 0, need: d)
                    }
                    let reference = HovorkaRelaxation.plasma[i][2 * j + k]
                    integrationError = max(integrationError, abs(restored.plasma - reference))
                    let residual = abs(restored.plasma - base.plasma)
                    if k == 0 { largest = max(largest, residual) } else { remaining = max(remaining, residual) }
                }
            }
        }
        print("TA-03 max residual in mg/dL at 120 h", largest, "at 288 h", remaining, "solver difference", integrationError)
        #expect(largest > 0.18)
        #expect(integrationError < 0.01)
        #expect(remaining < 0.01)
    }

    @Test("Malformed or divergent inputs are rejected atomically") func malformed() throws {
        var model = Plant(Plant.Parameters.all[0])
        let prior = model.state
        #expect(throws: TrioAdapt.Metabolism.Failure.self) { try model.advance(unitsPerMinute: 0, newMeal: -1, need: 1) }
        #expect(throws: TrioAdapt.Metabolism.Failure.self) { try model.advance(unitsPerMinute: 0, newMeal: 0, need: .nan) }
        #expect(throws: TrioAdapt.Metabolism.Failure.self) { try model.advance(unitsPerMinute: .infinity, newMeal: 0, need: 1) }
        #expect(throws: TrioAdapt.Metabolism.Failure.self) {
            try model.advance(unitsPerMinute: .greatestFiniteMagnitude, newMeal: 0, need: 1) }
        #expect(model.state == prior)
    }
}
