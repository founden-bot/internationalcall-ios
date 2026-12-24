#!/bin/bash
# App Store screenshots of the real app in the iOS Simulator (GitHub's Mac runner, .github/workflows/screenshots.yml).
# Each shot launches the app on one tab and page (App.swift's -tab and -path launch arguments) against the live site.
set -euo pipefail
cd "$(dirname "$0")/.."
DEVICE="${DEVICE:-iPhone 16 Pro Max}"
xcodegen generate --spec project.yml
xcodebuild -project InternationalCall.xcodeproj -scheme InternationalCall -configuration Release \
  -sdk iphonesimulator -destination "generic/platform=iOS Simulator" -derivedDataPath out/sim \
  CODE_SIGNING_ALLOWED=NO build
APP=$(find out/sim/Build/Products -name InternationalCall.app -maxdepth 3 | head -1)
# The named device, or else the newest of the size the App Store asks for: a "Pro Max" (6.9 inch), or for an iPad the
# 13-inch Pro.
UDID=$(xcrun simctl list devices available -j | python3 -c "
import json,sys; d=json.load(sys.stdin)['devices']
devs=[(rt,x) for rt,r in d.items() if 'iOS' in rt for x in r]
exact=[x for rt,x in devs if x['name']==sys.argv[1]]
kind='iPad Pro 13-inch' if sys.argv[1].startswith('iPad') else 'Pro Max'
pick=exact[0] if exact else sorted([(rt,x) for rt,x in devs if kind in x['name']], key=lambda t: (t[0], t[1]['name']))[-1][1]
print(pick['udid'])" "$DEVICE")
xcrun simctl boot "$UDID" || true
xcrun simctl bootstatus "$UDID" -b
# Another language (LANG_CODE=es, pt-BR..., or a line "@es" in the list): the Simulator restarts in it, so the app's own
# words are that language's.
speak() {
  xcrun simctl spawn "$UDID" defaults write "Apple Global Domain" AppleLanguages -array "$1"
  xcrun simctl spawn "$UDID" defaults write "Apple Global Domain" AppleLocale -string "${1/-/_}"
  xcrun simctl shutdown "$UDID"
  xcrun simctl boot "$UDID"
  xcrun simctl bootstatus "$UDID" -b
  bar
}
bar() { xcrun simctl status_bar "$UDID" override --time "9:41" --dataNetwork wifi --wifiMode active --wifiBars 3 --cellularMode active --cellularBars 4 --batteryState charged --batteryLevel 100; }
bar
if [ -n "${LANG_CODE:-}" ]; then speak "$LANG_CODE"; fi
xcrun simctl install "$UDID" "$APP"
mkdir -p out/shots
n=0
while IFS='|' read -r name tab path; do
  [ -z "$name" ] && continue
  case "$name" in @*) speak "${name#@}" < /dev/null; continue ;; esac
  n=$((n+1))
  # Opened once before it is shot: the first visit of a page also waits for its files and scrolls while they come in.
  xcrun simctl launch --terminate-running-process "$UDID" co.internationalcall.app -tab "$tab" -path "$path" < /dev/null
  sleep "${WARM:-8}"
  xcrun simctl launch --terminate-running-process "$UDID" co.internationalcall.app -tab "$tab" -path "$path" < /dev/null
  sleep "${WAIT:-14}"
  xcrun simctl io "$UDID" screenshot "out/shots/$n-$name.png" < /dev/null
done < "${SHOTS:-ci/shots.txt}"
ls -la out/shots
