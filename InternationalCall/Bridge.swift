import StoreKit
import WebKit
#if os(macOS)
import AppKit
#else
import UIKit
#endif

/// The page's door to what only the app can do. A page calls
/// `window.webkit.messageHandlers.icapp.postMessage({ action, ... })` and gets a Promise of the answer
/// (lib/ios-app.ts on the site is the other half). Only our own site's main frame is answered.
///
/// Actions:
/// - products { ids }                 -> [{ id, title, displayPrice, price, currency }] (App Store prices, the buyer's currency)
/// - purchase { id, account }         -> { status: purchased|pending|cancelled, jws?, transactionId? }; account is the signed-in
///                                       person's id, kept on the transaction (appAccountToken) so the server credits only them
/// - unfinished                       -> [{ jws, transactionId, productId }] paid purchases the server has not confirmed yet
/// - finish { transactionId }         -> true once the server has credited it (the App Store stops listing it)
/// - storefront                       -> the App Store country (e.g. "USA")
/// - pickContact                      -> { number, name } from Contacts, or null
/// - openDefaultApps                  -> opens Settings where the iPhone's calling app is chosen (DefaultCalling.swift)
/// - callWithPhone { number }         -> the iPhone's own call to a number that was tapped, instead of ours
/// - phoneBusy                        -> whether the iPhone is on another call, which holds the microphone
/// - share { text?, url? }            -> true when the share sheet opened
/// - requestReview                    -> asks Apple to show its rating prompt (Apple decides whether and when)
/// - purchaseIntent                   -> the pack chosen on the App Store itself (a promoted purchase), once, or null
@MainActor
final class Bridge: NSObject {
    /// Runs before the page's own scripts on every page: how the page knows it is in the app, and what it may ask.
    /// "background-calls": this build keeps a live call running with the screen locked or another app in front
    /// (LiveCall.swift), so the page need not ask the caller to keep the app open. "contacts" is the iPhone's picker.
    /// "default-calling": the iPhone can hand this app every phone number that is tapped (DefaultCalling.swift).
    /// "ipad": the page runs on an iPad, so it says iPad where it would say iPhone.
    #if os(macOS)
    private static let features = ["store", "share", "review", "intents", "background-calls", "mac"]
    #else
    private static let features = ["store", "contacts", "share", "review", "intents", "background-calls", "phone-busy"]
        + (DefaultCalling.isOffered ? ["default-calling"] : [])
        + (UIDevice.current.userInterfaceIdiom == .pad ? ["ipad"] : [])
    #endif
    static let pageScript =
        "window.__icIosApp = Object.freeze({ version: \"\(Bundle.main.appVersion)\", features: [\(features.map { "\"\($0)\"" }.joined(separator: ", "))] });"

    weak var host: WebHost?

    init(host: WebHost) {
        self.host = host
        super.init()
    }

    private func handle(_ action: String, _ body: [String: Any]) async throws -> Any {
        switch action {
        case "products":
            return try await StoreBridge.shared.products(body["ids"] as? [String] ?? [])
        case "purchase":
            guard let id = body["id"] as? String else { throw BridgeError("no_product") }
            return try await StoreBridge.shared.purchase(id, account: body["account"] as? String)
        case "unfinished":
            return await StoreBridge.shared.unfinished()
        case "finish":
            return await StoreBridge.shared.finish(body["transactionId"] as? String ?? "")
        case "purchaseIntent":
            if let product = StoreBridge.shared.takeIntendedProduct() { return product }
            return NSNull()
        case "storefront":
            if let country = await StoreBridge.shared.storefront() { return country }
            return NSNull()
        #if !os(macOS)
        case "pickContact":
            if let picked = await ContactPicker.shared.pick() { return picked }
            return NSNull()
        case "openDefaultApps":
            return await DefaultCalling.openSettings()
        case "callWithPhone":
            return await DefaultCalling.callWithPhone(body["number"] as? String ?? "")
        case "phoneBusy":
            return LiveCall.shared.phoneIsOnACall
        #endif
        case "share":
            return share(text: body["text"] as? String, url: (body["url"] as? String).flatMap(URL.init(string:)))
        case "requestReview":
            #if os(macOS)
            guard let page = host?.window?.contentViewController else { return false }
            AppStore.requestReview(in: page)
            return true
            #else
            let scenes = UIApplication.shared.connectedScenes.compactMap { $0 as? UIWindowScene }
            guard let scene = scenes.first(where: { $0.activationState == .foregroundActive }) ?? scenes.first else { return false }
            AppStore.requestReview(in: scene)
            return true
            #endif
        default:
            throw BridgeError("unknown_action")
        }
    }

    private func share(text: String?, url: URL?) -> Bool {
        var items: [Any] = []
        if let text, !text.isEmpty { items.append(text) }
        if let url { items.append(url) }
        #if os(macOS)
        guard !items.isEmpty, let page = host?.window?.contentView else { return false }
        // Beside the pointer, which is on the page's own Share button.
        let pointer = page.convert(page.window?.mouseLocationOutsideOfEventStream ?? .zero, from: nil)
        NSSharingServicePicker(items: items).show(relativeTo: NSRect(origin: pointer, size: CGSize(width: 1, height: 1)), of: page, preferredEdge: .minY)
        return true
        #else
        guard !items.isEmpty, let top = UIApplication.shared.topViewController() else { return false }
        let sheet = UIActivityViewController(activityItems: items, applicationActivities: nil)
        // On an iPad the sheet is a bubble that needs a place: the middle of the page, with no arrow.
        if let bubble = sheet.popoverPresentationController {
            bubble.sourceView = top.view
            bubble.sourceRect = CGRect(x: top.view.bounds.midX, y: top.view.bounds.midY, width: 1, height: 1)
            bubble.permittedArrowDirections = []
        }
        top.present(sheet, animated: true)
        return true
        #endif
    }
}

extension Bridge: @preconcurrency WKScriptMessageHandlerWithReply {
    func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage, replyHandler: @escaping (Any?, String?) -> Void) {
        guard message.frameInfo.isMainFrame,
              Site.isOurHost(message.frameInfo.securityOrigin.host),
              let body = message.body as? [String: Any],
              let action = body["action"] as? String
        else {
            replyHandler(nil, "refused")
            return
        }
        Task { @MainActor in
            do {
                replyHandler(try await self.handle(action, body), nil)
            } catch let error as BridgeError {
                replyHandler(nil, error.code)
            } catch {
                replyHandler(nil, "failed: \(error.localizedDescription)")
            }
        }
    }
}

struct BridgeError: Error {
    let code: String
    init(_ code: String) { self.code = code }
}
