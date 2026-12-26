import SwiftUI

enum AdaptPalette {
    static let ink = Color(red: 0.045, green: 0.13, blue: 0.18)
    static let mint = Color(red: 0.54, green: 0.94, blue: 0.79)
    static let adaptive = Color(uiColor: UIColor { traits in
        traits.userInterfaceStyle == .dark
            ? UIColor(red: 0.39, green: 0.90, blue: 0.75, alpha: 1)
            : UIColor(red: 0.01, green: 0.39, blue: 0.34, alpha: 1)
    })
    static let reference = Color(uiColor: UIColor { traits in
        traits.userInterfaceStyle == .dark
            ? UIColor(red: 0.66, green: 0.73, blue: 1.0, alpha: 1)
            : UIColor(red: 0.25, green: 0.32, blue: 0.7, alpha: 1)
    })
}

/// A compact, resolution-independent mark for the existing Trio tab and welcome screen.
struct AdaptMark: View {
    var body: some View {
        Canvas { context, size in
            let unit = min(size.width, size.height) / 40
            for i in 0 ..< 3 {
                let y = CGFloat(13 + i * 7) * unit
                var path = Path()
                path.move(to: CGPoint(x: 2 * unit, y: y))
                path.addCurve(
                    to: CGPoint(x: 38 * unit, y: y - 5 * unit),
                    control1: CGPoint(x: 21 * unit, y: y + 15 * unit),
                    control2: CGPoint(x: 17 * unit, y: y - 17 * unit)
                )
                let tone = i == 1 ? Color.white : AdaptPalette.mint.opacity(i == 0 ? 1 : 0.62)
                context.stroke(path, with: .color(tone), style: StrokeStyle(lineWidth: 3 * unit, lineCap: .round))
            }
        }
        .aspectRatio(1, contentMode: .fit)
        .accessibilityHidden(true)
    }
}

struct AdaptCard<Content: View>: View {
    @ViewBuilder let content: () -> Content

    var body: some View {
        VStack(alignment: .leading, spacing: 15, content: content)
            .padding(18)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(Color(uiColor: .secondarySystemGroupedBackground), in: RoundedRectangle(cornerRadius: 22))
    }
}

struct AdaptHeader: View {
    var body: some View {
        HStack(spacing: 14) {
            AdaptMark().frame(width: 46, height: 46)
            VStack(alignment: .leading, spacing: 3) {
                Text("TrioAdapt")
                    .font(.title2.bold())
                    .foregroundStyle(.white)
                Text("Prüfstand · Keine Insulinabgabe")
                    .font(.subheadline.weight(.medium))
                    .foregroundStyle(AdaptPalette.mint)
                    .fixedSize(horizontal: false, vertical: true)
            }
            Spacer(minLength: 0)
        }
        .padding(18)
        .background(AdaptPalette.ink, in: RoundedRectangle(cornerRadius: 22))
        .accessibilityElement(children: .combine)
    }
}

extension Onboarding {
    /// This build does not request treatment settings or require a device to start the synthetic replay.
    struct AdaptIntroduction: View {
        let manager: OnboardingManager
        @State private var acknowledged = false

        var body: some View {
            ScrollView {
                VStack(alignment: .leading, spacing: 25) {
                    AdaptMark().frame(width: 74, height: 74)
                    VStack(alignment: .leading, spacing: 8) {
                        Text("TrioAdapt").font(.largeTitle.bold())
                        Text("Experimenteller Prüfstand auf Basis von Trio 1.1.0")
                            .font(.title3.weight(.medium))
                            .foregroundStyle(AdaptPalette.mint)
                    }
                    Text("Was passiert, wenn sich der Insulinbedarf in wenigen Tagen ändert?")
                        .font(.title2.bold())
                    Label(
                        "Vergleiche virtuelle Verläufe direkt auf diesem iPhone. Es sind keine persönlichen Daten oder Geräte nötig.",
                        systemImage: "chart.xyaxis.line"
                    )
                    Label(
                        "Die App ist klinisch ungeprüft. Sie steuert keine Therapie und darf dafür nicht verwendet werden.",
                        systemImage: "exclamationmark.triangle"
                    )
                    Label(
                        "Geräte nur an einem isolierten Prüfstand ohne Menschen und ohne Insulin anschließen.",
                        systemImage: "lock.shield"
                    )
                    Divider().overlay(AdaptPalette.mint.opacity(0.35))
                    Toggle("Ich verwende TrioAdapt ausschließlich für technische Versuche.", isOn: $acknowledged)
                        .tint(AdaptPalette.mint)
                    Button {
                        manager.completeOnboarding()
                    } label: {
                        Label("Prüfstand öffnen", systemImage: "arrow.right")
                            .font(.headline)
                            .frame(maxWidth: .infinity)
                            .padding(.vertical, 9)
                    }
                    .buttonStyle(.borderedProminent)
                    .tint(AdaptPalette.mint)
                    .foregroundStyle(AdaptPalette.ink)
                    .disabled(!acknowledged)
                    .accessibilityIdentifier("trioadapt.enter")
                }
                .labelStyle(.titleAndIcon)
                .foregroundStyle(.white)
                .frame(maxWidth: 540, alignment: .leading)
                .padding(26)
                .padding(.vertical, 20)
            }
            .frame(maxWidth: .infinity)
            .background(AdaptPalette.ink.ignoresSafeArea())
        }
    }
}
