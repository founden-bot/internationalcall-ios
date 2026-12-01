#!/bin/bash
# App Store screenshots of the real app in the iOS Simulator (GitHub's Mac runner, .github/workflows/screenshots.yml).
# Each shot launches the app on one tab and page (App.swift's -tab and -path launch arguments) against the live site.
set -euo pipefail
cd "$(dirname "$0")/.."
DEVICE="${DEVICE:-iPhone 16 Pro Max}"
xcodegen generate --spec project.yml
xcodebuild -project InternationalCall.xcodeproj -scheme InternationalCall -configuration Release \
  -sdk iphonesimulator -destination "platform=iOS Simulator,name=$DEVICE" -derivedDataPath out/sim \
  CODE_SIGNING_ALLOWED=NO build
APP=$(find out/sim/Build/Products -name InternationalCall.app -maxdepth 3 | head -1)
UDID=$(xcrun simctl list devices available -j | python3 -c "
import json,sys; d=json.load(sys.stdin)['devices']
print(next(x['udid'] for r in d.values() for x in r if x['name']==sys.argv[1]))" "$DEVICE")
xcrun simctl boot "$UDID" || true
xcrun simctl bootstatus "$UDID" -b
xcrun simctl status_bar "$UDID" override --time "9:41" --dataNetwork wifi --wifiMode active --wifiBars 3 --cellularMode active --cellularBars 4 --batteryState charged --batteryLevel 100
xcrun simctl install "$UDID" "$APP"
mkdir -p out/shots
n=0
while IFS='|' read -r name tab path; do
  [ -z "$name" ] && continue
  n=$((n+1))
  xcrun simctl launch --terminate-running-process "$UDID" co.internationalcall.app -tab "$tab" -path "$path"
  sleep "${WAIT:-14}"
  xcrun simctl io "$UDID" screenshot "out/shots/$n-$name.png"
done < ci/shots.txt
ls -la out/shots
