import SwiftUI

/// Pull distance via layout frames — iOS 17 fallback only.
struct HomePullOffsetKey: PreferenceKey {
    static var defaultValue: CGFloat = 0
    static func reduce(value: inout CGFloat, nextValue: () -> CGFloat) {
        value = nextValue()
    }
}

/// Streams the pull-down distance from the scroll geometry on iOS 18+.
struct HomePullOffsetReader: ViewModifier {
    let onChange: (CGFloat) -> Void

    func body(content: Content) -> some View {
        if #available(iOS 18.0, *) {
            content.onScrollGeometryChange(for: CGFloat.self) { geometry in
                -(geometry.contentOffset.y + geometry.contentInsets.top)
            } action: { _, pull in
                onChange(pull)
            }
        } else {
            content
        }
    }
}

// MARK: - Passive hint only. The gesture cannot make a device request or advance APS.

extension Home.RootView {
    @ViewBuilder var pullToRefreshIndicator: some View {
        if pullOffset > 4 {
            Label("Prüfstand · Kein manueller Takt", systemImage: "lock")
                .font(.caption)
                .foregroundStyle(.secondary)
                .opacity(min(pullOffset / HomeLayout.refreshTriggerDistance, 1))
                .frame(minHeight: HomeLayout.refreshIndicatorHeight)
                .frame(maxWidth: .infinity)
                .allowsHitTesting(false)
        }
    }

    func handlePullChange(_ offset: CGFloat) {
        pullOffset = offset
    }
}
