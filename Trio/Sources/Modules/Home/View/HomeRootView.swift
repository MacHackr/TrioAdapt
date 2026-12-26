import CoreData
import SpriteKit
import SwiftDate
import SwiftUI
import Swinject

extension Home {
    struct RootView: BaseView {
        let resolver: Resolver

        @Environment(\.managedObjectContext) var moc
        @Environment(\.colorScheme) var colorScheme
        @Environment(AppState.self) var appState

        @State var state = StateModel()

        @State var settingsPath = NavigationPath()
        @State var settingsSearchHighlight = SettingsSearchHighlight()
        @State var isStatusPopupPresented = false
        @State var showCancelAlert = false
        @State var showCancelConfirmDialog = false
        @State var isConfirmStopOverrideShown = false
        @State var isConfirmStopOverridePresented = false
        @State var isConfirmStopTempTargetShown = false
        @State var isMenuPresented = false
        @State var showTreatments = false
        @State var selectedTab: Int = 4
        private static let benchTab = 4
        @State var showPumpSelection: Bool = false
        @State var showCGMSelection: Bool = false
        @State var pendingPump: PumpCatalogEntry?
        @State var pendingCGM: CGMCatalogEntry?
        @State var showSnoozeSheet: Bool = false
        @State var showManualGlucose: Bool = false
        @State var showReleaseNotes: Bool = false
        @ObservedObject var releaseNotesService = ReleaseNotesService.shared
        // Pull-down-to-force-loop (see HomeRootView+Refresh.swift)
        @State var pullOffset: CGFloat = 0
        @State var isRefreshArmed = false
        @State var isForcingLoop = false
        @State var notificationsDisabled = false
        /// Date under the finger while the chart is scrubbed, else nil. Owned here because the
        /// readout lives in the meal slot, outside the chart.
        @State var chartSelection: Date? = nil
        /// Last scrub position that resolved to a reading / a determination. The readout renders
        /// from these, so holes decay instead of flickering the slot (see `updateChartReadout`).
        /// They outlive the readout itself — it needs values to fade out with.
        @State var chartReadoutDate: Date? = nil
        @State var chartReadoutDeterminationDate: Date? = nil
        /// Whether the readout owns the meal slot. The one thing the fade is keyed on.
        @State var isChartReadoutVisible = false

        @FetchRequest(fetchRequest: OverrideStored.fetch(
            NSPredicate.lastActiveOverride,
            ascending: false,
            fetchLimit: 1
        )) var latestOverride: FetchedResults<OverrideStored>

        @FetchRequest(fetchRequest: TempTargetStored.fetch(
            NSPredicate.lastActiveTempTarget,
            ascending: false,
            fetchLimit: 1
        )) var latestTempTarget: FetchedResults<TempTargetStored>

        var historySFSymbol: String {
            if #available(iOS 17.0, *) {
                return "book.pages"
            } else {
                return "book"
            }
        }

