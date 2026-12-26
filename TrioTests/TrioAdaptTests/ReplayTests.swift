import Foundation
import Testing
@testable import Trio

@Suite("TrioAdapt · iPhone and research parity")
struct ReplayTests {
    typealias TA = TrioAdapt

    @Test("The phone's eight-day replay matches the frozen export, including return after a pulse")
    func parity() throws {
        var ticks: [Int] = []
        let replay = TA.Replay(subject: 7, seed: 4103, scenario: .pulseDown)
        let report = try replay.run(.adapt) { tick in
            #expect(TA.replaying)
            ticks.append(tick)
        }
        #expect(!TA.replaying)
        #expect(ticks.last == TA.length)
        #expect(ticks.count == 8 * 24)
        #expect(report.summary.measured == 1728)
        #expect(report.summary.inRange == 1724)
        #expect(report.summary.below70 == 2)
        #expect(report.summary.below54 == 0)
        #expect(report.summary.changes == 0)
        #expect(report.responseMinutes(.pulseDown) == 13 * 60)
        #expect(report.returnMinutes(.pulseDown) == 14 * 60)
        #expect(report.returnMinutes(.down) == nil)
        #expect(report.responseMinutes(.stable) == nil)
    }

    @Test("Incomplete traces and missing profiles cannot create a readout")
    func malformed() throws {
        #expect(throws: TA.Replay.Failure.incomplete) { try TA.Readout(samples: []) }
        #expect(throws: TA.Replay.Failure.invalidSubject) { try TA.Replay(subject: 0).run(.adapt) }
        #expect(throws: TA.Replay.Failure.invalidSubject) { try TA.Replay(subject: 11).run(.trio) }
        let broken = Data(#"{"cgm":[110],"factors":[1.10],"preFactor":1,"edits":[],"rescueCount":0}"#.utf8)
        let decoded = try JSONDecoder().decode(TA.Readout.self, from: broken)
        #expect(throws: TA.Replay.Failure.incomplete) { try decoded.validate() }
    }

    @Test("Missing samples decrease coverage and never contribute to time in range")
    func lostSignal() throws {
        let report = try TA.Replay(subject: 1, seed: 101, scenario: .gap).run(.ablation)
        #expect(report.summary.measured == TA.Readout.count - 6 * 4 * TA.hour)
        #expect(abs(report.summary.coverage - 100 * 5.0 / 6) < 1E-8)
        #expect(!report.falseShift)
    }

    @Test("Cancellation propagates instead of publishing an incomplete comparison")
    func cancel() async {
        let work = Task.detached {
            try TA.Replay(subject: 1, seed: 101).run(.trio)
        }
        work.cancel()
        switch await work.result {
        case let .failure(error): #expect(error is CancellationError)
        case .success: Issue.record("Cancelled trial published a result")
        }
    }
}
