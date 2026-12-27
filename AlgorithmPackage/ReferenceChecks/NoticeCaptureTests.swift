import Testing
@testable import Trio

@Suite("TrioAdapt · Notice development cohort") struct NoticeCaptureTests {
    typealias TA = TrioAdapt

    @Test("Only eligible synthetic development worlds are accepted") func matrix() throws {
        for (number, seed, scenario) in [
            (3, 9070, TA.Scenario.up), (201, 9070, .down), (301, 9070, .up), (1, 9066, .up),
            (1, 9100, .up), (901, 9067, .strongDown)
        ] {
            #expect(throws: TA.Metabolism.Failure.self) {
                try TA.NoticeCapture.run(subject: number, seed: UInt64(seed), scenario: scenario)
            }
        }
    }

    @Test("Both controllers record the five daily opportunities independently") func pilots() throws {
        for (number, seed, scenario) in [(1, 9067, TA.Scenario.gap), (901, 9069, .down)] {
            let pair = try TA.NoticeCapture.run(subject: number, seed: UInt64(seed), scenario: scenario)
            for records in [pair.combined, pair.memory] {
                #expect(records.count == 5)
                var lastEdit = false
                for item in records {
                    #expect(item.readings.count == TA.day)
                    #expect(item.locked == lastEdit)
                    let prefix = Array(item.readings.prefix(216))
                    let input = try TA.NoticeInput(prefix, locked: lastEdit)
                    #expect(input.features == item.features)
                    #expect(input.insufficient == item.insufficient)
                    #expect(item.event != "none")
                    lastEdit = item.event == "up" || item.event == "down"
                    #expect(!lastEdit || !item.locked)
                }
            }
        }
    }
}
