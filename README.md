# InternationalCall.co for iPhone

The App Store app of [InternationalCall.co](https://internationalcall.co): cheap calls from abroad to home, banks,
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
- **Ship:** the company's Mac signs the app with the team's iOS Distribution certificate and App Store profile and
  uploads it through the platform's App Store build door (`sign-and-upload.py` in the company's workspace, beside this folder).
