# The store pictures (App Store and Google Play)

Five pictures per language, each one claim over the app's own screen: call phones abroad, translated as you talk,
1-800 numbers from abroad, on hold, the price before the call. Made 23 Dec 2026, because in a search result a picture is
about 115 points wide and the old ones could not be read there: 2,455 people saw us in App Store search from 8 to 22 Dec
and 16 installed (0.65%).

- `captions.json`: the words over the pictures, 36 language sets, plus the two translated sentences of picture 2.
- `app-words.json`: the app's own words in its 11 languages. A language the app does not speak shows the English app.
- `compose.mjs iphone|ipad|play|tablet <folder> [language ...]`: draws them (Apple: iPhone 1290x2796, iPad 2064x2752;
  Google: phone 1080x1920, tablet 1620x2880). `pad4` and `tab4` in the captions are picture 4 for an iPad and a tablet. It says so
  when a word does not fit. All languages take about 35 seconds a store.
- `sheet.mjs <folder> <out.jpg> <width> [language ...]`: a contact sheet; width 115 is what a search result shows.
- Apple: `python3 ios/store/put-shots.py <version-id> <folder>` (about 4 minutes, run it in the background). Only a
  version that is not sent yet takes pictures; add `ipad` for the iPad set. Google:
  `node .attachments/android/play-shots.mjs <folder> [--tablet] [--commit]`.

Rules: no price in a claim (Apple 2.3.7; the price on the app's own screen is fine), no photo of a person, no other
company's logo, the brand mark as it is, only numbers kept for fiction (and the IRS's public one), and every screen as
the app really shows it. When the app's call screen changes, change `compose.mjs` with it.
