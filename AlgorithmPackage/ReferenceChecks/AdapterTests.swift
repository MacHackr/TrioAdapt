import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · Cross-check the original in-process oref call boundary", .serialized)
struct AdapterTests {
    @Test("Exact normalized decisions for unchanged inputs", arguments: ParityScenarios.allNames)
    func directComparison(_ key: String) throws {
        let scenario = ParityScenarios.build(key)
        let upstream = try ParityScenarios.runPipeline(scenario)
        let window = TrioAdapt.ReferenceWindow(
            clock: scenario.clock, profile: upstream.profile, basal: scenario.basalProfile, preferences: scenario.preferences,
            history: scenario.pumpHistory, glucose: scenario.glucose, carbs: scenario.carbs, targets: scenario.tempTargets
        )
        let sensitivity = try window.autosense()
        #expect(sensitivity.ratio == upstream.autosens.ratio)
        let fromAdapter = try window.determine(
            using: sensitivity, current: scenario.currentTemp, variables: scenario.orefVariables, recent: scenario.glucose
        )
        let actual = try ParityHarness.normalizeDeterminationId(ParityHarness.canonicalJSON(fromAdapter))
        let expected = try ParityHarness.normalizeDeterminationId(ParityHarness.canonicalJSON(upstream.determination))
        #expect(actual == expected)
    }
}
