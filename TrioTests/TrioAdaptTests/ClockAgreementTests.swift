import Testing
@testable import Trio

@Suite("TrioAdapt · Time in range in two parallel simulations") struct ClockAgreementTests {
    typealias TA = TrioAdapt
    typealias Clock = TA.ClockAgreement
    typealias Zone = Clock.Zone
    let count = TA.Readout.count

    @Test("Check all 16 cells at the precise interval endpoints")  func membership() throws {
        let readings = [53.99, 54, 69.99, 70, 180, 180.01]
        for x in readings {
            let a = try Zone(x)
            for y in readings {
                let b = try Zone(y)
                for area in Clock.Area.allCases {
                    func inside(_ value: Double) -> Bool {
                        switch area {
                        case .low: return value < 70
                        case .veryLow: return value < 54
                        case .target: return (70 ... 180).contains(value)
                        }
                    }
                    let one = [Zone?](repeating: a, count: count)
                    let two = [Zone?](repeating: b, count: count)
                    let data = try #require(Clock(one, two, signal: .model, area: area, dayIndex: 2))
                    #expect(data.observed == 1440)
                    #expect(data.difference == (inside(x) ? 1440 : 0) - (inside(y) ? 1440 : 0))
                    #expect(data.separate == (inside(x) == inside(y) ? 0 : 1440))
                    #expect(data.minutes(.both) == (inside(x) && inside(y) ? 1440 : 0))
                }
            }
        }
    }

    @Test("Cancellation of exclusive minutes is different from agreement")  func swapped() throws {
        var a = [Zone?](repeating: .high, count: count)
        var b = a
        a[0] = .target
        b[1] = .target
        a[2] = .target
        b[2] = .target
        a[3] = nil
        b[3] = nil
        let result = try #require(Clock(a, b, signal: .sensor, area: .target))
        #expect(result.minutes(.primary) == 5 && result.minutes(.other) == 5 && result.minutes(.both) == 5)
        #expect(result.minutes(.neither) == (count - 4) * 5 && result.observed == (count - 1) * 5)
        #expect(result.separate == 10 && result.difference == 0)
        #expect(result.state(at: 3) == .missing)
        #expect(result.state(at: .min) == nil && result.state(at: .max) == nil)
        #expect(Clock(a, b, signal: .model, area: .target) == nil)
        b[3] = .veryLow
        #expect(Clock(a, b, signal: .sensor, area: .target) == nil)
    }

    @Test("Navigation respects gaps, the day selection and a run across midnight")  func selection() throws {
        var a = [Zone?](repeating: .high, count: count)
        var b = a
        for index in 287 ... 292 { a[index] = .low }
        a[290] = nil
        b[290] = nil
        let whole = try #require(Clock(a, b, signal: .sensor, area: .low))
        #expect(whole.next(.primary, after: 287) == 291 && whole.next(.primary, after: 292) == 287)
        #expect(whole.next(.other, after: 285) == nil && whole.next(.missing, after: 0) == 290)
        let day = try #require(Clock(a, b, signal: .sensor, area: .low, dayIndex: 1))
        #expect(day.next(.primary, after: 287) == 288 && day.next(.primary, after: 292) == 288)
        #expect(day.state(at: 287) == nil && day.state(at: 288) == .primary && day.state(at: 576) == nil)
        #expect(day.difference == 20 && whole.difference == 25)
        for i in [-1, 6, Int.max] { #expect(Clock(a, b, signal: .sensor, area: .target, dayIndex: i) == nil) }
        #expect(Clock([], [], signal: .model, area: .low) == nil)
    }

    @Test("Sensor gaps leave the independent model clock intact")  func missingSensor() throws {
        let trial = TA.Replay(subject: 3, seed: 5101, scenario: .gap)
        let a = try trial.run(.adapt)
        let b = try trial.run(.ablation)
        let sensor = try #require(Clock(a, b, signal: .sensor, area: .target))
        let model = try #require(Clock(a, b, signal: .model, area: .target))
        #expect(sensor.minutes(.missing) == 1440 && sensor.observed == 7200)
        #expect(model.minutes(.missing) == 0 && model.observed == 8640)
        var incomplete = b
        incomplete.modelZones = nil
        #expect(Clock(a, incomplete, signal: .model, area: .target) == nil)
    }
}
