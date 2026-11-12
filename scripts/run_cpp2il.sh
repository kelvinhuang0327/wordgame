#!/bin/sh
set -eu

project_root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
version=2022.1.0-pre-release.21
cache_dir="$project_root/.research-cache/native-tools/cpp2il-$version"
download="$cache_dir/Cpp2IL.download"
executable="$cache_dir/Cpp2IL"
url="https://github.com/SamboyCoding/Cpp2IL/releases/download/$version/Cpp2IL-$version-OSX-ARM64"
expected_sha256=6670ddb93f28d4e7f329251d2597d2abbc6ba23e46382f7ca7b5e437ec93606a

if [ "$(uname -m)" != arm64 ]; then
  echo "This pinned Cpp2IL build targets macOS/ARM64." >&2
  exit 1
fi

mkdir -p "$cache_dir"
if [ ! -f "$download" ]; then
  curl --fail --location --retry 3 --output "$download" "$url"
fi
actual_sha256=$(shasum -a 256 "$download" | awk '{print $1}')
if [ "$actual_sha256" != "$expected_sha256" ]; then
  echo "Cpp2IL SHA-256 mismatch: $actual_sha256" >&2
  exit 1
fi

# The official release is unsigned. Keep it intact and sign only the local copy
# so macOS can execute it under the user's normal system policy.
cp "$download" "$executable"
chmod 755 "$executable"
codesign --force --sign - --timestamp=none "$executable"
exec "$executable" "$@"