        @ViewBuilder func mainChart(geo: GeometryProxy) -> some View {
            // the chart is the only flexible zone: it takes what the fixed slots leave over
            let chartHeight = max(
                geo.size.height - HomeLayout.headerHeight - HomeLayout.mealSlotHeight - HomeLayout.bottomZoneHeight,
                HomeLayout.chartMinHeight
            )
            ZStack {
                MainChartView(
                    geo: geo,
                    chartHeight: chartHeight,
                    units: state.units,
                    highGlucose: state.highGlucose,
                    lowGlucose: state.lowGlucose,
                    currentGlucoseTarget: state.currentGlucoseTarget,
                    glucoseColorScheme: state.glucoseColorScheme,
                    displayXgridLines: state.displayXgridLines,
                    displayYgridLines: state.displayYgridLines,
                    thresholdLines: state.thresholdLines,
                    state: state,
                    selection: $chartSelection
                )
            }
            // enforce the zone budget; panes flex within it
            .frame(height: chartHeight)
            .overlay(alignment: .bottomTrailing) {
                chartInfoButton
                    .offset(x: 0, y: -18)
            }
            .overlay(alignment: .topLeading) {
                if let profileName = state.activeTherapyProfileName {
                    HStack(spacing: 3) {
                        Image(systemName: "person.crop.circle")
                            .font(.system(size: 11, weight: .semibold))
                        Text(profileName)
                            .font(.system(size: 13, weight: .semibold))
                            .fontDesign(.rounded)
                            .lineLimit(1)
                    }
                    .foregroundStyle(.secondary)
                    .padding(.horizontal, 8)
                    .padding(.vertical, 3)
                    .glassMaterialFill(Capsule())
                    .frame(height: chartHeight * 0.10)
                    .padding(.leading, 16)
                    .accessibilityElement(children: .ignore)
                    .accessibilityLabel(Text("Active profile \(profileName)"))
                }
            }
            .overlay(alignment: .topTrailing) {
                // borderless capsule (not a control); centered in the basal
                // pane band so it clears the y-axis labels on every device size
                if let basal = currentBasalReadout {
                    HStack(spacing: 3) {
                        if basal.isManual {
                            Image(systemName: "hand.raised.fill")
                                .font(.system(size: 11, weight: .semibold))
                        }
                        Text(basal.label)
                            .font(.system(size: 14, weight: .semibold))
                            .fontDesign(.rounded)
                    }
                    .foregroundStyle(basal.isManual ? Color.loopManualTemp : Color.insulin)
                    .padding(.horizontal, 8)
                    .padding(.vertical, 3)
                    .glassMaterialFill(Capsule())
                    .frame(height: chartHeight * 0.10)
                    .padding(.trailing, 16)
                    .accessibilityElement(children: .ignore)
                    .accessibilityLabel(Text(basal.accessibilityLabel))
                }
            }
        }

        /// Rate pill: what the pump delivers, and whether the temp is the user's own.
        private var currentBasalReadout: (label: String, accessibilityLabel: String, isManual: Bool)? {
            switch state.activeBasalDelivery {
            case .none:
                return nil
            case .suspended:
                let label = String(localized: "Suspended", comment: "Basal delivery suspended on the pump")
                return (label, label, false)
            case let .temp(rate):
                let manual = state.manualTempBasal
                let label = basalRateLabel(rate)
                let spoken = manual
                    ? String(
                        localized: "Manual basal \(basalRateAccessibilityLabel(rate))",
                        comment: "Accessibility: manual temp basal rate the user set on the pump"
                    )
                    : basalRateAccessibilityLabel(rate)
                return (label, spoken, manual)
            case let .scheduled(rate):
                return (basalRateLabel(rate), basalRateAccessibilityLabel(rate), false)
            }
        }

        private func basalRateLabel(_ rate: Decimal) -> String {
            rate.formatted(.insulin) + String(localized: " U/hr", comment: "Unit per hour with space")
        }

        private func basalRateAccessibilityLabel(_ rate: Decimal) -> String {
            rate.formatted(.insulin) + " " + UnitSpelling.spoken("U/hr")
        }

        @ViewBuilder private var chartInfoButton: some View {
            Button {
                state.isLegendPresented.toggle()
            } label: {
                // styled to match the alarm bell pill in the meal row
                Image(systemName: "info")
                    .font(.callout)
                    .fontWeight(.semibold)
                    .foregroundStyle(.primary)
                    .frame(width: 32, height: 32)
                    .overlay(
                        Circle()
                            .stroke(Color.primary.opacity(0.4), lineWidth: 2)
                    )
                    .accessibilityLabel(Text("Chart legend"))
            }
            .buttonStyle(.plain)
            .contentShape(Circle())
            .padding(.bottom, 6)
            // same trailing inset as the alarm bell in the meal row
            .padding(.trailing, 16)
        }

