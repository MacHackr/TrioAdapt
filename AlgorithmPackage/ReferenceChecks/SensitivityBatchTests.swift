import Testing
@testable import Trio

@Suite("TrioAdapt · Original sensitivity series") struct SensitivityBatchTests {
    typealias TA = TrioAdapt
    typealias Batch = TA.SensitivityBatch

    @Test("A group cannot include additional references or arbitrary profile identifiers") func design() throws {
        for series in [Batch.Series.stress, .settings] {
            for id in [2, 11, 101] {
                #expect(throws: TA.Metabolism.Failure.self) {
                    try Batch(series: series, subject: id, seed: series.seeds.lowerBound)
                }
            }
            for seed in [series.seeds.lowerBound - 1, series.seeds.upperBound + 1] {
                #expect(throws: TA.Metabolism.Failure.self) { try Batch(series: series, subject: 3, seed: seed) }
            }
        }
        let stress = Batch.Series.stress.cells
        #expect(stress.count == 16 && Set(stress.map(\.0)).count == 16)
        #expect(stress.allSatisfy { $0.1 == .fixed })
        #expect(Batch.Series.settings.cells.map(\.0) == [.up, .up, .down, .down])
        #expect(Batch.Series.settings.cells.map(\.1) == [.strict, .lenient, .strict, .lenient])
    }

    @Test("The shared history reproduces all single-case samples even with gaps and different review criteria")  func equality() throws {
        for series in [Batch.Series.stress, .settings] {
            let study = try Batch(series: series, subject: 3, seed: series.seeds.lowerBound)
            let result = try study.evaluate(PrefixTests.Control(), name: "test")
            let meta = result.evidence
            let cells = series.cells
            #expect(result.traces.count == cells.count && meta.classes.count == TA.length)
            #expect(meta.scenarios == cells.map(\.0.rawValue) && meta.policies == cells.map(\.1.rawValue))
            #expect(meta.classes.allSatisfy { $0.count == cells.count })
            #expect(meta.classes.prefix(TA.warmup).allSatisfy { Set($0) == [0] })
            #expect(meta.classes.last.map { Set($0).count } ?? 0 >= 2)
            #expect(meta.calls == meta.classes.reduce(0) { $0 + Set($1).count })
            for (index, cell) in cells.enumerated() {
                let single = TA.Trial(
                    subject: TA.VirtualAdult.all[2],
                    seed: series.seeds.lowerBound,
                    scenario: cell.0,
                    policy: cell.1
                )
                let expected = try single.run(PrefixTests.Control())
                let equal = result.traces[index] == expected
                #expect(equal)
                if cell.0 == .gap {
                    #expect(expected.filter { $0.sensor == nil }.count == 6 * 4 * TA.hour)
                }
            }
        }
    }
}
