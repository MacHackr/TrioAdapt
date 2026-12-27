import SwiftUI
import Testing
@testable import Trio
import UIKit

@MainActor @Suite("TrioAdapt · Delayed synthetic forecast display", .serialized) struct BandRenderingTests {
    @Test("The interactive report and a forecast after an interruption fit the phone at large text") func paired() throws {
        for trial in [
            TrioAdapt.Replay(subject: 3, seed: 5101, scenario: .gap),
            TrioAdapt.Replay(subject: 102, seed: 8102, scenario: .pulseDown, policy: .standard)
        ] {
            let pair = try TrioAdapt.BandComparison(trial)
            let first = try trial.run(.adapt)
            for width in [320, 393] {
                let view = AdaptCard {
                    AdaptBandReport(pair: pair, first: first, reference: nil)
                }
                .environment(\.dynamicTypeSize, width == 320 ? .accessibility1 : .large)
                .environment(\.colorScheme, width == 320 ? .dark : .light)
                .padding(.horizontal, 16)
                .frame(width: CGFloat(width))
                let renderer = ImageRenderer(content: view)
                renderer.scale = 1
                let image = try #require(renderer.uiImage)
                #expect(image.size.width == CGFloat(width) && image.size.height > 680)
            }
        }
    }
}
