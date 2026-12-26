import SwiftUI

/// Keep the existing settings route and make the visual distinction permanent in this branch.
struct IconSelection: View {
    @EnvironmentObject var model: Icons

    var body: some View {
        ScrollView {
            VStack(spacing: 16) {
                IconImage(icon: model.appIcon)
                    .frame(width: 156, height: 156)
                Text("TrioAdapt")
                    .font(.largeTitle.bold())
                Label("Experimenteller Prüfstand", systemImage: "lock.shield")
                    .font(.headline)
                Text("Das Symbol bleibt fest, damit die Prüfversion auf dem iPhone erkennbar ist.")
                Text("Keine Insulinabgabe. Nicht für die Therapie verwenden.")
                    .foregroundStyle(.secondary)
            }
            .padding(24)
            .multilineTextAlignment(.center)
            .frame(maxWidth: 480)
        }
    }
}

struct IconSelectionRootView_Previews: PreviewProvider {
    static var previews: some View {
        IconSelection()
            .environmentObject(Icons())
    }
}
