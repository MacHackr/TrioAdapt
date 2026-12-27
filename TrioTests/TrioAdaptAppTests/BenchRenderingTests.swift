import Foundation
import SwiftUI
import Testing
@testable import Trio
import UIKit

/// In-process SwiftUI rendering of the actual comparison views. No UI automation,
/// paired hardware, app screenshots or settings taken from a user.
@MainActor @Suite("TrioAdapt · iPhone presentation", .serialized) struct BenchRenderingTests {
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
                        primary: trace, comparison: trace, title: "Trio 1.1.0", scenario: .up, policy: .fixed, frozen: false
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
                    frozen: false, comparisonPolicy: .standard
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
    ])  func intervention(width: Int) throws {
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
                        policy: selection.policy, frozen: false, comparisonPolicy: selection.policy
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

    @Test("All supported bench scenarios have a unique visible label") func scenarios() {
        let choices = TrioAdapt.Scenario.phoneChoices
        #expect(Set(choices) == Set(TrioAdapt.Scenario.allCases))
        #expect(Set(choices.map(\.title)).count == choices.count)
    }
}
