#if SELFTEST
import AppKit
import WebKit

/// Compiled only into the build ci/test-mac.sh runs on GitHub, never into the one that ships. It asks the real page in
/// the real sandbox the questions a person's first call depends on (does the page know it is in the app, does macOS
/// give it the microphone, does the app then see a live call) and saves the window as the App Store screenshots need it.
@MainActor
enum SelfTest {
    static var folder: URL { FileManager.default.temporaryDirectory }

    static func run() {
        let args = ProcessInfo.processInfo.arguments
        Task { @MainActor in
            try? await Task.sleep(nanoseconds: 14_000_000_000)
            if args.contains("-selftest") { await questions() }
            if let i = args.firstIndex(of: "-shot"), i + 1 < args.count { await shot(args[i + 1]) }
        }
    }

    private static func questions() async {
        guard let web = Tabs.shared.call.testWebView else { return }
        let script = """
        const out = { app: window.__icIosApp, agent: navigator.userAgent, peer: typeof RTCPeerConnection, url: location.href };
        try {
          const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
          out.microphone = stream.getAudioTracks().map((t) => t.label + " " + t.readyState);
          window.__selftestStream = stream;
        } catch (e) { out.microphone = String(e); }
        try { out.storefront = await window.webkit.messageHandlers.icapp.postMessage({ action: "storefront" }); } catch (e) { out.storefront = String(e); }
        try { out.products = await window.webkit.messageHandlers.icapp.postMessage({ action: "products", ids: ["co.internationalcall.credit_5"] }); } catch (e) { out.products = String(e); }
        return JSON.stringify(out);
        """
        var answer = "no answer"
        do { answer = try await web.callAsyncJavaScript(script, contentWorld: .page) as? String ?? "not text" } catch { answer = "\(error)" }
        try? await Task.sleep(nanoseconds: 1_500_000_000)
        answer += "\nlive call seen while the microphone is held: \(LiveCall.shared.isLive)"
        _ = try? await web.callAsyncJavaScript("window.__selftestStream?.getTracks().forEach((t) => t.stop())", contentWorld: .page)
        try? await Task.sleep(nanoseconds: 1_500_000_000)
        answer += "\nlive call seen after it is let go: \(LiveCall.shared.isLive)\n"
        try? answer.write(to: folder.appendingPathComponent("selftest.txt"), atomically: true, encoding: .utf8)
    }

    /// The window's frame and toolbar as AppKit draws them and the page as WebKit does, both at twice the screen's points.
    private static func shot(_ name: String) async {
        guard let web = Tabs.shared.host(Tabs.shared.selected).testWebView, let window = web.window, let frame = window.contentView?.superview else { return }
        let size = frame.bounds.size
        guard let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(size.width * 2), pixelsHigh: Int(size.height * 2), bitsPerSample: 8,
                                         samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0) else { return }
        rep.size = size
        frame.cacheDisplay(in: frame.bounds, to: rep)
        try? rep.representation(using: .png, properties: [:])?.write(to: folder.appendingPathComponent("\(name)-frame.png"))
        let config = WKSnapshotConfiguration()
        config.snapshotWidth = NSNumber(value: Double(web.bounds.width * 2 / window.backingScaleFactor))
        if let image = try? await web.takeSnapshot(configuration: config), let data = image.tiffRepresentation {
            try? NSBitmapImageRep(data: data)?.representation(using: .png, properties: [:])?.write(to: folder.appendingPathComponent("\(name)-page.png"))
        }
        let place = web.convert(web.bounds, to: nil)
        try? "\(size.width) \(size.height) \(place.minX) \(place.minY) \(place.width) \(place.height) \(window.backingScaleFactor)"
            .write(to: folder.appendingPathComponent("\(name).txt"), atomically: true, encoding: .utf8)
    }
}
#endif
