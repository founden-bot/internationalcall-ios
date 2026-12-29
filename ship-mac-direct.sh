#!/bin/bash
# Makes the Mac app people download outside the App Store (target InternationalCallMacDirect), here on the company's Mac:
# compiled with Xcode, signed with the founder's Developer ID and notarized through the platform's doors (no key is here).
# One disk image per site it is downloaded from: ICSource in its Info.plist becomes the visit's utm_source, so
# Analytics tells them apart (apps/app/src/lib/visit-source.ts).
#   ship-mac-direct.sh <version> <empty folder> [source ...]    sources: mac-download mac-softonic mac-macupdate mac-uptodown
# Then: the mac-download image goes to apps/app/public/downloads with its size and sha256 in apps/app/src/lib/mac-download.json,
# and the others to their sites. Test it first on GitHub's Mac: ci/test-mac-direct.sh says how.
set -euo pipefail
VERSION="$1"; OUT="$2"; shift 2
SOURCES=("$@"); [ $# -eq 0 ] && SOURCES=(mac-download mac-softonic mac-macupdate mac-uptodown)
HERE="$(cd "$(dirname "$0")" && pwd)"
DOOR="$FOUNDEN_BACKEND_URL/enterprise/companies/$FOUNDEN_COMPANY_ID/app-store"
mkdir -p "$OUT/src"
ditto "$HERE" "$OUT/src"
cd "$OUT/src"
xcodegen generate --quiet --spec project.yml
xcodebuild -project InternationalCall.xcodeproj -scheme InternationalCallMacDirect -configuration Release \
  -destination 'generic/platform=macOS' -derivedDataPath "$OUT/dd" -archivePath "$OUT/app.xcarchive" \
  MARKETING_VERSION="$VERSION" ONLY_ACTIVE_ARCH=NO CODE_SIGNING_ALLOWED=NO CODE_SIGNING_REQUIRED=NO CODE_SIGN_IDENTITY="" \
  archive > "$OUT/build.log" 2>&1 || { grep "error:" "$OUT/build.log"; exit 1; }

notarize() { # <file> <name>
  curl -sS --fail-with-body -X POST -T "$1" "$DOOR/notarizations?name=$2" -H "Authorization: Bearer $FOUNDEN_API_TOKEN" > "$1.notary.json"
  local id status
  id=$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["id"])' "$1.notary.json")
  for _ in $(seq 1 30); do
    status=$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["status"])' "$1.notary.json")
    [ "$status" = "In Progress" ] || break
    sleep 10
    curl -sS "$DOOR/notarizations/$id" -H "Authorization: Bearer $FOUNDEN_API_TOKEN" > "$1.notary.json"
  done
  [ "$status" = "Accepted" ] || { echo "Apple said $status for $2"; cat "$1.notary.json"; return 1; }
}

ship() { # <source>
  local work="$OUT/$1" app
  mkdir -p "$work/signed" "$work/image"
  app="$work/InternationalCall.app"
  ditto "$OUT/app.xcarchive/Products/Applications/InternationalCall.app" "$app"
  plutil -insert ICSource -string "$1" "$app/Contents/Info.plist"
  xattr -cr "$app"
  codesign --force --sign - --entitlements "$HERE/Mac/InternationalCallMacDirect.entitlements" "$app" 2>/dev/null
  ditto -c -k --keepParent "$app" "$work/app.zip"
  curl -sS --fail-with-body -X POST -T "$work/app.zip" -o "$work/signed.zip" "$DOOR/developer-id" -H "Authorization: Bearer $FOUNDEN_API_TOKEN"
  notarize "$work/signed.zip" "InternationalCall-$VERSION-$1.zip"
  ditto -x -k "$work/signed.zip" "$work/image"
  xcrun stapler staple -q "$work/image/InternationalCall.app"
  ln -sfn /Applications "$work/image/Applications"
  hdiutil create -quiet -volname "InternationalCall" -srcfolder "$work/image" -fs HFS+ -format UDZO -ov "$work/unsigned.dmg" 2>/dev/null
  curl -sS --fail-with-body -X POST -T "$work/unsigned.dmg" -o "$work/InternationalCall-$VERSION.dmg" "$DOOR/developer-id?bundle_id=co.internationalcall.mac" -H "Authorization: Bearer $FOUNDEN_API_TOKEN"
  notarize "$work/InternationalCall-$VERSION.dmg" "InternationalCall-$VERSION-$1.dmg"
  xcrun stapler staple -q "$work/InternationalCall-$VERSION.dmg"
  spctl -a -vv "$work/image/InternationalCall.app" 2>&1 | grep -E "accepted|rejected"
  echo "$1 $(stat -f %z "$work/InternationalCall-$VERSION.dmg") bytes $(shasum -a 256 "$work/InternationalCall-$VERSION.dmg" | cut -d' ' -f1) $work/InternationalCall-$VERSION.dmg"
}
for s in "${SOURCES[@]}"; do ship "$s"; done
