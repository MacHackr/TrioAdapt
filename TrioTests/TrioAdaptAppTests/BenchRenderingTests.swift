import Foundation
import SwiftUI
import Testing
import UIKit
@testable import Trio

/// In-process SwiftUI rendering of the actual comparison views. No UI automation,
/// paired hardware, app screenshots or settings taken from a user.
@MainActor @Suite("TrioAdapt · iPhone presentation", .serialized)
struct BenchRenderingTests {
    @Test("Paired readout fits compact and large iPhone widths", arguments: [320, 393, 430])
    func layout(width: Int) throws {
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

    @Test("All supported bench scenarios have a unique visible label")
    func scenarios() {
        let choices = TrioAdapt.Scenario.phoneChoices
        #expect(Set(choices) == Set(TrioAdapt.Scenario.allCases))
        #expect(Set(choices.map(\.title)).count == choices.count)
    }
}
