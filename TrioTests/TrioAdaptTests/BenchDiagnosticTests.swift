import Testing
@testable import Trio

@Suite("TrioAdapt · Local callback exercises") struct BenchDiagnosticTests {
    typealias Audit = TrioAdapt.BenchDiagnostic

    @Test("The seventeen examples have known outcomes and never share state") func deterministic() {
        let first = Audit.run()
        #expect(first.count == 17)
        #expect(first == Audit.run())
        #expect(first.map(\.example) == Audit.Example.allCases)
        #expect(first.filter { !$0.passed }.map(\.example) == [])
        #expect(first.filter(\.expectedStop).count == 11)
        for trial in first {
            #expect(trial.steps.first?.action == .begin)
            #expect(trial.steps.first?.status.phase == .sensor)
            #expect(trial.steps.last?.status.ticks == trial.expectedTicks)
            #expect(trial.steps.last?.status.phase == (trial.expectedStop ? .stopped : .running))
            #expect(trial.steps.map(\.second) == trial.steps.map(\.second).sorted())
        }
    }

    @Test("A one-minute reading while waiting retains the first receipt and callback clock") func inFlight() {
        let steps = Audit.exercise(.inFlight).steps
        #expect(steps.map(\.second) == [0, 30, 31, 61, 64, 65])
        #expect(steps[3].window?.stage == .reply)
        #expect(steps[3].window?.remaining == 29)
        #expect(steps[3].status.ignored == 1)
        #expect(steps.last?.status.ticks == 1)
        #expect(steps.last?.status.syncOffset == 63)
        #expect(steps.last?.status.latency == 35)
        #expect(steps.last?.window?.remaining == 400)
    }

    @Test("A delayed response and a second APS entry cannot add a second tick") func replay() throws {
        for example in [Audit.Example.restart, .duplicate] {
            let snapshots = Audit.exercise(example).steps
            let i = try #require(snapshots.firstIndex { $0.action == .oldReply })
            #expect(snapshots[i].status == snapshots[i - 1].status)
            #expect(snapshots[i + 1].status == snapshots[i].status)
            #expect(snapshots.last?.status.ticks == 1)
        }
    }

    @Test("The borderline instant is included and the first late input ends the test") func limits() throws {
        for example in [Audit.Example.aged, .silent, .timeout] {
            let steps = Audit.exercise(example).steps
            let i = try #require(steps.firstIndex { $0.status.fault == .expired })
            #expect(steps[i - 1].status.active)
            #expect(steps[i].second == steps[i - 1].second + 1)
            #expect(steps[i...].allSatisfy { $0.status == steps[i].status })
        }
        let accepted = Audit.exercise(.alternating)
        #expect(accepted.steps.last?.second == 765)
        #expect(accepted.steps.last?.status.ticks == 3)
        #expect(accepted.steps.last?.status.latency == 5)
    }
}
