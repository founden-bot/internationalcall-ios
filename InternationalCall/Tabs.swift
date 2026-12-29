import SwiftUI

/// The three tabs, and where a link into the app (a sign-in link, a shared page) opens.
@MainActor
final class Tabs: ObservableObject {
    enum Kind: String, Hashable, CaseIterable { case call, prices, account }

    @Published var selected: Kind
    let call: WebHost
    let prices = WebHost(start: Site.url("/pricing", query: Tabs.appQuery))
    let account = WebHost(start: Site.url("/app", query: Tabs.appQuery))

    /// Says to our pages that a store app opened them. The Mac download (DIRECT, Mac/MacApp.swift) is not one: it takes
    /// payment on our own checkout, as the website does.
    #if DIRECT
    static let appQuery: [(String, String)] = []
    #else
    static let appQuery = [("app", "ios")]
    #endif

    /// Names the app as the visit's source (utm_source) on the site's own analytics, beside the Android app's: the iPad
    /// apart from the iPhone, since it is a store section of its own.
    #if DIRECT
    /// The site its disk image came from (ICSource, written into each site's copy by ship-mac-direct.sh).
    private static let source = Bundle.main.infoDictionary?["ICSource"] as? String ?? "mac-download"
    #elseif os(macOS)
    private static let source = "mac-app"
    #else
    private static let source = UIDevice.current.userInterfaceIdiom == .pad ? "ipad-app" : "ios-app"
    #endif

    /// Launch arguments `-tab <call|prices|account>` and `-path </page?query>` open a given tab and Call-tab page: how the
    /// App Store screenshots are taken in the Simulator (ci/screenshots.sh). A normal launch has neither.
    init() {
        let args = ProcessInfo.processInfo.arguments
        func value(_ flag: String) -> String? {
            guard let i = args.firstIndex(of: flag), i + 1 < args.count else { return nil }
            return args[i + 1]
        }
        var start = Site.url("/", query: Self.appQuery + [("utm_source", Self.source)])
        if let path = value("-path"), var components = URLComponents(string: "https://\(Site.host)\(path)") {
            components.queryItems = (components.queryItems ?? []) + Self.appQuery.map { URLQueryItem(name: $0.0, value: $0.1) }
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
        account.load(Site.url("/app", query: Self.appQuery + [("credit", "add")]))
    }

    /// The Call tab's dialer with a number filled in, as it was written where it came from: the page reads it
    /// (lib/calling/dial-start.ts on the site) and shows its price; nothing is called until the person presses Call.
    func openDialer(_ number: String) {
        guard !number.isEmpty else { return }
        selected = .call
        #if os(iOS)
        // A call is live in the dialer: loading the number there would hang it up. The person sees their call instead.
        if LiveCall.shared.isLive { return }
        #endif
        call.load(Site.url("/", query: Self.appQuery + [("utm_source", Self.source), ("tel", number)]))
    }

    func open(_ url: URL) {
        // A phone link from another app (the Mac app is a choice for them, Mac/Info.plist) goes into our dialer.
        if url.scheme?.lowercased() == "tel" { return openDialer(String(url.absoluteString.dropFirst(4)).removingPercentEncoding ?? "") }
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
