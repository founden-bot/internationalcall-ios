# InternationalCall.co for iPhone, iPad and Mac

The App Store apps of [InternationalCall.co](https://internationalcall.co): cheap calls from abroad to home, banks,
government offices and landlines, paid with calling credit.

- **What it is:** the site's own dialer in a web view per tab (Call, Prices, Account), so the app always runs the
  same calling the site runs. Native parts: calling credit bought through the App Store (`StoreBridge.swift`,
  consumable packs), a number picked from Contacts (`ContactPicker.swift`), a live call kept running with the screen locked or
  another app in front (`LiveCall.swift`, the audio background mode), the share sheet, and sign-in links from
  our emails opening in the app (associated domain `internationalcall.co`, paths in the site's
  `/.well-known/apple-app-site-association`). The page reaches them through `Bridge.swift`; the site's half is
  `apps/app/src/lib/ios-app.ts` in the company's workspace.
- **Build:** `ci/build.sh` compiles it unsigned on GitHub's Mac runner (`.github/workflows/build.yml`, on every push);
  each run publishes `InternationalCall.app.zip` and its log as a release here.
- **Ship:** `sign-and-upload.py <n> --upload` in the company's workspace sends the build to the platform's App Store build
  door, which signs it for the App Store and uploads it.
  A version that changes only its store page (a name, new texts) needs no compile: `sign-and-upload.py <n> --as <version>
  <next number> --upload` sends the last approved build again under the new version.
- **iPad** (from 1.0.6, 24 Dec 2026): the same target at the iPad's own size (`TARGETED_DEVICE_FAMILY` "1,2", every
  orientation, Split View; the tabs stand on top). Before, an iPad ran the iPhone app in a small window and iPad search left
  it out: 103 views and no install from iPads in 16 days. Apple never lets a later version drop a device, so the iPad stays.
  Web pages load in their phone form (`preferredContentMode = .mobile`), the visit's source is `ipad-app`, the bridge's
  "ipad" feature lets the site say iPad for iPhone (`isOnIpad`/`sayIpad` in `lib/ios-app.ts`), and the default calling app
  is offered on an iPhone only. Look at it: `screenshots.yml` with device "iPad Pro 13-inch (M4)" and `ci/shots-ipad.txt`.
- **The iPhone's calling app** (`DefaultCalling.swift`, from 1.0.6): since iOS 18.2 a person chooses which app takes the
  phone numbers they tap (Settings > Apps > Default Apps > Calling). Apple asks for three things: the entitlement
  `com.apple.developer.calling-app`, `voip` in `UIBackgroundModes`, and CallKit linked. The capability is a switch on
  Apple's developer website only (the App Store Connect API does not know it), so the build door refuses the build until
  it is on. We link CallKit for what it tells us (`CXCallObserver`: the iPhone is on another call, and holds the
  microphone); our calls are not reported to it, because they run in the web view, whose sound CallKit would take over.
  iOS never tells an app whether it was chosen. The site's half is `components/DefaultCallingApp.tsx`.

## The Mac app

- **What it is:** the same app on the Mac App Store (same bundle id, so the same credit packs and account), as a true
  Mac app and not the iPhone one in a window. `Mac/` holds its window, menus and web view; the tabs, the page bridge,
  the App Store purchases and the words come from `InternationalCall/` (`project.yml` lists which files). Native there:
  phone links clicked in Mail, Contacts or a browser open in our dialer (the `tel:` scheme), "Call with
  InternationalCall" in the Services menu for a number selected in any app, the Mac stays awake during a call, and
  quitting asks first while a call is live. The page knows it is there by the bridge's "mac" feature.
- **Build:** `ci/build-mac.sh` (the `mac` job of `build.yml`), release `mac-<n>`: Apple silicon and Intel in one.
- **Test:** `ci/test-mac.sh` (`mac-test.yml`), release `mactest-<n>`: opens the app on GitHub's Mac in the sandbox it
  ships with, against the live site, and checks the microphone, a phone link from another app, buying a pack in Apple's
  local test store, and takes the App Store screenshots (`ci/shots-mac.txt`). Run it by hand with `minutes` set and it
  keeps its Mac and tests every later commit; a commit whose message says "shots only" is there for its pictures alone.
  Store pictures show pages that do not say "from your browser".
- **Ship:** `sign-and-upload-mac.py <n> --upload` (Mac App Distribution certificate and profile in
  `.attachments/private/ios/mac`; Founden signs the installer it leaves in `.attachments/app-store/` and uploads it);
  `store/mac_listing.py` writes the Mac page in every App Store language,
  `store/compose-mac.mjs` makes its screenshots, and `store/mac_submit.py` sends them and the version to App Review.

## January 2027 Overseas Calling Toolkit & Direct App Links

Calling an overseas bank, tax office (HMRC, IRS, EU tax agencies), embassy, or airline from abroad on hotel Wi-Fi or a data-only travel eSIM? Use our live web tools or native apps with the same prepaid balance (valid 12 months, no monthly subscription):

- **iPhone & Mac App (Apple App Store):** https://apps.apple.com/app/id6841345946
- **Android App (Google Play):** https://play.google.com/store/apps/details?id=co.internationalcall.app
- **Web Browser Dialer (207 countries):** https://internationalcall.co
- **Overseas Call Sheet Builder:** https://internationalcall.co/call-sheet
- **Hold-Time & Callback-Window Calculator (`.ics` export):** https://internationalcall.co/tools/call-calculator
- **3,255-Line Direct-Dial Hotline Finder:** https://internationalcall.co/call/hotline-finder
- **January 2027 Bank, Tax & Embassy Reopening Guide:** https://internationalcall.co/call/january-bank-embassy-tax-calls
- **24-Country Domestic Toll-Free Reachability Study (86 live PSTN tests):** https://internationalcall.co/call/international-toll-free-from-abroad
- **Open-Access 2027 Handbook (Zenodo DOI):** https://zenodo.org/records/25891617
- **Live CC BY 4.0 Feeds & Public MCP Server:** https://internationalcall.co/feeds | `https://internationalcall.co/api/mcp`
