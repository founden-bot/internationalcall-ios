#!/bin/bash
# Compiles the app for iPhone, unsigned (GitHub's Mac runner; nothing secret is on GitHub). The Mac that holds the
# team's App Store Connect key signs and uploads it: ios/sign-and-upload.py in the company's workspace (README.md).
# Usage: ci/build.sh <build-number>
set -euo pipefail
cd "$(dirname "$0")/.."
BUILD="${1:-1}"
xcodegen generate --spec project.yml
xcodebuild -project InternationalCall.xcodeproj -scheme InternationalCall -configuration Release \
  -destination 'generic/platform=iOS' -archivePath out/InternationalCall.xcarchive \
  CURRENT_PROJECT_VERSION="$BUILD" CODE_SIGNING_ALLOWED=NO CODE_SIGNING_REQUIRED=NO CODE_SIGN_IDENTITY="" \
  archive
APPS=out/InternationalCall.xcarchive/Products/Applications
test -d "$APPS/InternationalCall.app"
(cd "$APPS" && ditto -c -k --sequesterRsrc --keepParent InternationalCall.app "$OLDPWD/out/InternationalCall.app.zip")
echo "built $BUILD"
