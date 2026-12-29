import AppKit
import SwiftUI
import WebKit

/// One tab's web view on the Mac: our site's pages, in place; any other address opens in the person's own browser or
/// mail app. The iPhone app's half is InternationalCall/WebHost.swift; both serve Tabs.swift and Bridge.swift.
@MainActor
final class WebHost: NSObject, ObservableObject {
    let start: URL
    @Published private(set) var canGoBack = false

    private let container = NSView()
    private var webView: WKWebView?
    private var watches: [NSKeyValueObservation] = []
    private lazy var offline = NSHostingView(rootView: OfflineView { [weak self] in self?.reload() })

    init(start: URL) {
        self.start = start
        super.init()
    }

    var window: NSWindow? { container.window }

    #if SELFTEST
    var testWebView: WKWebView? { webView }
    #endif

    /// The tab's view; the first call creates the web view and opens the tab's page.
    func view() -> NSView {
        if webView == nil { load(start) }
        return container
    }

    func load(_ url: URL) {
        let web = webView ?? makeWebView()
        web.load(URLRequest(url: url))
    }

    func goBack() { webView?.goBack() }

    /// Pages are drawn at 85%: the site's text then has the size of a Mac app's own, and the whole dialer, its Call
    /// button included, fits the window as it opens. View > Zoom In and Zoom Out change it, for the tab in front.
    static let usualZoom = 0.85

    func zoom(by factor: Double?) {
        guard let web = webView else { return }
        web.pageZoom = factor.map { min(max(web.pageZoom * $0, 0.5), 3) } ?? Self.usualZoom
    }

    func reload() {
        guard let web = webView else { return }
        offline.isHidden = true
        if web.url == nil { web.load(URLRequest(url: start)) } else { web.reload() }
    }

    private func makeWebView() -> WKWebView {
        let config = WKWebViewConfiguration()
        config.websiteDataStore = .default()
        config.mediaTypesRequiringUserActionForPlayback = []
        // A tab behind another one, or the window behind other windows, keeps running its page: a live call goes on there.
        if #available(macOS 14.0, *) { config.preferences.inactiveSchedulingPolicy = .none }
        // Safari's tokens keep our pages served as they are to Safari on a Mac; the last one names the app.
        config.applicationNameForUserAgent = "Version/18.0 Safari/605.1.15 InternationalCallMac/\(Bundle.main.appVersion)"
        #if !DIRECT
        let content = WKUserContentController()
        content.addUserScript(WKUserScript(source: Bridge.pageScript, injectionTime: .atDocumentStart, forMainFrameOnly: true))
        content.addScriptMessageHandler(Bridge(host: self), contentWorld: .page, name: "icapp")
        config.userContentController = content
        #endif

        let web = WKWebView(frame: container.bounds, configuration: config)
        web.autoresizingMask = [.width, .height]
        web.navigationDelegate = self
        web.uiDelegate = self
        web.allowsBackForwardNavigationGestures = true
        web.allowsMagnification = true
        web.pageZoom = Self.usualZoom
        web.underPageBackgroundColor = .windowBackgroundColor
        container.addSubview(web)
        watches = [
            // The page holds the microphone exactly while a call is live (LiveCall).
            web.observe(\.microphoneCaptureState, options: [.initial, .new]) { web, _ in
                Task { @MainActor in LiveCall.shared.microphone(web.microphoneCaptureState != .none, in: web) }
            },
            web.observe(\.canGoBack, options: [.initial, .new]) { [weak self] web, _ in
                Task { @MainActor in self?.canGoBack = web.canGoBack }
            },
        ]

        offline.frame = container.bounds
        offline.autoresizingMask = [.width, .height]
        offline.isHidden = true
        container.addSubview(offline)

        webView = web
        return web
    }

    fileprivate func failed(_ error: Error) {
        let code = (error as NSError).code
        // A navigation we cancelled ourselves (an outside link handed to the browser) is not a failure.
        if code == NSURLErrorCancelled || code == 102 { return }
        offline.isHidden = false
    }
}

