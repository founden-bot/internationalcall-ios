import AppKit
import SwiftUI

/// InternationalCall.co for Mac. As on the iPhone, the calling itself is the website's dialer in one web view per tab
/// (Tabs.swift, shared with the iPhone app); what only a Mac app can do is native here: buying calling credit through
/// the App Store (StoreBridge.swift, shared), phone links clicked in Mail, Contacts or a browser opening in our dialer
/// (the tel: scheme in Info.plist), "Call with InternationalCall" on a number selected in any app (NSServices), the
/// menus and their shortcuts, and a question before a live call is ended by quitting. README.md says how it is built.
/// DIRECT is the edition people download outside the App Store: no App Store purchases and no page bridge in it, so our
/// pages treat it as Safari on a Mac and credit is paid for on our own checkout.
@main
struct InternationalCallMacApp: App {
    @NSApplicationDelegateAdaptor(AppDelegate.self) private var delegate
    @StateObject private var tabs = Tabs.shared

    var body: some Scene {
        Window("InternationalCall", id: "main") {
            RootView()
                .environmentObject(tabs)
                .frame(minWidth: 420, idealWidth: 860, minHeight: 560, idealHeight: 800)
                .onOpenURL { AppDelegate.openWhenFree($0) }
                .onContinueUserActivity(NSUserActivityTypeBrowsingWeb) { activity in
                    if let url = activity.webpageURL { AppDelegate.openWhenFree(url) }
                }
                #if !DIRECT
                .task { await StoreBridge.shared.watchTransactions() }
                .task { await StoreBridge.shared.watchPurchaseIntents() }
                .onReceive(NotificationCenter.default.publisher(for: StoreBridge.purchaseIntent)) { _ in tabs.openCreditScreen() }
                #endif
        }
        .defaultSize(width: 860, height: 800)
        .windowToolbarStyle(.unified)
        .commands {
            #if DIRECT
            CommandGroup(replacing: .newItem) {
                Button(String(localized: "Open Copied Sign-In Link")) { AppDelegate.openCopiedLink() }
                    .keyboardShortcut("l", modifiers: [.command, .shift])
            }
            #else
            CommandGroup(replacing: .newItem) {}
            #endif
            CommandGroup(before: .toolbar) {
                ForEach(Array(Tabs.Kind.allCases.enumerated()), id: \.element) { index, kind in
                    Button(kind.title) { tabs.selected = kind }
                        .keyboardShortcut(KeyEquivalent(Character(String(index + 1))), modifiers: .command)
                }
                Divider()
                Button(String(localized: "Back")) { tabs.host(tabs.selected).goBack() }
                    .keyboardShortcut("[", modifiers: .command)
                Button(String(localized: "Reload")) { AppDelegate.reloadWhenFree() }
                    .keyboardShortcut("r", modifiers: .command)
                Divider()
                Button(String(localized: "Actual Size")) { tabs.host(tabs.selected).zoom(by: nil) }
                    .keyboardShortcut("0", modifiers: .command)
                Button(String(localized: "Zoom In")) { tabs.host(tabs.selected).zoom(by: 1.15) }
                    .keyboardShortcut("+", modifiers: .command)
                Button(String(localized: "Zoom Out")) { tabs.host(tabs.selected).zoom(by: 1 / 1.15) }
                    .keyboardShortcut("-", modifiers: .command)
                Divider()
            }
            CommandGroup(replacing: .help) {
                Button(String(localized: "InternationalCall Help")) { tabs.open(Site.url("/support", query: Tabs.appQuery)) }
            }
        }
    }
}

extension Tabs {
    static let shared = Tabs()
}

extension Tabs.Kind {
    var title: String {
        switch self {
        case .call: return String(localized: "Call")
        case .prices: return String(localized: "Prices")
        case .account: return String(localized: "Account")
        }
    }

    var symbol: String {
        switch self {
        case .call: return "phone.fill"
        case .prices: return "globe"
        case .account: return "person.crop.circle"
        }
    }
}

/// The window: the chosen tab's page, and the tabs, Back and Reload in its toolbar.
struct RootView: View {
    @EnvironmentObject private var tabs: Tabs

    var body: some View {
        TabPages(tabs: tabs, selected: tabs.selected)
            .ignoresSafeArea(.container, edges: .bottom)
            .toolbar {
                ToolbarItem(placement: .navigation) { BackButton(host: tabs.host(tabs.selected)) }
                ToolbarItem(placement: .principal) {
                    Picker("", selection: $tabs.selected) {
                        ForEach(Tabs.Kind.allCases, id: \.self) { kind in
                            Label(kind.title, systemImage: kind.symbol).labelStyle(.titleAndIcon).tag(kind)
                        }
                    }
                    .pickerStyle(.segmented)
                    .labelsHidden()
                }
                ToolbarItem(placement: .primaryAction) {
                    Button { AppDelegate.reloadWhenFree() } label: { Label(String(localized: "Reload"), systemImage: "arrow.clockwise") }
                        .help(String(localized: "Reload"))
                }
            }
    }
}

