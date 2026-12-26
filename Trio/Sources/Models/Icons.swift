import SwiftUI

/// The experimental target has a single, distinct identity in Settings and on the Home Screen.
enum Icon_: String, Identifiable {
    case trioAdapt
    static let primary = Icon_.trioAdapt
    var id: String { rawValue }
    var image: Image { Image("app_icon_images/\(rawValue)") }
}

@MainActor final class Icons: ObservableObject {
    let appIcon = Icon_.primary
}
