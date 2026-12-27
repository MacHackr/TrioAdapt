import SwiftUI

/// A shortcut into the ordinary controls. The prompt disappears on a manual edit.
struct AdaptGuidedReplay: View {
    @Binding var setup: TrioAdapt.ReplaySetup

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            Menu {
                ForEach(TrioAdapt.GuidedReplay.allCases, id: \.self) { example in
                    Button {
                        setup.open(example)
                    } label: {
                        if setup.guide == example {
                            Label(example.name, systemImage: "checkmark")
                        } else {
                            Text(example.name)
                        }
                    }
                }
            } label: {
                HStack(spacing: 10) {
                    Image(systemName: "book.pages").accessibilityHidden(true)
                    Text(setup.guide?.name ?? "Beispiel auswählen")
                        .font(.subheadline.weight(.semibold))
                        .multilineTextAlignment(.leading)
                        .fixedSize(horizontal: false, vertical: true)
                    Spacer(minLength: 0)
                    Image(systemName: "chevron.up.chevron.down").font(.caption).accessibilityHidden(true)
                }
                .frame(minHeight: 44)
                .contentShape(Rectangle())
            }
            .accessibilityIdentifier("trioadapt.examples")
            .accessibilityHint("Lädt einen virtuellen Einzelfall mit dem zugehörigen Vergleich.")
            if let example = setup.guide {
                Text(example.prompt)
                    .font(.subheadline)
                    .fixedSize(horizontal: false, vertical: true)
                Text("Gezielt ausgewählter Modellfall. Die Häufigkeit in der gesamten Studie lässt sich daraus nicht ablesen.")
                    .foregroundStyle(.secondary)
                    .font(.footnote)
                    .fixedSize(horizontal: false, vertical: true)
                Button("Hinweis ausblenden") { setup.dismiss() }
                    .font(.subheadline.weight(.medium))
                    .frame(minHeight: 44)
                    .accessibilityHint("Die Auswahl bleibt erhalten.")
            }
        }
        .padding(.horizontal, 16)
        .padding(.vertical, 4)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(AdaptPalette.adaptive.opacity(0.08), in: RoundedRectangle(cornerRadius: 16))
    }
}
