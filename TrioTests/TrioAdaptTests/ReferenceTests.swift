import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Reference state and synthetic history")
struct ReferenceTests {
    typealias TA = TrioAdapt
    let origin = Date(timeIntervalSince1970: 1_767_225_600)
    let profile = TA.BenchProfile(TA.VirtualAdult.all[0])

    func frame(_ i: Int, sensor: Int?, pump: TA.VirtualPump, grams: Double = 0) -> TA.Observation {
        TA.Observation(
            time: origin.addingTimeInterval(Double(i) * 300), sensor: sensor, announcedGrams: grams, rescueGrams: 0,
            mealUnits: profile.mealInput(announcedGrams: grams), profile: profile, active: pump.active, previous: pump.receipt
        )
    }

    @Test("Requires three recent readings and refreshes Autosens after 30 minutes")
    func cacheAndStaleness() throws {
        var controller = TA.Reference()
        var pump = TA.VirtualPump()
        for i in 0 ..< 11 {
            let input = frame(i, sensor: i < 8 ? 120 + i : nil, pump: pump)
            let decision = try controller.decide(input)
            #expect(decision.state == ((i < 2 || i == 10) ? .waiting : .reference))
            _ = try pump.accept(decision, profile: profile, meal: 0)
        }
        #expect(controller.autosensRuns == 2)
        #expect(controller.decisions == 8)
        #expect(throws: DeterminationError.missingInputs) {
            try controller.decide(frame(1, sensor: 120, pump: pump))
        }
    }

    @Test("Native IOB sees a confirmed meal bolus")
    func mealIOB() throws {
        var controller = TA.Reference()
        var pump = TA.VirtualPump()
        for i in 0 ..< 6 {
            let input = frame(i, sensor: 125 + i, pump: pump, grams: i == 4 ? 40 : 0)
            let decision = try controller.decide(input)
            _ = try pump.accept(decision, profile: profile, meal: input.mealUnits)
        }
        #expect(try #require(controller.lastIOB) > 3.5)
    }

    @Test("Confirmed microboluses enter the next IOB calculation")
    func smbIOB() throws {
        var controller = TA.Reference()
        var pump = TA.VirtualPump()
        var confirmed = 0.0
        for i in 0 ..< 16 {
            let input = frame(i, sensor: 178 + i * 4, pump: pump)
            let decision = try controller.decide(input)
            let receipt = try pump.accept(decision, profile: profile, meal: 0)
            if confirmed > 0 {
                #expect(try #require(controller.lastIOB) >= confirmed * 0.7)
                return
            }
            confirmed += receipt.micro
        }
        Issue.record("Expected an SMB in a sustained high/rising synthetic case")
    }
}
