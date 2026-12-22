#!/bin/bash
# Compiles the Mac app, Apple silicon and Intel in one, unsigned (GitHub's Mac runner; nothing secret is on GitHub).
# The company's own Mac signs it, packs the App Store installer and uploads it: sign-and-upload-mac.py (README.md).
# Usage: ci/build-mac.sh <build-number>
set -euo pipefail
cd "$(dirname "$0")/.."
BUILD="${1:-1}"
xcodegen generate --spec project.yml
xcodebuild -project InternationalCall.xcodeproj -scheme InternationalCallMac -configuration Release \
  -destination 'generic/platform=macOS' -archivePath out/InternationalCallMac.xcarchive \
  CURRENT_PROJECT_VERSION="$BUILD" ONLY_ACTIVE_ARCH=NO CODE_SIGNING_ALLOWED=NO CODE_SIGNING_REQUIRED=NO CODE_SIGN_IDENTITY="" \
  archive
APPS=out/InternationalCallMac.xcarchive/Products/Applications
test -d "$APPS/InternationalCall.app"
lipo -archs "$APPS/InternationalCall.app/Contents/MacOS/InternationalCall"
(cd "$APPS" && ditto -c -k --sequesterRsrc --keepParent InternationalCall.app "$OLDPWD/out/InternationalCallMac.app.zip")
echo "built mac $BUILD"
