import SwiftUI
import Testing
@testable import Trio
import UIKit

@MainActor @Suite("TrioAdapt · Retrospective low-run navigation", .serialized) struct LowRenderingTests {
    @Test("The interactive model breakdown renders at narrow widths with simulated gaps and both limits") func model() throws {
        let trial = TrioAdapt.Replay(subject: 3, seed: 5101, scenario: .gap)
        let result = try trial.run(.adapt)
        let model = try #require(result.modelZones)
        let other = try trial.run(.ablation)
        let agreement = try #require(TrioAdapt.ClockAgreement(result, other, signal: .sensor, area: .target))
        #expect(agreement.minutes(.missing) == 1440)
        #expect(agreement.observed == 7200)
        let index = try #require(result.cgm.firstIndex(where: { $0 == nil }))
        for level in TrioAdapt.LowSpans.Threshold.allCases {
            let comparison = try #require(TrioAdapt.ZoneOverlap(cgm: result.cgm, model: model, threshold: level))
            #expect(comparison.missingMinutes == 1440)
            for width in [320, 393] {
                let view = AdaptCard {
                    AdaptClockDetail(
                        report: agreement, primaryTitle: "TrioAdapt", otherName: "Ohne Lernen",
                        index: index, startMinute: trial.startMinute,
                        jump: { _ in Issue.record("Rendering cannot navigate to another period") }
                    )
                    AdaptOverlap(
                        name: "TrioAdapt", report: comparison, index: index, startMinute: trial.startMinute,
                        jump: { _ in Issue.record("Rendering cannot change the active time") }
                    )
                }
                .environment(\.dynamicTypeSize, width == 320 ? .accessibility2 : .large)
                .environment(\.colorScheme, width == 320 ? .dark : .light)
                .padding(.horizontal, 16)
                .frame(width: CGFloat(width))
                let renderer = ImageRenderer(content: view)
                renderer.scale = 1
                let image = try #require(renderer.uiImage)
                #expect(image.size.width == CGFloat(width) && image.size.height > 55)
            }
        }
    }

    @Test("Clock, minimum and navigation remain visible on narrow phones and at accessibility sizes") func details() throws {
        let cgm: [Int?] = [60, 53, nil, 99, 61, 43, 61, 41, nil, 48, 69, 53]
        let runs = TrioAdapt.LowSpans(cgm, threshold: .low)
        for width in [320, 393] {
            for i in [2, 4] {
                let view = AdaptCard {
                    AdaptLowRow(
                        name: "Trio 1.1.0", color: AdaptPalette.reference,
                        runs: runs, index: i, startMinute: 1430, missing: cgm[i] == nil,
                        jump: { _ in Issue.record("Rendering cannot select a different measurement") }
                    )
                }
                .environment(\.dynamicTypeSize, width == 320 ? .accessibility2 : .large)
                .environment(\.colorScheme, width == 320 ? .dark : .light)
                .padding(.horizontal, 16)
                .frame(width: CGFloat(width))
                let renderer = ImageRenderer(content: view)
                renderer.scale = 1
                let image = try #require(renderer.uiImage)
                #expect(image.size.width == CGFloat(width) && image.size.height > 125)
            }
        }
    }
}