extension WebHost: @preconcurrency WKNavigationDelegate {
    func webView(_ webView: WKWebView, decidePolicyFor navigationAction: WKNavigationAction, decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        guard let url = navigationAction.request.url else { return decisionHandler(.cancel) }
        let scheme = url.scheme?.lowercased() ?? ""
        if ["about", "blob", "data"].contains(scheme) || Site.isOurs(url) { return decisionHandler(navigationAction.shouldPerformDownload ? .download : .allow) }
        // A phone link on our pages goes into our own dialer (as one clicked in another app does).
        if scheme == "tel" {
            AppDelegate.openWhenFree(url)
            return decisionHandler(.cancel)
        }
        if let frame = navigationAction.targetFrame, !frame.isMainFrame { return decisionHandler(.allow) }
        #if DIRECT
        // Stripe's own payment page, which comes back to ours: in this window, where the person is signed in.
        if scheme == "https", let host = url.host?.lowercased(), host == "stripe.com" || host.hasSuffix(".stripe.com") { return decisionHandler(.allow) }
        #endif
        NSWorkspace.shared.open(url)
        decisionHandler(.cancel)
    }

    /// A file our pages offer (a calendar reminder): saved where the person chooses.
    func webView(_ webView: WKWebView, decidePolicyFor navigationResponse: WKNavigationResponse, decisionHandler: @escaping (WKNavigationResponsePolicy) -> Void) {
        decisionHandler(navigationResponse.canShowMIMEType ? .allow : .download)
    }

    func webView(_ webView: WKWebView, navigationAction: WKNavigationAction, didBecome download: WKDownload) { download.delegate = self }

    func webView(_ webView: WKWebView, navigationResponse: WKNavigationResponse, didBecome download: WKDownload) { download.delegate = self }

    func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) { offline.isHidden = true }

    func webView(_ webView: WKWebView, didFail navigation: WKNavigation!, withError error: Error) { failed(error) }

    func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) { failed(error) }

    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) { webView.reload() }
}

extension WebHost: @preconcurrency WKDownloadDelegate {
    func download(_ download: WKDownload, decideDestinationUsing response: URLResponse, suggestedFilename: String, completionHandler: @escaping (URL?) -> Void) {
        let panel = NSSavePanel()
        panel.nameFieldStringValue = suggestedFilename
        panel.begin { answer in
            guard answer == .OK, let url = panel.url else { return completionHandler(nil) }
            // The panel already asked about replacing a file of that name; WebKit writes only to a free one.
            try? FileManager.default.removeItem(at: url)
            completionHandler(url)
        }
    }
}

extension WebHost: @preconcurrency WKUIDelegate {
    /// A link that opens a new window: ours opens in this tab, anyone else's in the person's browser.
    func webView(_ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration, for navigationAction: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? {
        if let url = navigationAction.request.url {
            if Site.isOurs(url) { webView.load(navigationAction.request) } else { NSWorkspace.shared.open(url) }
        }
        return nil
    }

    /// The microphone for a call on our own pages: macOS asks the person once (NSMicrophoneUsageDescription), the page never again.
    func webView(_ webView: WKWebView, requestMediaCapturePermissionFor origin: WKSecurityOrigin, initiatedByFrame frame: WKFrameInfo, type: WKMediaCaptureType, decisionHandler: @escaping (WKPermissionDecision) -> Void) {
        decisionHandler(Site.isOurHost(origin.host) && type == .microphone ? .grant : .prompt)
    }
}

/// Shown over the page when it could not load (no connection), with a way to try again.
private struct OfflineView: View {
    let retry: () -> Void

    var body: some View {
        VStack(spacing: 12) {
            Text("No connection").font(.headline)
            Text("Calls need the internet. Check your connection and try again.")
                .foregroundStyle(.secondary)
                .multilineTextAlignment(.center)
            Button("Try again", action: retry).buttonStyle(.borderedProminent)
        }
        .padding(32)
        .frame(maxWidth: .infinity, maxHeight: .infinity)
        .background(Color(nsColor: .windowBackgroundColor))
    }
}
