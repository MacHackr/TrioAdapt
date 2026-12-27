import Foundation
import SwiftUI
import Testing
@testable import Trio
import UIKit

/// In-process SwiftUI rendering of the actual comparison views. No UI automation,
/// paired hardware, app screenshots or settings taken from a user.
@MainActor @Suite("TrioAdapt · iPhone presentation", .serialized) struct BenchRenderingTests {
    @Test("The native group report renders at narrow and regular widths with the bundled primary archives") func groupCheck() throws {
        // The layout fixture uses the same archived counts on both sides, so the two
        // strict edit criteria are known to fail. The release suite checks real adaptation.
        typealias Group = TrioAdapt.Cohort
        var records: [Group.Pair] = []
        var name = ""
        var cases: [String: TrioAdapt.Readout] = [:]
        for key in Group.keys(.primary) {
            let trial = key.trial.referenceChoice
            if name != trial.resourceName {
                name = trial.resourceName
                cases = try trial.validatedPack(Group.bundled(trial))
            }
            let result = try #require(cases["\(key.scenario.rawValue)-\(key.policy.rawValue)"])
            let counts = try Group.Counts(result, key: key)
            records.append(Group.Pair(key: key, learned: counts, original: counts))
        }
        let group = try Group(.primary, records: records)
        #expect(group.checks().filter { $0.contrast.meets }.count == 12)
        let short = try #require(group.deadline(.ten))
        let long = try #require(group.deadline(.quarter))
        #expect(short.offers == 36 && short.referenceOffers == 36 && short.edits == 28)
        #expect(long.offers == 776 && long.referenceOffers == 776 && long.referenceEdits == 28)
        #expect(short.same == 160 && long.same == 160)
        #expect(short.both == 0 && long.both == 0)
        let joint = try #require(group.overlap(pulse: false))
        #expect(joint.neither == 32 && joint.both == 0 && joint.referenceBoth == 3)
        let grid = try #require(group.rules?.first)
        #expect(grid.records.count == 81 && grid.count(.guaranteed) == 0)
        #expect(grid[.baseline]?.results[.up]?.bothComplete == 32)
        #expect(grid[.baseline]?.results[.down]?.upper == 0)
        for width in [320, 393] {
            let view = VStack {
                AdaptCohortResult(group: group, open: { _ in })
                AdaptCard {
                    AdaptRuleDetail(grid: grid, rule: .constant(.init(low: 11, high: 72)), open: { _ in })
                }
            }
            .environment(\.dynamicTypeSize, width == 320 ? .accessibility1 : .large)
            .environment(\.colorScheme, width == 320 ? .dark : .light)
            .padding(.horizontal, 16)
            .frame(width: CGFloat(width))
            let renderer = ImageRenderer(content: view)
            renderer.scale = 1
            let image = try #require(renderer.uiImage)
            #expect(image.size.width == CGFloat(width) && image.size.height > 700)
        }
    }

    @Test("The same appointment lead is displayed for both daily records") func certainty() throws {
        let trial = TrioAdapt.Replay(subject: 6, seed: 4102, scenario: .up, policy: .standard)
        let first = try trial.run(.adapt)
        let second = try trial.run(.ablation)
        let compact = try TrioAdapt.ReviewCertainty(first, policy: .standard)
        let comparison = try TrioAdapt.ReviewCertainty(second, policy: .standard)
        #expect(compact.offers(.ten) == 0 && comparison.offers(.ten) == 2)
        for width in [320, 393] {
            let view = AdaptCard {
                AdaptCertaintyView(primary: first, comparison: second, otherName: "Ohne Lernen", expanded: true)
            }
            .environment(\.dynamicTypeSize, width == 320 ? .accessibility2 : .large)
            .environment(\.colorScheme, width == 320 ? .dark : .light)
            .padding(.horizontal, 16)
            .frame(width: CGFloat(width))
            let renderer = ImageRenderer(content: view)
            renderer.scale = 1
            let image = try #require(renderer.uiImage)
            #expect(image.size.width == CGFloat(width) && image.size.height > 300)
        }
    }