        @ViewBuilder func mainViewElements(_ geo: GeometryProxy) -> some View {
            // viewport-sized content: rubber-bands for the pull-down, never scrolls
            ScrollView(.vertical, showsIndicators: false) {
                dashboardContent(geo)
                    .padding(.top, isForcingLoop ? HomeLayout.refreshIndicatorHeight : 0)
                    .animation(.easeInOut(duration: 0.25), value: isForcingLoop)
                    .background(
                        GeometryReader { g in
                            Color.clear.preference(
                                key: HomePullOffsetKey.self,
                                value: g.frame(in: .named("homeScroll")).minY
                            )
                        }
                    )
            }
            .coordinateSpace(name: "homeScroll")
            .scrollBounceBehavior(.always, axes: [.vertical])
            .modifier(HomePullOffsetReader(onChange: handlePullChange))
            .onPreferenceChange(HomePullOffsetKey.self) { handlePullChange($0) }
            .overlay(alignment: .top) { pullToRefreshIndicator }
            // safe-area anchor: the tab bar can never cover the bottom controls
            .safeAreaInset(edge: .bottom, spacing: 0) {
                bottomControls()
            }
            .background(appState.trioBackgroundColor(for: colorScheme))
            .onReceive(
                resolver.resolve(AlertPermissionsChecker.self)!.$notificationsDisabled,
                perform: {
                    if notificationsDisabled != $0 {
                        notificationsDisabled = $0
                        if notificationsDisabled {
                            debug(.alerts, "Notifications are disabled in iOS settings")
                        }
                    }
                }
            )
        }

        @ViewBuilder private func dashboardContent(_ geo: GeometryProxy) -> some View {
            VStack(spacing: 0) {
                ZStack {
                    if let apsManager = state.apsManager, let bluetoothManager = apsManager.bluetoothManager,
                       bluetoothManager.bluetoothAuthorization != .authorized
                    {
                        BluetoothRequiredView()
                    } else {
                        HStack(alignment: .center, spacing: 0) {
                            pumpView
                                .frame(maxWidth: .infinity, alignment: .leading)

                            glucoseView
                                .frame(width: 130)

                            rightHeaderPanel()
                                .frame(maxWidth: .infinity, alignment: .trailing)
                        }
                        .padding(.horizontal, 20)
                    }
                }
                // fixed slot: header state changes never reflow the zones below
                .frame(height: HomeLayout.headerHeight)

                mealPanel()
                    .frame(height: HomeLayout.mealSlotHeight)
                    // Fades the readout in and out. Keyed on visibility, not on the date: a
                    // scrub step leaves the flag alone, so only the swap animates and the
                    // values inside keep updating unanimated.
                    .animation(ChartSelectionLookup.readoutFade, value: isChartReadoutVisible)
                    .task(id: chartSelection) { await updateChartReadout() }

                mainChart(geo: geo)
            }
            .frame(maxWidth: .infinity)
        }

