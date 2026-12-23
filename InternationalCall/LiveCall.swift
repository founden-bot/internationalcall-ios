import CallKit
import UIKit
import WebKit

/// Keeps a call going the way the phone's own calls go. A call here is the website's dialer in one of the tabs' web
/// views, and iOS knows nothing of it: left alone, the screen auto-locks while someone waits on hold, the app goes to
/// the background, the web view stops sending their voice, and the carrier ends the call for lack of audio (Twilio
/// 32014; five paid calls were cut off that way 2-20 Dec 2026, and three of those callers dialled straight back and
/// spent 10 to 25 more minutes on hold).
///
/// So while any tab's page holds the microphone (WKWebView.microphoneCaptureState, which is exactly "a call is live"),
/// the screen stays awake and the proximity sensor darkens it at the ear, as in the Phone app; when the call ends both
/// go back. The audio background mode (Info.plist UIBackgroundModes) keeps the call's sound running when the person
/// locks the phone or switches apps anyway. No page has to ask: the site's dialer works unchanged, and the page learns
/// from the bridge's "background-calls" feature that it need not tell the caller to keep the app open.
@MainActor
final class LiveCall {
    static let shared = LiveCall()

    /// The web views whose page holds the microphone right now.
    private var capturing = Set<ObjectIdentifier>()

    /// Whether a call of ours is live in one of the tabs.
    var isLive: Bool { !capturing.isEmpty }

    /// The iPhone's other calls (its own phone calls, other calling apps'), as CallKit reports them.
    private let otherCalls = CXCallObserver()

    /// Whether the iPhone is on another call right now: it holds the microphone, so a call of ours would be silent.
    var phoneIsOnACall: Bool { otherCalls.calls.contains { !$0.hasEnded } }

    private init() {
        // iOS can reset the idle timer when the app comes back to the front; a call still live puts it back.
        NotificationCenter.default.addObserver(forName: UIApplication.didBecomeActiveNotification, object: nil, queue: .main) { _ in
            Task { @MainActor in LiveCall.shared.apply() }
        }
    }

    /// A tab's microphone changed (active, muted by the caller, or released when the call ended).
    func microphone(_ state: WKMediaCaptureState, in webView: WKWebView) {
        let id = ObjectIdentifier(webView)
        if state == .none { capturing.remove(id) } else { capturing.insert(id) }
        apply()
    }

    private func apply() {
        let live = isLive
        if UIApplication.shared.isIdleTimerDisabled != live { UIApplication.shared.isIdleTimerDisabled = live }
        if UIDevice.current.isProximityMonitoringEnabled != live { UIDevice.current.isProximityMonitoringEnabled = live }
    }
}
