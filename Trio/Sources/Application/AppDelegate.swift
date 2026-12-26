import SwiftUI
import UIKit
import UserNotifications

class AppDelegate: NSObject, UIApplicationDelegate, ObservableObject, UNUserNotificationCenterDelegate {
    /// Assigned by `TrioApp.loadServices()` once the Core Data stack is up.
    /// Resolving `TelemetryClient` constructs the APS/device graph, whose first
    /// pump/CGM save crashes if the persistent stores are not loaded yet — so
    /// this delegate never resolves it, and pre-init foreground transitions no-op.
    var telemetry: TelemetryClient?

    func application(
        _: UIApplication,
        didFinishLaunchingWithOptions _: [UIApplication.LaunchOptionsKey: Any]?
    ) -> Bool {
        // Default to `true` if the key doesn't exist — Trio is opt-out, not opt-in.
        // Read before touching Firebase: an explicit opt-out means we never
        // configure it, so no component can queue or upload anything.
        let crashReportingEnabled: Bool = PropertyPersistentFlags.shared.crashlyticsSharingEnabled ?? true
        CrashReportingGate.configureAtLaunch(enabled: crashReportingEnabled)

        return true
    }

    /// Foreground-transition entry point for telemetry cadence. Re-evaluates
    /// the overdue window every time the user brings Trio to the foreground,
    /// since `scheduleRecurring`'s GCD timer doesn't fire while suspended.
    /// No-op if a send already landed within the last 24h.
    func applicationWillEnterForeground(_: UIApplication) {
        telemetry?.checkAndSendIfOverdue(reason: .foreground)
    }

    func application(
        _: UIApplication,
        didReceiveRemoteNotification _: [AnyHashable: Any],
        fetchCompletionHandler completionHandler: @escaping (UIBackgroundFetchResult) -> Void
    ) {
        // This isolated app must never process a remote treatment command.
        completionHandler(.noData)
    }
}
