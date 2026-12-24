import UIKit
import WebKit

/// One tab's web view: our site's pages, in place; any other address opens outside the app (Safari, Mail, the phone).
@MainActor
final class WebHost: NSObject {
    let start: URL
    private let container = UIView()
    private var webView: WKWebView?
    private var microphoneWatch: NSKeyValueObservation?
    private let offline = OfflineView()

    init(start: URL) {
        self.start = start
        super.init()
        container.backgroundColor = UIColor(named: "LaunchBackground")
    }

    /// The tab's view; the first call creates the web view and opens the tab's page.
    func view() -> UIView {
        if webView == nil { load(start) }
        return container
    }

    func load(_ url: URL) {
        let web = webView ?? makeWebView()
        web.load(URLRequest(url: url))
    }

    private func makeWebView() -> WKWebView {
        let config = WKWebViewConfiguration()
        config.websiteDataStore = .default()
        // An iPad's web view would call itself a Mac; our pages are to know it as the iPad it is.
        config.defaultWebpagePreferences.preferredContentMode = .mobile
        config.allowsInlineMediaPlayback = true
        config.mediaTypesRequiringUserActionForPlayback = []
        // A tab out of sight (another tab chosen, the phone locked, another app in front) keeps running its page: a
        // live call's signalling and sound must go on there (LiveCall.swift). Without a call iOS suspends the app.
        if #available(iOS 17.0, *) { config.preferences.inactiveSchedulingPolicy = .none }
        // Pages read this to know they run in the app (lib/ios-app.ts on the site); Safari's tokens keep them served as Safari.
        config.applicationNameForUserAgent = "Mobile/15E148 Safari/604.1 InternationalCalliOS/\(Bundle.main.appVersion)"
        let content = WKUserContentController()
        content.addUserScript(WKUserScript(source: Bridge.pageScript, injectionTime: .atDocumentStart, forMainFrameOnly: true))
        content.addScriptMessageHandler(Bridge(host: self), contentWorld: .page, name: "icapp")
        config.userContentController = content

        let web = WKWebView(frame: container.bounds, configuration: config)
        web.autoresizingMask = [.flexibleWidth, .flexibleHeight]
        web.navigationDelegate = self
        web.uiDelegate = self
        web.allowsBackForwardNavigationGestures = true
        web.isOpaque = false
        web.backgroundColor = UIColor(named: "LaunchBackground")
        let refresh = UIRefreshControl()
        refresh.addAction(UIAction { [weak self] _ in self?.reload() }, for: .valueChanged)
        web.scrollView.refreshControl = refresh
        container.addSubview(web)
        // The page holds the microphone exactly while a call is live: the screen then stays awake (LiveCall.swift).
        microphoneWatch = web.observe(\.microphoneCaptureState, options: [.initial, .new]) { web, _ in
            Task { @MainActor in LiveCall.shared.microphone(web.microphoneCaptureState, in: web) }
        }

        offline.frame = container.bounds
        offline.autoresizingMask = [.flexibleWidth, .flexibleHeight]
        offline.isHidden = true
        offline.onRetry = { [weak self] in self?.reload() }
        container.addSubview(offline)

        webView = web
        return web
    }

    private func reload() {
        guard let web = webView else { return }
        offline.isHidden = true
        if web.url == nil { web.load(URLRequest(url: start)) } else { web.reload() }
    }

    fileprivate func finished() {
        webView?.scrollView.refreshControl?.endRefreshing()
    }

    fileprivate func failed(_ error: Error) {
        finished()
        let code = (error as NSError).code
        // A navigation we cancelled ourselves (an outside link handed to Safari) is not a failure.
        if code == NSURLErrorCancelled || code == 102 { return }
        offline.isHidden = false
    }
}

extension WebHost: @preconcurrency WKNavigationDelegate {
    func webView(_ webView: WKWebView, decidePolicyFor navigationAction: WKNavigationAction, decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        guard let url = navigationAction.request.url else { return decisionHandler(.cancel) }
        let scheme = url.scheme?.lowercased() ?? ""
        if ["about", "blob", "data"].contains(scheme) || Site.isOurs(url) { return decisionHandler(.allow) }
        // A phone link on our pages goes into our own dialer: the phone's own would bill an international call.
        if scheme == "tel" {
            let digits = String(url.absoluteString.dropFirst(4)).removingPercentEncoding?.filter { $0.isNumber || $0 == "+" } ?? ""
            var query: [(String, String)] = [("app", "ios")]
            if digits.hasPrefix("+") { query.append(("n", String(digits.dropFirst()))) }
            webView.load(URLRequest(url: Site.url("/", query: query)))
            return decisionHandler(.cancel)
        }
        if let frame = navigationAction.targetFrame, !frame.isMainFrame { return decisionHandler(.allow) }
        UIApplication.shared.open(url)
        decisionHandler(.cancel)
    }

    func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
        offline.isHidden = true
        finished()
    }

    func webView(_ webView: WKWebView, didFail navigation: WKNavigation!, withError error: Error) { failed(error) }

    func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) { failed(error) }

    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) { webView.reload() }
}

extension WebHost: @preconcurrency WKUIDelegate {
    /// A link that opens a new window: ours opens in this tab, anyone else's outside the app.
    func webView(_ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration, for navigationAction: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? {
        if let url = navigationAction.request.url {
            if Site.isOurs(url) { webView.load(navigationAction.request) } else { UIApplication.shared.open(url) }
        }
        return nil
    }

    /// The microphone for a call on our own pages: iOS asks the person once (NSMicrophoneUsageDescription), the page never again.
    func webView(_ webView: WKWebView, requestMediaCapturePermissionFor origin: WKSecurityOrigin, initiatedByFrame frame: WKFrameInfo, type: WKMediaCaptureType, decisionHandler: @escaping (WKPermissionDecision) -> Void) {
        decisionHandler(Site.isOurHost(origin.host) && type == .microphone ? .grant : .prompt)
    }
}

/// Shown over the page when it could not load (no connection), with a way to try again.
final class OfflineView: UIView {
    var onRetry: (() -> Void)?

    override init(frame: CGRect) {
        super.init(frame: frame)
        backgroundColor = UIColor(named: "LaunchBackground")
        let title = UILabel()
        title.text = String(localized: "No connection")
        title.font = .preferredFont(forTextStyle: .headline)
        title.textAlignment = .center
        let body = UILabel()
        body.text = String(localized: "Calls need the internet. Check your Wi-Fi or mobile data and try again.")
        body.font = .preferredFont(forTextStyle: .subheadline)
        body.textColor = .secondaryLabel
        body.numberOfLines = 0
        body.textAlignment = .center
        var config = UIButton.Configuration.filled()
        config.title = String(localized: "Try again")
        let button = UIButton(configuration: config, primaryAction: UIAction { [weak self] _ in self?.onRetry?() })
        let stack = UIStackView(arrangedSubviews: [title, body, button])
        stack.axis = .vertical
        stack.spacing = 12
        stack.alignment = .center
        stack.translatesAutoresizingMaskIntoConstraints = false
        addSubview(stack)
        NSLayoutConstraint.activate([
            stack.centerYAnchor.constraint(equalTo: centerYAnchor),
            stack.leadingAnchor.constraint(equalTo: leadingAnchor, constant: 32),
            stack.trailingAnchor.constraint(equalTo: trailingAnchor, constant: -32),
        ])
    }

    required init?(coder: NSCoder) { nil }
}
