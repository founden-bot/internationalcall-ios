#!/bin/bash
# Runs the Mac app on GitHub's Mac runner as a person's Mac would, sandboxed, against the live site: does it open, does
# a page get the microphone (a virtual one), does a phone link from another app reach the dialer, does buying a pack
# work (Apple's local test store), and the App Store screenshots (ci/shots-mac.txt: name|tab|path). Nothing is dialled.
set -uo pipefail
cd "$(dirname "$0")/.."
mkdir -p out/mac
xcodegen generate --spec project.yml
brew install --quiet blackhole-2ch >/dev/null 2>&1 && sudo killall coreaudiod || true

xcodebuild -project InternationalCall.xcodeproj -scheme InternationalCallMac -configuration Debug -destination 'platform=macOS' \
  -derivedDataPath out/mactest SWIFT_ACTIVE_COMPILATION_CONDITIONS="DEBUG SELFTEST" CODE_SIGNING_ALLOWED=NO build | tail -5
APP=out/mactest/Build/Products/Debug/InternationalCall.app
# The entitlements that ship, less the one only a real certificate may carry, signed ad hoc.
python3 - <<'P'
import plistlib
e = plistlib.load(open("Mac/InternationalCallMac.entitlements", "rb"))
e.pop("com.apple.developer.associated-domains")
plistlib.dump(e, open("out/mac/test.entitlements", "wb"))
P
codesign --force --deep --sign - --entitlements out/mac/test.entitlements "$APP"
codesign -d --entitlements - "$APP" 2>&1 | tail -20
# The answer a person gives macOS's one microphone question.
for DB in "$HOME/Library/Application Support/com.apple.TCC/TCC.db" "/Library/Application Support/com.apple.TCC/TCC.db"; do
  sudo sqlite3 "$DB" "insert or replace into access (service,client,client_type,auth_value,auth_reason,auth_version) values ('kTCCServiceMicrophone','co.internationalcall.app',0,2,2,1);" || true
done
TMP="$HOME/Library/Containers/co.internationalcall.app/Data/tmp"

open -n "$APP" --args -tab call -path "/" -selftest
sleep 24
screencapture -x out/mac/screen-open.png || true
cat "$TMP/selftest.txt" | tee out/mac/selftest.txt
open -a "$PWD/$APP" "tel:+1-303-499-7111"
sleep 9
screencapture -x out/mac/screen-phone-link.png || true
osascript -e 'quit app id "co.internationalcall.app"' || true
sleep 2
while IFS='|' read -r name tab path; do
  [ -z "$name" ] && continue
  open -n "$APP" --args -tab "$tab" -path "$path" -shot "$name"
  sleep 20
  screencapture -x "out/mac/screen-$name.png" || true
  osascript -e 'quit app id "co.internationalcall.app"' || true
  sleep 2
done < ci/shots-mac.txt
cp "$TMP"/*.png "$TMP"/*.txt out/mac/ 2>/dev/null || true
system_profiler SPDisplaysDataType | grep -i -A3 resolution
ls -la out/mac

# The App Store pictures, drawn here: named store_<language>_<n>-<shot>.png, because a release holds no folders.
(cd "$RUNNER_TEMP" && [ -d node_modules/playwright ] || (cd "$RUNNER_TEMP" && npm install --silent --no-save playwright && npx playwright install --only-shell chromium)) 2>&1 | tail -3
PLAYWRIGHT="$RUNNER_TEMP/node_modules/playwright" node store/compose-mac.mjs out/mac out/store
for f in out/store/*/*.png; do [ -f "$f" ] && cp "$f" "out/mac/store_$(basename "$(dirname "$f")")_$(basename "$f")"; done

xcodebuild -project InternationalCall.xcodeproj -scheme InternationalCallMac -configuration Debug -destination 'platform=macOS' \
  -derivedDataPath out/mactest CODE_SIGN_IDENTITY="-" CODE_SIGN_STYLE=Manual DEVELOPMENT_TEAM="" CODE_SIGN_ENTITLEMENTS="$PWD/out/mac/test.entitlements" ENABLE_HARDENED_RUNTIME=NO test 2>&1 \
  | grep -E "error:|Test Case|TEST (SUCCEEDED|FAILED)|XCTAssert" | tee out/mac/storetest.txt

# The iPhone app shares most of this code: does it still build?
xcodebuild -project InternationalCall.xcodeproj -scheme InternationalCall -configuration Debug -sdk iphonesimulator -destination 'generic/platform=iOS Simulator' \
  -derivedDataPath out/iphonetest CODE_SIGNING_ALLOWED=NO build 2>&1 | grep -E "error:|BUILD (SUCCEEDED|FAILED)" | tee out/mac/iphone-build.txt
