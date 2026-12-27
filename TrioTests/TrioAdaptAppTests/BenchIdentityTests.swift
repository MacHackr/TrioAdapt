import Foundation
import HealthKit
import Swinject
import Testing
import UIKit
@testable import Trio

/// Verify the installed test host, including localization and the main asset catalog.
@MainActor @Suite("TrioAdapt · iPhone application identity")
struct BenchIdentityTests {
    @Test("The host resolves an inert Health service even for existing callbacks")
    func localHealth() async throws {
        let container = Container()
        ServiceAssembly().assemble(container: container)
        let service = try #require(container.resolve(HealthKitManager.self) as? BenchHealthService)
        #expect(!service.hasGrantedFullWritePermissions)
        #expect(!service.hasGlucoseWritePermission())
        let sample = try #require(HKObjectType.quantityType(forIdentifier: .bloodGlucose))
        #expect(!service.checkWriteToHealthPermissions(objectTypeToHealthStore: sample))
        let granted = try await service.requestPermission()
        #expect(!granted)
    }

    @Test("The development bundle does not use the treatment app identity")
    func installed() throws {
        let host = Bundle.main
        let identifier = try #require(host.bundleIdentifier)
        #expect(identifier.hasSuffix(".trioadapt.bench"))
        #expect(host.object(forInfoDictionaryKey: "AppGroupID") as? String == "group." + identifier)
        for key in ["CFBundleName", "CFBundleDisplayName"] {
            #expect(host.object(forInfoDictionaryKey: key) as? String == "TrioAdapt")
        }
        let modes = try #require(host.infoDictionary?["UIBackgroundModes"] as? [String])
        #expect(!modes.contains("remote-notification"))
        #expect(modes.contains("bluetooth-central"))
        let urls = try #require(host.infoDictionary?["CFBundleURLTypes"] as? [[String: Any]])
        #expect(urls.compactMap { $0["CFBundleURLSchemes"] as? [String] } == [["TrioAdaptBench"]])
        let icons = try #require(host.infoDictionary?["CFBundleIcons"] as? [String: Any])
        let primary = try #require(icons["CFBundlePrimaryIcon"] as? [String: Any])
        #expect(primary["CFBundleIconName"] as? String == Icon_.primary.rawValue)
        #expect(UIImage(named: "app_icon_images/trioAdapt", in: host, compatibleWith: nil) != nil)
    }
}