    @Test("A bounded response clock is labelled even on a narrow phone") func factorLimit() throws {
        let trial = TrioAdapt.GuidedReplay.meals.trial
        let first = try trial.run(.adapt)
        let second = try trial.run(.combined)
        #expect(first.factorResult(trial.scenario, arm: .adapt) == .excluded)
        #expect(second.factorResult(trial.scenario, arm: .combined) == .excluded)
        let view = AdaptSummaryView(
            primary: first, comparison: second, title: trial.title(for: .combined),
            scenario: trial.scenario, policy: trial.policy, comparisonArm: .combined
        )
        .environment(\.dynamicTypeSize, .accessibility2)
        .padding(.horizontal, 16)
        .frame(width: 320)
        let renderer = ImageRenderer(content: view)
        renderer.scale = 1
        let image = try #require(renderer.uiImage)
        #expect(image.size.width == 320 && image.size.height > 400)
    }

    @Test("Guided experiments can be opened on a narrow phone at larger type sizes") func examples() throws {
        for example in TrioAdapt.GuidedReplay.allCases {
            var setup = TrioAdapt.ReplaySetup()
            setup.open(example)
            let view = AdaptGuidedReplay(setup: .constant(setup))
                .environment(\.dynamicTypeSize, .accessibility2)
                .environment(\.colorScheme, .dark)
                .padding(.horizontal, 16)
                .frame(width: 320)
            let renderer = ImageRenderer(content: view)
            renderer.scale = 1
            let image = try #require(renderer.uiImage)
            #expect(image.size.width == 320 && image.size.height > 200)
        }
    }

    @Test("The eight-world comparison uses the same archived reference for each direction") func joint() throws {
        let selection = TrioAdapt.Replay(scenario: .pulseDown)
        let result = try selection.joint(with: .trio, archived: true)
        #expect(result.archived && result.other == .trio)
        #expect(result.rise.scenario == .pulseUp && result.fall.scenario == .pulseDown)
        for width in [320, 393, 430] {
            let view = AdaptCard {
                AdaptJointDetail(report: result, name: "Trio 1.1.0", startsUp: width == 393)
            }
            .environment(\.dynamicTypeSize, width == 320 ? .accessibility2 : .large)
            .environment(\.colorScheme, width == 393 ? .light : .dark)
            .padding(.horizontal, 16)
            .frame(width: CGFloat(width))
            let renderer = ImageRenderer(content: view)
            renderer.scale = 1
            let image = try #require(renderer.uiImage)
            #expect(image.size.width == CGFloat(width))
            #expect(image.size.height > 300)
        }
    }

    @Test("The isolated pilot demonstrates a six-day cost despite one fewer change") func deferredReview() throws {
        typealias TA = TrioAdapt
        var trial = TA.Trial(subject: TA.VirtualAdult.all[0], seed: 10992, scenario: .up, policy: .standard)
        trial.initialScale = 0.85
        let score = try TA.DeferralScore(weights: [Int](repeating: 0, count: TA.DeferralScore.count), threshold: 0)
        func read(_ rule: TA.DeferralRule) throws -> TA.Readout {
            let result = try TA.DeferralLoop(controller: .combined, rule: rule).simulate(trial.world)
            return try TA.Readout(samples: result.samples, appointments: .deferral(rule, result.reviews))
        }
        let learned = try read(.learned(score))
        let reachable = try read(.reachable)
        let report = try TA.DeferralEffect(learned: learned, reachable: reachable)
        #expect(report.outcome == .skippedChange && report.overall.inRangeMinutes == -265)
        for width in [320, 393, 430] {
            let view = AdaptDeferralView(learned: learned, reachable: reachable)
                .environment(\.dynamicTypeSize, width == 320 ? .accessibility2 : .large)
                .environment(\.colorScheme, width == 393 ? .light : .dark)
                .padding(.horizontal, 16)
                .frame(width: CGFloat(width))
            let renderer = ImageRenderer(content: view)
            renderer.scale = 1
            let image = try #require(renderer.uiImage)
            #expect(image.size.width == CGFloat(width))
            #expect(image.size.height > 300)
        }
    }

