// swift-corelibs-foundation lacks the localized String initializer used by Trio.
// Only the standalone Linux build imports this module.
import Foundation

extension String {
    public init(localized key: String, comment: String = "") {
        self = NSLocalizedString(key, comment: comment)
    }
}
