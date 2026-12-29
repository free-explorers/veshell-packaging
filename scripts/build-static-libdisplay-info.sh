#!/usr/bin/env bash
# build-static-libdisplay-info.sh - build the static libdisplay-info that the
# prebuilt payloads link.
#
# libdisplay-info changes its soname on every minor release, and distributions
# move to a new one at different times. A payload linked against the build
# container's copy stops starting as soon as a distribution moves on. The
# library is small and depends only on libc, so the payloads carry it instead.
#
# Usage: build-static-libdisplay-info.sh PREFIX
# Then build with PKG_CONFIG_PATH=PREFIX/lib/pkgconfig and
# SYSTEM_DEPS_LIBDISPLAY_INFO_LINK=static.
set -euo pipefail

version=0.4.0
sha256=43b180baa143e2035654759d84e2b2f5ee77d5fe817c423838c7fe59c0d68459
url="https://gitlab.freedesktop.org/emersion/libdisplay-info/-/releases/$version/downloads/libdisplay-info-$version.tar.xz"

prefix="${1:?usage: build-static-libdisplay-info.sh PREFIX}"

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

curl -fsSL --retry 3 -o "$work/source.tar.xz" "$url"
printf '%s  %s\n' "$sha256" "$work/source.tar.xz" | sha256sum -c - >&2
tar -xf "$work/source.tar.xz" -C "$work"

src="$work/libdisplay-info-$version"
meson setup "$work/build" "$src" --prefix="$prefix" --libdir=lib \
  --buildtype=release -Ddefault_library=static -Db_staticpic=true
meson install -C "$work/build"
install -Dm644 "$src/LICENSE" "$prefix/share/licenses/libdisplay-info/LICENSE"