    @Test("Segmented timing stays readable with two different ticks on a narrow device") func timingLegs() throws {
        let start = Date(timeIntervalSince1970: 1_767_220_000)
        var history = TrioAdapt.BenchTiming()
        for (i, delay) in [58.0, 0.001].enumerated() {
            let at = start.addingTimeInterval(Double(i * 300))
            let stamp = TrioAdapt.BenchTiming.Intervals(
                measured: at, admitted: at, claimed: at, confirmed: at,
                advanced: at.addingTimeInterval(delay), maximumAge: 120, responseTimeout: 60
            )
            history.record(try #require(stamp))
        }
        let view = AdaptCard {
            AdaptTimingDetail(history: history, expanded: true)
        }
        .environment(\.dynamicTypeSize, .accessibility2)
        .padding(.horizontal, 16)
        .frame(width: 320)
        let renderer = ImageRenderer(content: view)
        renderer.scale = 1
        let image = try #require(renderer.uiImage)
        #expect(image.size.width == 320 && image.size.height > 420)
    }

    @Test("A pending or expired window remains legible at large text sizes") func liveWindow() throws {
        typealias Window = TrioAdapt.BenchLink.Window
        let windows = [
            Window(stage: .firstSensor, remaining: 465, limiting: nil),
            Window(stage: .nextSensor, remaining: 302.875, limiting: nil),
            Window(stage: .queue, remaining: 0.125, limiting: .both),
            Window(stage: .reply, remaining: 0, limiting: .callback),
            Window(stage: .aps, remaining: -0.125, limiting: .sensor)
        ]
        let captions = windows.map(AdaptWindowDetail.caption)
        #expect(captions[1].contains("302 s"))
        #expect(captions[2].contains("unter 1 s"))
        #expect(captions[3].contains("Grenze erreicht"))
        #expect(captions[4].contains("Frist verpasst"))
        for item in windows {
            let view = AdaptWindowDetail(window: item)
                .environment(\.dynamicTypeSize, .accessibility2)
                .padding(.horizontal, 24)
                .frame(width: 320)
            let renderer = ImageRenderer(content: view)
            renderer.scale = 1
            let image = try #require(renderer.uiImage)
            #expect(image.size.width == 320 && image.size.height > 100)
        }
    }

    @Test("Local device examples render at large text sizes without device managers") func signalExamples() throws {
        for result in TrioAdapt.BenchDiagnostic.run() {
            let view = AdaptCard {
                AdaptSignalTrace(result: result)
            }
            .environment(\.dynamicTypeSize, .accessibility1)
            .environment(\.colorScheme, result.expectedStop ? .dark : .light)
            .padding(.horizontal, 16)
            .frame(width: 320)
            let renderer = ImageRenderer(content: view)
            renderer.scale = 1
            let image = try #require(renderer.uiImage)
            #expect(image.size.width == 320)
            #expect(image.size.height > 200)
        }
    }

    @Test("The optional matched histories render with the bundled Trio pair") func matched() async throws {
        let model = TrioAdaptComparison()
        model.prepare(TrioAdapt.Replay(scenario: .pulseDown))
        let deadline = ContinuousClock.now.advanced(by: .seconds(90))
        while model.working != nil, ContinuousClock.now < deadline {
            try await Task.sleep(for: .milliseconds(50))
        }
        try #require(model.fromArchive && model.prepared)
        model.measure()
        while model.working != nil, ContinuousClock.now < deadline {
            try await Task.sleep(for: .milliseconds(50))
        }
        try #require(model.paired[.trio]?.begin == TrioAdapt.day)
        try #require(model.paired[.adapt]?.blocks.count == 24)
        for width in [320, 393, 430] {
            let view = AdaptPairedView(model: model, comparator: .trio)
                .environment(\.dynamicTypeSize, width == 320 ? .accessibility1 : .large)
                .environment(\.colorScheme, width == 393 ? .light : .dark)
                .padding(.horizontal, 16)
                .frame(width: CGFloat(width))
            let renderer = ImageRenderer(content: view)
            renderer.scale = 1
            let rendered = try #require(renderer.uiImage)
            #expect(rendered.size.width == CGFloat(width))
            #expect(rendered.size.height > 440)
        }
    }

    @Test("Paired readout fits compact and large iPhone widths", arguments: [320, 393, 430]) func layout(width: Int) throws {
        let request = TrioAdapt.Replay()
        let url = try #require(Bundle.main.url(forResource: request.resourceName, withExtension: "json"))
        let projected = try request.readPack(Data(contentsOf: url))
        let trace = try #require(projected)
        for style in [ColorScheme.light, .dark] {
            let comparison = VStack(spacing: 16) {
                AdaptHeader()
                AdaptCard {
                    AdaptSummaryView(
                        primary: trace, comparison: trace, title: "Trio 1.1.0", scenario: .up, policy: .fixed,
                        comparisonArm: .trio
                    )
                }
                AdaptTimeline(primary: trace, comparison: trace, otherName: "Trio 1.1.0", scenario: .up)
            }
            .environment(\.colorScheme, style)
            .environment(\.dynamicTypeSize, width == 320 ? .accessibility1 : .large)
            .padding(.horizontal, 16)
            .frame(width: CGFloat(width))
            let renderer = ImageRenderer(content: comparison)
            renderer.scale = 1
            let rendered = try #require(renderer.uiImage)
            #expect(rendered.size.width == CGFloat(width))
            #expect(rendered.size.height > 400)
        }
    }

    @Test("Archived and local reference diagnostics at accessibility size") func referenceAudit() throws {
        let selection = TrioAdapt.Replay()
        let url = try #require(Bundle.main.url(forResource: selection.resourceName, withExtension: "json"))
        let data = try Data(contentsOf: url)
        let rise = try selection.readPack(data)
        let fall = try TrioAdapt.Replay(scenario: .down).readPack(data)
        let a = try #require(rise)
        let b = try #require(fall)
        let report = TrioAdapt.ReferenceAudit(archived: a, local: b)
        #expect(!report.matches)
        let view = AdaptReferenceDifferences(report: report, startMinute: 1360)
            .environment(\.dynamicTypeSize, .accessibility2)
            .padding(.horizontal, 16)
            .frame(width: 320)
        let renderer = ImageRenderer(content: view)
        renderer.scale = 1
        let rendered = try #require(renderer.uiImage)
        #expect(rendered.size.width == 320)
        #expect(rendered.size.height > 400)
    }

    @Test(
        "Second-generation setup and review history render with both schedules",
        arguments: [320, 393, 430]
    ) func reducedCadence(width: Int) throws {
        let selection = TrioAdapt.Replay(
            subject: 208, seed: 9101, scenario: .down, policy: .spaced, method: .combined, dailyTrio: true
        )
        let two = try selection.run(.adapt)
        let five = try selection.run(.daily)
        let cards = VStack(spacing: 16) {
            AdaptExperimentSetup(selection: .constant(selection))
            AdaptCard {
                AdaptSummaryView(
                    primary: two, comparison: five, title: "Fünf Termine", scenario: .down, policy: .spaced,
                    comparisonArm: .daily, comparisonPolicy: .standard
                )
            }
            AdaptInspectionView(
                primary: two, comparison: five, otherName: "Fünf Termine", policy: .spaced, otherPolicy: .standard
            )
            AdaptTimeline(
                primary: two, comparison: five, otherName: "Fünf Termine", scenario: .down,
                startMinute: selection.startMinute
            )
        }
        .environment(\.dynamicTypeSize, width == 320 ? .accessibility1 : .large)
        .padding(.horizontal, 16)
        .frame(width: CGFloat(width))
        let renderer = ImageRenderer(content: cards)
        renderer.scale = 1
        let image = try #require(renderer.uiImage)
        #expect(image.size.width == CGFloat(width))
        #expect(image.size.height > 1000)
    }

    @Test("Memory and missing-data controls on compact and regular devices", arguments: [
        320,
        393,
        430
    ]) func intervention(width: Int) throws {
        for procedure in [TrioAdapt.Replay.Procedure.memory, .gaps] {
            var selection = TrioAdapt.Replay(scenario: .down, policy: .standard)
            selection.procedureChoice = procedure
            if procedure == .memory { selection.subject = 308 }
            if procedure == .gaps { selection.gapPattern = .shifted }
            let control = procedure == .memory ? TrioAdapt.Arm.current : .whole
            let name = selection.title(for: control)
            let trace = try selection.run(.adapt)
            let other = try selection.run(control)
            let cards = VStack(alignment: .leading, spacing: 16) {
                AdaptExperimentSetup(selection: .constant(selection))
                AdaptCard {
                    AdaptSummaryView(
                        primary: trace, comparison: other, title: name, scenario: .down,
                        policy: selection.policy, comparisonArm: control, comparisonPolicy: selection.policy
                    )
                }
                AdaptTimeline(
                    primary: trace, comparison: other, otherName: name, scenario: .down,
                    startMinute: selection.startMinute
                )
            }
            .environment(\.dynamicTypeSize, width == 320 ? .accessibility1 : .large)
            .environment(\.colorScheme, width == 393 ? .light : .dark)
            .padding(.horizontal, 16)
            .frame(width: CGFloat(width))
            let renderer = ImageRenderer(content: cards)
            renderer.scale = 1
            let rendered = try #require(renderer.uiImage)
            #expect(rendered.size.width == CGFloat(width))
            #expect(rendered.size.height > 400)
        }
    }

    @Test("Appointment timing and late supplements stay visible on compact iPhones", arguments: [
        320,
        393,
        430
    ]) func timing(width: Int) throws {
        var choice = TrioAdapt.Replay(scenario: .down)
        choice.procedureChoice = .notice
        choice.subject = 308
        let early = try choice.run(.adapt)
        let late = try choice.run(.bound)
        let label = choice.title(for: .bound)
        #expect(try early.inspections(.standard).filter { $0.invitation == .advance }.count == 4)
        #expect(try late.inspections(.standard).filter { $0.invitation == .short }.count == 2)
        let view = VStack(alignment: .leading, spacing: 16) {
            AdaptExperimentSetup(selection: .constant(choice))
            AdaptCard {
                AdaptSummaryView(
                    primary: early, comparison: late, title: label, scenario: .down,
                    policy: choice.policy, comparisonArm: .bound, comparisonPolicy: choice.policy
                )
            }
            AdaptInspectionView(
                primary: early, comparison: late, otherName: label, policy: choice.policy, otherPolicy: choice.policy
            )
        }
        .environment(\.dynamicTypeSize, width == 320 ? .accessibility1 : .large)
        .environment(\.colorScheme, width == 393 ? .light : .dark)
        .padding(.horizontal, 16)
        .frame(width: CGFloat(width))
        let renderer = ImageRenderer(content: view)
        renderer.scale = 1
        let rendered = try #require(renderer.uiImage)
        #expect(rendered.size.width == CGFloat(width))
        #expect(rendered.size.height > 600)
    }

    @Test("The paired offset and local explanation render together", arguments: [320, 393, 430]) func offset(width: Int) throws {
        var choice = TrioAdapt.Replay(scenario: .pulseDown, policy: .standard)
        choice.procedureChoice = width == 320 ? .regimeMemory : .regime
        choice.family = .offset
        choice.seed = width == 393 ? 9301 : 9302
        let current = try choice.run(.adapt)
        let control = try choice.run(.zero)
        let note = try #require(choice.regimeNote(for: .zero))
        let day = TrioAdapt.DisplayDay(1, startMinute: choice.startMinute)
        let point = try #require(current.history?.point(at: day.start))
        #expect(point.valid)
        #expect(day.clockLabel(at: 0) == "01:35")
        #expect(control.history?.point(at: day.start)?.estimate.bias == 0)
        let view = VStack(alignment: .leading, spacing: 16) {
            AdaptExperimentSetup(selection: .constant(choice))
            AdaptCard {
                Text(note).font(.footnote)
                AdaptRegimeDetail(point: point, day: day)
            }
        }
        .environment(\.dynamicTypeSize, width == 320 ? .accessibility2 : .large)
        .environment(\.colorScheme, width == 393 ? .light : .dark)
        .padding(.horizontal, 16)
        .frame(width: CGFloat(width))
        let renderer = ImageRenderer(content: view)
        renderer.scale = 1
        let image = try #require(renderer.uiImage)
        #expect(image.size.width == CGFloat(width))
        #expect(image.size.height > 600)
    }

    @Test("Hourly model explanation follows a shifted clock at large text sizes", arguments: [
        320,
        393,
        430
    ]) func regime(width: Int) throws {
        let day = TrioAdapt.DisplayDay(2, startMinute: 65)
        let point = TrioAdapt.RegimeHistory.Point(
            step: day.start + 4 * TrioAdapt.hour,
            estimate: .init(
                bias: 0,
                change: 0,
                spread: 0.1,
                down: 0.2,
                neutral: 0.7,
                up: 0.1,
                brief: 0.2,
                sustained: 0.1
            ),
            observations: 11, phase: .edited, factor: 1
        )
        #expect(point.valid)
        let view = AdaptCard {
            AdaptRegimeDetail(point: point, day: day)
        }
        .environment(\.dynamicTypeSize, width == 320 ? .accessibility2 : .large)
        .environment(\.colorScheme, width == 393 ? .light : .dark)
        .padding(.horizontal, 16)
        .frame(width: CGFloat(width))
        let renderer = ImageRenderer(content: view)
        renderer.scale = 1
        let image = try #require(renderer.uiImage)
        #expect(image.size.width == CGFloat(width))
        #expect(image.size.height > 200)
    }

    @Test("All supported bench scenarios have a unique visible label") func scenarios() {
        let choices = TrioAdapt.Scenario.phoneChoices
        #expect(Set(choices) == Set(TrioAdapt.Scenario.allCases))
        #expect(Set(choices.map(\.title)).count == choices.count)
    }
}
