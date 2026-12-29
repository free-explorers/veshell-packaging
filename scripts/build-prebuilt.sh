#!/usr/bin/env bash
# build-prebuilt.sh - build the distro-agnostic prebuilt payload.
#
# Runs the shared hermetic build (scripts/build-veshell.sh) against the
# inputs prepared by fetch-inputs.sh, stages the payload with the project
# Makefile, and packs it as a plain tarball for the GitHub release:
#
#   OUT/veshell-<release>-x86_64.tar.zst   payload rooted at usr/... and etc/pam.d/
#   OUT/SHA256SUMS                          sha256 of the payload tarball
#
# The tarball is the source for the AUR `veshell-bin` package and for users on
# non-Arch distributions. It is not distro-repackaged: recipes still build from
# source.
#
# Usage: build-prebuilt.sh INPUTS_DIR OUT_DIR
set -euo pipefail

script_dir="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$script_dir/.." && pwd)"
manifest="${VESHELL_MANIFEST:-$root/release.json}"
helper="$root/scripts/build-veshell.sh"

VESHELL_SRC="${VESHELL_SRC:-$root/.veshell}"

inputs="${1:?usage: build-prebuilt.sh INPUTS_DIR OUT_DIR}"
out="${2:?usage: build-prebuilt.sh INPUTS_DIR OUT_DIR}"

[[ -f "$manifest" ]] || { printf 'error: manifest not found: %s\n' "$manifest" >&2; exit 1; }
[[ -f "$VESHELL_SRC/Cargo.toml" ]] || {
  printf 'error: no Veshell source at %s (set VESHELL_SRC)\n' "$VESHELL_SRC" >&2
  exit 1
}

mapfile -t manifest_identity < <(python3 - "$manifest" <<'PY'
import json, sys
m = json.load(open(sys.argv[1]))
pre = m.get("prerelease")
print(f"{m['version']}-{pre}" if pre else m["version"])
print(m["commit"])
print(pre or m["channel"])
PY
)
release_id="${manifest_identity[0]}"
# The prebuilt payload is built once from release.json's pinned commit; embed
# that exact identity so `veshell --version` in the published package reports
# the source it was built from, not the checkout that happens to be present.
# The prerelease id is more precise than the release channel when both exist.
VESHELL_BUILD_COMMIT="${manifest_identity[1]}"
VESHELL_BUILD_CHANNEL="${manifest_identity[2]}"
export VESHELL_BUILD_COMMIT VESHELL_BUILD_CHANNEL
printf 'build identity: %s (%s)\n' "$VESHELL_BUILD_COMMIT" "$VESHELL_BUILD_CHANNEL" >&2

export FLUTTER_SDK_DIR="$inputs/flutter-sdk"
export FLUTTER_ARTIFACT_DIR="$inputs/artifacts"
export ENGINE_TARBALL="$inputs/engine.tar.gz"
export CARGO_VENDOR_DIR="$inputs/cargo-vendor"
export PUB_CACHE_DIR="$inputs/pubcache"
export VESHELL_SRC

staging="$(mktemp -d)"
cleanup() { rm -rf "$staging" "$staging.libdisplay-info"; }
trap cleanup EXIT

# See build-static-libdisplay-info.sh for why this one library is static.
display_info="$staging.libdisplay-info"
"$root/scripts/build-static-libdisplay-info.sh" "$display_info"
export PKG_CONFIG_PATH="$display_info/lib/pkgconfig${PKG_CONFIG_PATH:+:$PKG_CONFIG_PATH}"
# Other crates put /usr/lib first on the linker's search path, so the archive
# must be asked for explicitly.
export SYSTEM_DEPS_LIBDISPLAY_INFO_LINK=static

export PREFIX=/usr

bash "$helper" build
DESTDIR="$staging" bash "$helper" install

[[ -x "$staging/usr/bin/veshell" ]] || {
  printf 'error: payload is missing usr/bin/veshell\n' >&2
  exit 1
}
needed="$(readelf -d "$staging/usr/bin/veshell")"
if grep -q 'libdisplay-info' <<<"$needed"; then
  printf 'error: the payload links a shared libdisplay-info\n' >&2
  exit 1
fi
install -Dm644 "$VESHELL_SRC/LICENSE" "$staging/usr/share/licenses/veshell/LICENSE"
install -Dm644 "$display_info/share/licenses/libdisplay-info/LICENSE" \
  "$staging/usr/share/veshell/licenses/libdisplay-info/LICENSE"

mkdir -p "$out"
# PAYLOAD_SUFFIX distinguishes per-distro payloads (default: the common one).
suffix="${PAYLOAD_SUFFIX:-x86_64}"
tarball="$out/veshell-$release_id-$suffix.tar.zst"
rm -f "$tarball"
tar --sort=name --mtime='@0' --owner=0 --group=0 --numeric-owner \
    -C "$staging" -cf - . | zstd -19 -T0 -q -o "$tarball"

( cd "$out" && sha256sum "$(basename "$tarball")" > SHA256SUMS )
cat "$out/SHA256SUMS"
printf 'prebuilt payload: %s\n' "$tarball"
