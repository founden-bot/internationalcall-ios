import Intents
import UIKit

/// The iPhone's calling app. Since iOS 18.2 a person chooses, in Settings > Apps > Default Apps > Calling, which app
/// takes the phone numbers they tap; the entitlement com.apple.developer.calling-app makes this app one of the choices.
/// iOS then opens it with the number, as a call to start (INStartCallIntent) or as a tel: link (Tabs.open). Either way
/// the number goes into our dialer with its price, and nothing is called until the person presses Call.
///
/// The page offers the choice after a good call (openSettings) and, beside a tapped number, the iPhone's own call
/// instead (callWithPhone): components/DefaultCallingApp.tsx on the site.
@MainActor
enum DefaultCalling {
    /// iOS 18.2 brought the choice; the link to its page in Settings came with 18.3. The iPhone's only: an iPad rings no
    /// phone of its own.
    static var isOffered: Bool {
        guard UIDevice.current.userInterfaceIdiom == .phone else { return false }
        if #available(iOS 18.3, *) { return true }
        return false
    }

    /// The number of a call iOS hands over: as it was written where it was tapped, with or without a country code.
    static func number(in activity: NSUserActivity) -> String? {
        guard let intent = activity.interaction?.intent as? INStartCallIntent,
              let handle = intent.contacts?.first?.personHandle?.value, !handle.isEmpty
        else { return nil }
        return handle
    }

    /// Settings, at the default apps.
    static func openSettings() async -> Bool {
        guard #available(iOS 18.3, *), let url = URL(string: UIApplication.openDefaultApplicationsSettingsURLString) else { return false }
        return await UIApplication.shared.open(url)
    }

    /// The iPhone's own call to this number, at the person's own press. "telephony:" is Apple's way past the calling app
    /// that was chosen; a tel: link would come straight back here.
    static func callWithPhone(_ number: String) async -> Bool {
        let dialled = number.replacingOccurrences(of: "tel:", with: "", options: [.caseInsensitive, .anchored])
            .filter { $0.isNumber || "+*#,;".contains($0) }
        var components = URLComponents()
        components.scheme = "telephony"
        components.path = dialled
        guard !dialled.isEmpty, let url = components.url else { return false }
        return await UIApplication.shared.open(url)
    }
}
