#!/bin/bash
# The Mac app people download outside the App Store (target InternationalCallMacDirect), on GitHub's Mac as on a
# person's: the disk image that ships (ci/direct/*.dmg) opens past Gatekeeper, shows our dialer, and takes a phone link;
# and a test build of the same source gets the microphone from macOS and sees the call it carries. Nothing is dialled.
set -uo pipefail
cd "$(dirname "$0")/.."
mkdir -p out/mac
ID=co.internationalcall.mac
perl -e 'alarm shift; exec @ARGV' 90 brew install --quiet blackhole-2ch >/dev/null 2>&1 && sudo killall coreaudiod || true
quit() { perl -e 'alarm shift; exec @ARGV' 10 osascript -e "quit app id \"$ID\"" || pkill -x InternationalCall || true; }
allow_microphone() {
  for DB in "$HOME/Library/Application Support/com.apple.TCC/TCC.db" "/Library/Application Support/com.apple.TCC/TCC.db"; do
    sudo sqlite3 "$DB" "insert or replace into access (service,client,client_type,auth_value,auth_reason,auth_version) values ('kTCCServiceMicrophone','$ID',0,2,2,1);" || true
  done
}

DMG=$(ls ci/direct/*.dmg | tail -1)
{
  xattr -w com.apple.quarantine "0083;00000000;Safari;" "$DMG"
  spctl -a -t open --context context:primary-signature -vv "$DMG"
  hdiutil attach "$DMG" -nobrowse -mountpoint /tmp/icdmg | tail -1
  ls -la /tmp/icdmg
  ditto /tmp/icdmg/InternationalCall.app /Applications/InternationalCall.app
  hdiutil detach /tmp/icdmg
  spctl -a -vv /Applications/InternationalCall.app
  xcrun stapler validate /Applications/InternationalCall.app
} 2>&1 | tee out/mac/direct-image.txt
# A person clicks Open in macOS's question about a downloaded app; here nobody does, so the mark that asks it goes.
xattr -dr com.apple.quarantine /Applications/InternationalCall.app
allow_microphone
open -n /Applications/InternationalCall.app
sleep 20
screencapture -x out/mac/direct-open.png || true
open -b $ID "tel:+1-303-499-7111"
sleep 10
screencapture -x out/mac/direct-phone-link.png || true
quit
sleep 2

xcodegen generate --spec project.yml
xcodebuild -project InternationalCall.xcodeproj -scheme InternationalCallMacDirect -configuration Debug -destination 'platform=macOS' \
  -derivedDataPath out/direct SWIFT_ACTIVE_COMPILATION_CONDITIONS="DEBUG SELFTEST DIRECT" CODE_SIGNING_ALLOWED=NO build | tail -3
sudo rm -rf /Applications/InternationalCall.app
APP=out/direct/Build/Products/Debug/InternationalCall.app
codesign --force --deep --sign - --entitlements Mac/InternationalCallMacDirect.entitlements "$APP"
allow_microphone
open -n "$APP" --args -tab call -path "/" -selftest
sleep 26
screencapture -x out/mac/direct-selftest.png || true
cat "$HOME/Library/Containers/$ID/Data/tmp/selftest.txt" | tee out/mac/direct-selftest.txt
quit
sleep 2

# The pictures for the download sites (store/compose-mac.mjs puts them under their captions).
while IFS='|' read -r name tab path; do
  [ -z "$name" ] && continue
  open -n "$APP" --args -tab "$tab" -path "$path" -shot "$name"
  sleep 20
  quit
  sleep 2
done < ci/shots-mac-direct.txt
cp "$HOME/Library/Containers/$ID/Data/tmp"/*.png "$HOME/Library/Containers/$ID/Data/tmp"/*.txt out/mac/ 2>/dev/null || true
ls -la out/mac
