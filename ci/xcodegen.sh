#!/bin/bash
# XcodeGen as its makers publish it (Homebrew compiles it from source on an Intel runner, which takes many minutes).
set -euo pipefail
cd "$RUNNER_TEMP"
curl -fsSL --retry 3 -o xcodegen.zip https://github.com/yonaskolb/XcodeGen/releases/latest/download/xcodegen.zip
rm -rf xcodegen && unzip -q xcodegen.zip
echo "$RUNNER_TEMP/xcodegen/bin" >> "$GITHUB_PATH"
"$RUNNER_TEMP/xcodegen/bin/xcodegen" --version
