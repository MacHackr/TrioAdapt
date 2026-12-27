import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · One synthetic case with opposing low times") struct PlasmaReplayTests {
    typealias TA = TrioAdapt

    private func data(_ trial: TA.Replay, zones: Bool) throws -> Data {
        let name = trial.resourceName + (zones ? "-zones" : "")
        #if SWIFT_PACKAGE
            let root = URL(fileURLWithPath: #filePath).resolvingSymlinksInPath()
                .deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent()
            let folder = zones ? "TrioAdaptPlasma" : "TrioAdapt"
            let path = root.appendingPathComponent("Trio/Resources/\(folder)/\(name).json")
        #else
            let path = try #require(Bundle.main.url(forResource: name, withExtension: "json"))
        #endif
        return try Data(contentsOf: path)
    }

    @Test("The real app selection loads two linked archives and computes its other trajectory locally") func example() throws {
        let guide = TA.GuidedReplay.observation
        var setup = TA.ReplaySetup()
        setup.open(guide)
        #expect(setup.comparator == .trio && setup.trial.method == .combined && setup.trial.policy == .standard)
        let trial = setup.trial
        let sensor = try data(trial, zones: false)
        let companion = try data(trial, zones: true)
        let plain = try #require(try trial.readPack(sensor))
        let archived = try #require(try trial.readPack(sensor, plasma: companion))
        #expect(plain.modelZones == nil && archived.summary == plain.summary)
        let observed = try trial.run(.adapt)
        let a = try #require(observed.modelZones)
        let b = try #require(archived.modelZones)
        let left = try #require(TA.ZoneOverlap(cgm: observed.cgm, model: a, threshold: .low))
        let right = try #require(TA.ZoneOverlap(cgm: archived.cgm, model: b, threshold: .low))
        #expect(left.modelMinutes == 275 && right.modelMinutes == 145)
        #expect(left.measuredMinutes == 215 && right.measuredMinutes == 240)
        #expect(left.minutes(.both) == 165 && right.minutes(.both) == 115)
        #expect(left.minutes(.sensorOnly) == 50 && right.minutes(.modelOnly) == 30)
        #expect(TA.LowSpans(observed.cgm, threshold: .low).episodes == 7)
        #expect(TA.LowSpans(archived.cgm, threshold: .low).episodes == 4)
        #expect(observed.summary.changes == 1 && archived.summary.changes == 2)
        #expect(observed.summary.rescues == 7 && archived.summary.rescues == 5)
    }

    @Test("An altered model zone changes the display audit even if the entire sensor trace is unchanged") func independentAudit() throws {
        let trial = TA.GuidedReplay.observation.trial
        let sensor = try data(trial, zones: false)
        let companion = try data(trial, zones: true)
        let archived = try #require(try trial.readPack(sensor, plasma: companion))
        let zones = try #require(archived.modelZones)
        var values = zones.points.map { [50.0, 60.0, 110.0, 210.0][$0.rawValue] }
        let same = TA.ReferenceAudit(archived: archived, local: archived)
        #expect(same.matches && same.comparedModel && same.changedModel == 0)
        values[575] = values[575] == 50 ? 60 : 50
        var copy = archived
        copy.modelZones = try TA.PlasmaZones(values: values)
        let changed = TA.ReferenceAudit(archived: archived, local: copy)
        #expect(changed.comparedModel && !changed.matches && changed.changedModel == 1)
        #expect(changed.firstStep == 575 && changed.changedReadings == 0 && changed.changedFactors == 0)
        let plain = try #require(try trial.readPack(sensor))
        let limited = TA.ReferenceAudit(archived: plain, local: copy)
        #expect(limited.matches && !limited.comparedModel)
    }
}
