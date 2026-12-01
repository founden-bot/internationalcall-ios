import SwiftUI

/// InternationalCall.co for iPhone. The calling itself is the website's dialer (the same one the site and the Android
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

/// The three tabs, and where a link into the app (a sign-in link, a shared page) opens.
@MainActor
final class Tabs: ObservableObject {
    enum Kind: String, Hashable { case call, prices, account }

    @Published var selected: Kind
    // utm_source names the app as the visit's source on the site's own analytics, beside the Android app's.
    let call: WebHost
    let prices = WebHost(start: Site.url("/pricing", query: [("app", "ios")]))
    let account = WebHost(start: Site.url("/app", query: [("app", "ios")]))

    /// Launch arguments `-tab <call|prices|account>` and `-path </page?query>` open a given tab and Call-tab page: how the
    /// App Store screenshots are taken in the Simulator (ci/screenshots.sh). A normal launch has neither.
    init() {
        let args = ProcessInfo.processInfo.arguments
        func value(_ flag: String) -> String? {
            guard let i = args.firstIndex(of: flag), i + 1 < args.count else { return nil }
            return args[i + 1]
        }
        var start = Site.url("/", query: [("app", "ios"), ("utm_source", "ios-app")])
        if let path = value("-path"), var components = URLComponents(string: "https://\(Site.host)\(path)") {
            components.queryItems = (components.queryItems ?? []) + [URLQueryItem(name: "app", value: "ios")]
            start = components.url ?? start
        }
        call = WebHost(start: start)
        selected = value("-tab").flatMap(Kind.init(rawValue:)) ?? .call
    }

    func host(_ kind: Kind) -> WebHost {
        switch kind {
        case .call: return call
        case .prices: return prices
        case .account: return account
        }
    }

    /// The Account tab's credit screen (/app?credit=add): a pack chosen on the App Store is bought there.
    func openCreditScreen() {
        selected = .account
        account.load(Site.url("/app", query: [("app", "ios"), ("credit", "add")]))
    }

    func open(_ url: URL) {
        guard Site.isOurs(url) else { return }
        let path = url.path
        let kind: Kind
        if path.hasPrefix("/app") { kind = .account } else if path.hasPrefix("/pricing") { kind = .prices } else { kind = .call }
        selected = kind
        host(kind).load(url)
    }
}

enum Site {
    static let host = "internationalcall.co"

    static func isOurHost(_ host: String?) -> Bool {
        guard let host = host?.lowercased() else { return false }
        return host == Site.host || host == "www." + Site.host
    }

    static func isOurs(_ url: URL?) -> Bool {
        guard let url, let scheme = url.scheme?.lowercased(), scheme == "https" || scheme == "http" else { return false }
        return isOurHost(url.host)
    }

    static func url(_ path: String, query: [(String, String)]) -> URL {
        var components = URLComponents()
        components.scheme = "https"
        components.host = host
        components.path = path
        components.queryItems = query.map { URLQueryItem(name: $0.0, value: $0.1) }
        return components.url!
    }
}

extension Bundle {
    var appVersion: String { infoDictionary?["CFBundleShortVersionString"] as? String ?? "1.0" }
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