private struct BackButton: View {
    @ObservedObject var host: WebHost

    var body: some View {
        Button { host.goBack() } label: { Label(String(localized: "Back"), systemImage: "chevron.left") }
            .disabled(!host.canGoBack)
            .help(String(localized: "Back"))
    }
}

/// The three tabs' web views in one place, each kept alive while another is in front: switching tabs never reloads a
/// page or drops a call. A tab's page is first opened when the tab is first chosen.
private struct TabPages: NSViewRepresentable {
    let tabs: Tabs
    let selected: Tabs.Kind

    func makeNSView(context: Context) -> NSView {
        let view = NSView()
        show(in: view)
        return view
    }

    func updateNSView(_ view: NSView, context: Context) { show(in: view) }

    private func show(in view: NSView) {
        let front = tabs.host(selected).view()
        if front.superview !== view {
            front.frame = view.bounds
            front.autoresizingMask = [.width, .height]
            view.addSubview(front)
        }
        for page in view.subviews { page.isHidden = page !== front }
    }
}

@MainActor
final class AppDelegate: NSObject, NSApplicationDelegate {
    func applicationDidFinishLaunching(_ notification: Notification) {
        NSWindow.allowsAutomaticWindowTabbing = false
        NSApp.servicesProvider = self
        #if SELFTEST
        SelfTest.run()
        #endif
    }

    /// One window: closing it quits, as System Settings does (and asks first while a call is live, below).
    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { true }

    func applicationShouldTerminate(_ sender: NSApplication) -> NSApplication.TerminateReply {
        guard LiveCall.shared.isLive else { return .terminateNow }
        let alert = NSAlert()
        alert.messageText = String(localized: "End the call?")
        alert.informativeText = String(localized: "A call is in progress. Quitting ends it.")
        alert.addButton(withTitle: String(localized: "Keep talking"))
        alert.addButton(withTitle: String(localized: "End call and quit"))
        if alert.runModal() == .alertSecondButtonReturn { return .terminateNow }
        // Closed with its red button: the call goes on, so the window it is shown in comes back.
        Tabs.shared.call.window?.makeKeyAndOrderFront(nil)
        return .terminateCancel
    }

    /// Services > Call with InternationalCall, on a number selected in any app (NSServices in Info.plist).
    @objc func callSelectedNumber(_ pasteboard: NSPasteboard, userData: String, error: AutoreleasingUnsafeMutablePointer<NSString>) {
        guard let text = pasteboard.string(forType: .string)?.trimmingCharacters(in: .whitespacesAndNewlines),
              text.count <= 40, text.filter(\.isNumber).count >= 3 else {
            error.pointee = String(localized: "The selected text holds no phone number.") as NSString
            return
        }
        NSApp.activate(ignoringOtherApps: true)
        Self.whenFree { Tabs.shared.openDialer(text) }
    }

    /// A link into the app. Loading it would end a call on the page it opens over, so while one is live it waits for the person.
    static func openWhenFree(_ url: URL) { whenFree { Tabs.shared.open(url) } }

    #if DIRECT
    /// Our emailed sign-in links open in the person's browser: only the App Store edition may claim them (associated
    /// domains). File > Open Copied Sign-In Link opens one here instead, so the app itself is signed in.
    static func openCopiedLink() {
        let copied = NSPasteboard.general.string(forType: .string)?.trimmingCharacters(in: .whitespacesAndNewlines) ?? ""
        if let url = URL(string: copied), Site.isOurs(url) { return openWhenFree(url) }
        let alert = NSAlert()
        alert.messageText = String(localized: "No InternationalCall.co link is copied")
        alert.informativeText = String(localized: "In your email, copy the address of the sign-in button, then try again.")
        alert.runModal()
    }
    #endif

    static func reloadWhenFree() { whenFree { Tabs.shared.host(Tabs.shared.selected).reload() } }

    private static func whenFree(_ action: () -> Void) {
        guard LiveCall.shared.isLive else { return action() }
        let alert = NSAlert()
        alert.messageText = String(localized: "A call is in progress")
        alert.informativeText = String(localized: "Hang up first, then try again.")
        alert.runModal()
    }
}

/// Keeps the Mac awake while a call is live, so nobody loses their place on hold because it went to sleep. A page
/// holds the microphone exactly while a call is live (WKWebView.microphoneCaptureState), as on the iPhone.
@MainActor
final class LiveCall {
    static let shared = LiveCall()

    private var capturing = Set<ObjectIdentifier>()
    private var awake: NSObjectProtocol?

    var isLive: Bool { !capturing.isEmpty }

    func microphone(_ capturingNow: Bool, in page: AnyObject) {
        if capturingNow { capturing.insert(ObjectIdentifier(page)) } else { capturing.remove(ObjectIdentifier(page)) }
        if isLive, awake == nil {
            awake = ProcessInfo.processInfo.beginActivity(options: [.userInitiated, .idleSystemSleepDisabled], reason: "A phone call is in progress")
        } else if !isLive, let token = awake {
            ProcessInfo.processInfo.endActivity(token)
            awake = nil
        }
    }
}
