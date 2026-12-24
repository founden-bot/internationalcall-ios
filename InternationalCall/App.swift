import Intents
import SwiftUI

/// InternationalCall.co for iPhone and iPad. The calling itself is the website's dialer (the same one the site and the Android
/// app run), shown in one web view per tab; what only an app can do is native: buying calling credit through the App
/// Store (StoreBridge), picking a number from Contacts (ContactPicker), sharing, and opening our sign-in links
/// (universal links). ios/README.md says how the pieces fit and how the app is built and shipped.
@main
struct InternationalCallApp: App {
    @StateObject private var tabs = Tabs()

    var body: some Scene {
        WindowGroup {
            RootView()
                .environmentObject(tabs)
                .onOpenURL { tabs.open($0) }
                .onContinueUserActivity(NSUserActivityTypeBrowsingWeb) { activity in
                    if let url = activity.webpageURL { tabs.open(url) }
                }
                // The iPhone's calling app (DefaultCalling.swift): a phone number tapped anywhere arrives as a call to start.
                .onContinueUserActivity(String(describing: INStartCallIntent.self)) { activity in
                    if let number = DefaultCalling.number(in: activity) { tabs.openDialer(number) }
                }
                .task { await StoreBridge.shared.watchTransactions() }
                .task { await StoreBridge.shared.watchPurchaseIntents() }
                .onReceive(NotificationCenter.default.publisher(for: StoreBridge.purchaseIntent)) { _ in tabs.openCreditScreen() }
        }
    }
}

struct RootView: View {
    @EnvironmentObject private var tabs: Tabs

    var body: some View {
        TabView(selection: $tabs.selected) {
            WebTab(host: tabs.call)
                .tabItem { Label(String(localized: "Call"), systemImage: "phone.fill") }
                .tag(Tabs.Kind.call)
            WebTab(host: tabs.prices)
                .tabItem { Label(String(localized: "Prices"), systemImage: "globe") }
                .tag(Tabs.Kind.prices)
            WebTab(host: tabs.account)
                .tabItem { Label(String(localized: "Account"), systemImage: "person.crop.circle") }
                .tag(Tabs.Kind.account)
        }
    }
}

/// One tab's web view, kept alive by its WebHost so switching tabs never reloads a page or drops a call.
struct WebTab: UIViewRepresentable {
    let host: WebHost

    func makeUIView(context: Context) -> UIView { host.view() }
    func updateUIView(_ uiView: UIView, context: Context) {}
}

extension UIApplication {
    /// The view controller on top of the active window, to present a native sheet over the page.
    func topViewController() -> UIViewController? {
        let scenes = connectedScenes.compactMap { $0 as? UIWindowScene }
        let scene = scenes.first { $0.activationState == .foregroundActive } ?? scenes.first
        var top = scene?.windows.first { $0.isKeyWindow }?.rootViewController ?? scene?.windows.first?.rootViewController
        while let presented = top?.presentedViewController { top = presented }
        return top
    }
}
