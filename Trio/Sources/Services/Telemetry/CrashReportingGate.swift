import Foundation

/// The isolated target has no Firebase initialization or sharing toggle. Preserve the existing
/// cleanup of pending crash-report transport files inside this app's own cache on launch.
enum CrashReportingGate {
    /// GoogleDataTransport's on-disk event store. Mirrors `GDTCORRootDirectory()`,
    /// which is `<container>/Library/Caches/google-sdks-events`.
    private static var transportStorageURL: URL? {
        FileManager.default
            .urls(for: .cachesDirectory, in: .userDomainMask)
            .first?
            .appendingPathComponent("google-sdks-events", isDirectory: true)
    }

    static func purgeQueuedTransportEvents() {
        guard let transportStorageURL,
              FileManager.default.fileExists(atPath: transportStorageURL.path)
        else {
            return
        }

        do {
            try FileManager.default.removeItem(at: transportStorageURL)
            debug(.telemetry, "Purged queued crash report events after opt-out")
        } catch {
            warning(.telemetry, "Failed to purge queued crash report events", error: error)
        }
    }
}
