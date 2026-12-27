import SwiftUI
import Testing
@testable import Trio
import UIKit

@MainActor @Suite("TrioAdapt · Prospective weight comparison", .serialized) struct PoolRenderingTests {
    @Test("The full paired report and its clock render on a compact phone with large text")  func paired() throws {
        let trial = TrioAdapt.Replay(subject: 4, seed: 4101, scenario: .pulseDown, policy: .standard)
        let pair = try TrioAdapt.PoolComparison(trial)
        let first = try trial.run(.adapt)
        for width in [320, 393] {
            let view = AdaptCard {
                AdaptPoolReport(pair: pair, first: first, reference: nil)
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