        @ViewBuilder func mainView() -> some View {
            GeometryReader { geo in
                mainViewElements(geo)
                    // fixed zones bust beyond XXL; cap dashboard type size
                    .dynamicTypeSize(...DynamicTypeSize.xxLarge)
            }
            // no inline text input here; a stale keyboard inset must never shrink the zone budget
            .ignoresSafeArea(.keyboard, edges: .bottom)
            .onAppear {
                configureView()
            }
            .task {
                await releaseNotesService.load()
            }
            .navigationTitle("Home")
            .navigationBarHidden(true)
            .blur(radius: state.isLoopStatusPresented ? 3 : 0)
            .sheet(isPresented: $state.isLoopStatusPresented) {
                LoopStatusView(state: state)
            }
            .sheet(isPresented: $state.isLegendPresented) {
                ChartLegendView(state: state)
            }
            .sheet(isPresented: $showSnoozeSheet) {
                SnoozeAlertsSheetView(resolver: resolver, isPresented: $showSnoozeSheet)
            }
            .sheet(isPresented: $showReleaseNotes) {
                if let notes = releaseNotesService.notes {
                    ReleaseNotesSheetView(notes: notes) {
                        releaseNotesService.acknowledge()
                    }
                }
            }
            .sheet(isPresented: $showManualGlucose) {
                ManualGlucoseEntryView(units: state.units, isPresented: $showManualGlucose) { amount in
                    state.addManualGlucose(amount)
                }
            }
            // DEVICE SELECTION (pump + CGM)
            .devicePickers(
                showPumpSelection: $showPumpSelection,
                showCGMSelection: $showCGMSelection,
                pendingPump: $pendingPump,
                pendingCGM: $pendingCGM,
                state: state
            )
            .sheet(isPresented: $state.shouldDisplayPumpSetupSheet) {
                if let pumpManager = state.provider.apsManager.pumpManager {
                    PumpConfig.PumpSettingsView(
                        pumpManager: pumpManager,
                        bluetoothManager: state.provider.apsManager.bluetoothManager!,
                        completionDelegate: state,
                        setupDelegate: state
                    )
                } else if let pumpEntry = state.setupPumpEntry {
                    PumpConfig.PumpSetupView(
                        pumpEntry: pumpEntry,
                        pumpInitialSettings: state.pumpInitialSettings,
                        bluetoothManager: state.provider.apsManager.bluetoothManager!,
                        completionDelegate: state,
                        setupDelegate: state
                    )
                }
            }
            // CGM RELATED
            .sheet(isPresented: $state.shouldDisplayCGMSetupSheet) {
                switch state.cgmCurrent.type {
                case .nightscout,
                     .none,
                     .simulator,
                     .xdrip:
                    CGMSettings.CustomCGMOptionsView(
                        resolver: self.resolver,
                        state: state.cgmStateModel,
                        cgmCurrent: state.cgmCurrent,
                        deleteCGM: state.deleteCGM
                    )
                    .environment(settingsSearchHighlight)
                case .plugin:
                    if let fetchGlucoseManager = state.fetchGlucoseManager,
                       let cgmManager = fetchGlucoseManager.cgmManager,
                       state.cgmCurrent.type == fetchGlucoseManager.cgmGlucoseSourceType,
                       state.cgmCurrent.id == fetchGlucoseManager.cgmGlucosePluginId
                    {
                        CGMSettings.CGMSettingsView(
                            cgmManager: cgmManager,
                            bluetoothManager: state.provider.apsManager.bluetoothManager!,
                            unit: state.settingsManager.settings.units,
                            completionDelegate: state
                        )
                    } else {
                        CGMSettings.CGMSetupView(
                            CGMType: state.cgmCurrent,
                            bluetoothManager: state.provider.apsManager.bluetoothManager!,
                            unit: state.settingsManager.settings.units,
                            completionDelegate: state,
                            setupDelegate: state,
                            pluginCGMManager: self.state.pluginCGMManager
                        )
                    }
                }
            }
        }

        /// The engineering build uses the former treatment slot as its entry point.
        /// History, home, adjustments and the existing device settings keep their own stacks.
        var body: some View {
            TabView(selection: $selectedTab) {
                NavigationStack { mainView() }
                    .tabItem { Label("Main", systemImage: "chart.xyaxis.line") }.tag(0)

                NavigationStack { History.RootView(resolver: resolver) }
                    .tabItem { Label("History", systemImage: historySFSymbol) }.tag(1)

                NavigationStack { TrioAdaptDashboard(resolver: resolver) }
                    .tabItem { Label("Prüfstand", systemImage: "waveform.path.ecg.rectangle") }
                    .tag(Self.benchTab)

                NavigationStack { Adjustments.RootView(resolver: resolver) }
                    .tabItem { Label("Adjustments", systemImage: "slider.horizontal.2.gobackward") }.tag(2)

                NavigationStack(path: $settingsPath) {
                    Settings.RootView(resolver: resolver)
                }
                .environment(settingsSearchHighlight)
                .tabItem { Label("Settings", systemImage: "gear") }.tag(3)
            }
            .tint(Color.tabBar)
            .safeAreaInset(edge: .top, spacing: 0) {
                if selectedTab != Self.benchTab {
                    Button { selectedTab = Self.benchTab } label: {
                        Label("TrioAdapt · Prüfstand · Keine Insulinabgabe", systemImage: "lock.shield")
                            .font(.footnote.weight(.semibold))
                            .foregroundStyle(AdaptPalette.mint)
                            .padding(.horizontal)
                            .frame(maxWidth: .infinity, minHeight: 44)
                            .background(AdaptPalette.ink)
                    }
                    .accessibilityHint("Zum Prüfstand zurückkehren")
                }
            }
            .onChange(of: selectedTab) {
                if selectedTab != 3, !settingsPath.isEmpty { settingsPath = NavigationPath() }
            }
        }
    }
}
