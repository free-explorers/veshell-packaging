# Veshell - Fedora source RPM.
#
# Generated from templates/veshell.spec.in by
# scripts/render-recipes.py. Do not edit by hand.
#
# Same hermetic model as the Arch package: the Dart shell is compiled from
# source against the pinned official Flutter SDK and engine artifacts, then the
# Rust compositor is compiled offline from vendored crates. Nothing is fetched
# during %build.
#
# Flutter is not in Fedora, so the pinned SDK/engine inputs are carried as
# Sources (they belong in the lookaside cache). build-veshell.sh is a copy of
# scripts/build-veshell.sh and must stay in sync with it.
#
# Official Fedora review would additionally require the Flutter SDK and engine
# to be packaged separately (Flutter and the Flutter engine are not in Fedora);
# that blocker is documented in README.md. This spec is intended for
# a COPR / self-hosted repository.

%global commit 4dad3601e671df42b11cfe0f1d920243b9f63732
%global shortcommit 4dad360
%global flutter_version 3.50.1
%global engine_revision 4d35714800b9266b6693a58e1225ecd7e9e45ed7
%global artifact_base https://storage.googleapis.com/flutter_infra_release/flutter/%{engine_revision}
%global input_mirror https://github.com/free-explorers/veshell-packaging/releases/download/packaging-inputs-v0.3.0

%global debug_package %{nil}

# This silences Fedora's C LTO, and only that. The libspa-sys build script
# compiles a C shim that would become GCC LTO objects, which rustc's final link
# cannot resolve because it does not pass -flto to the linker. The Rust code is
# optimized separately with ThinLTO through Cargo's [profile.release].
%global _lto_cflags %{nil}

Name:           veshell
Version:        0.3.0
Release:        1%{?dist}
Summary:        An innovative Not-Desktop environment for Linux built with Flutter and Rust
License:        GPL-3.0-or-later
URL:            https://github.com/free-explorers/veshell
Source0:        https://github.com/free-explorers/veshell/archive/%{commit}/veshell-%{commit}.tar.gz
Source1:        build-veshell.sh
# https://storage.googleapis.com/flutter_infra_release/releases/stable/linux/flutter_linux_%{flutter_version}-stable.tar.xz
Source2:        flutter_linux_%{flutter_version}-stable.tar.xz
# %{artifact_base}/common/flutter_patched_sdk.zip
Source3:        flutter_patched_sdk.zip
# %{artifact_base}/common/flutter_patched_sdk_product.zip
Source4:        flutter_patched_sdk_product.zip
# %{artifact_base}/linux-x64/artifacts.zip
Source5:        linux-x64_artifacts.zip
# %{artifact_base}/linux-x64-debug/linux-x64-flutter-gtk.zip
Source6:        linux-x64-debug_flutter-gtk.zip
# %{artifact_base}/linux-x64-profile/linux-x64-flutter-gtk.zip
Source7:        linux-x64-profile_flutter-gtk.zip
# %{artifact_base}/linux-x64-release/linux-x64-flutter-gtk.zip
Source8:        linux-x64-release_flutter-gtk.zip
# https://github.com/free-explorers/flutter-engine/releases/download/linux-engine-sdk-release-x86_64-4d35714800b9266b6693a58e1225ecd7e9e45ed7-veshell.2/linux-engine-sdk-release-x86_64-4d35714800b9266b6693a58e1225ecd7e9e45ed7-veshell.2.tar.gz
Source9:        linux-engine-sdk-release-x86_64-%{engine_revision}.tar.gz
Source10:       veshell-cargo-vendor-0.3.0.tar.zst
Source11:       veshell-pubcache-0.3.0.tar.zst

# Runtime dependencies (fonts, DRM/GL, session bus, audio, capture, portals).
Requires:       fontconfig
Requires:       google-roboto-fonts
Requires:       google-noto-sans-fonts
Requires:       google-noto-sans-arabic-fonts
Requires:       google-noto-sans-bengali-fonts
Requires:       google-noto-sans-devanagari-fonts
Requires:       google-noto-sans-cjk-fonts
Requires:       google-noto-color-emoji-fonts
Requires:       mesa-libgbm
Requires:       libglvnd
Requires:       libinput
Requires:       libseat
Requires:       libdisplay-info
Requires:       libxkbcommon
Requires:       systemd-libs
Requires:       pipewire
Requires:       pulseaudio-libs
Requires:       gstreamer1
Requires:       gstreamer1-plugins-base
Requires:       gstreamer1-plugins-good
Requires:       gtk4
Requires:       webkitgtk6.0
Requires:       dbus
Requires:       upower
Requires:       polkit
Requires:       pam
Requires:       xorg-x11-server-Xwayland
Requires:       xdg-desktop-portal
Requires:       xdg-utils

Recommends:     NetworkManager
Recommends:     bluez
Recommends:     rtkit
Recommends:     xdg-desktop-portal-gtk
# Fingerprint unlock on the lock screen.
Suggests:       fprintd-pam

BuildRequires:  rust
BuildRequires:  cargo
BuildRequires:  clang
BuildRequires:  cmake
BuildRequires:  ninja-build
BuildRequires:  pkgconf
BuildRequires:  git
BuildRequires:  unzip
BuildRequires:  zstd
BuildRequires:  xz
BuildRequires:  gtk3-devel
BuildRequires:  gtk4-devel
BuildRequires:  webkitgtk6.0-devel
BuildRequires:  pulseaudio-libs-devel
BuildRequires:  libinput-devel
BuildRequires:  libseat-devel
BuildRequires:  mesa-libgbm-devel
BuildRequires:  libglvnd-devel
BuildRequires:  openssl-devel
BuildRequires:  pam-devel
BuildRequires:  pipewire-devel
BuildRequires:  gstreamer1-devel
BuildRequires:  gstreamer1-plugins-base-devel
BuildRequires:  libxkbcommon-devel
BuildRequires:  libdisplay-info-devel
BuildRequires:  wayland-devel
BuildRequires:  systemd-devel
BuildRequires:  vulkan-loader-devel

%description
Veshell is an innovative Not-Desktop environment for Linux made with modern
technologies like Flutter and Rust. It provides a predictable, spatially
organized workflow on top of a Wayland/drm compositor.

%prep
%autosetup -n veshell-%{commit}
mkdir -p %{_builddir}/flutter-sdk %{_builddir}/cargo-vendor %{_builddir}/pubcache
tar -xJf %{SOURCE2} -C %{_builddir}/flutter-sdk --strip-components=1
tar -xf %{SOURCE10} -C %{_builddir}/cargo-vendor
tar -xf %{SOURCE11} -C %{_builddir}/pubcache

%build
export VESHELL_SRC="%{_builddir}/veshell-%{commit}"
export FLUTTER_SDK_DIR="%{_builddir}/flutter-sdk"
export FLUTTER_ARTIFACT_DIR="%{_sourcedir}"
export ENGINE_TARBALL="%{SOURCE9}"
export CARGO_VENDOR_DIR="%{_builddir}/cargo-vendor"
export PUB_CACHE_DIR="%{_builddir}/pubcache"
export POLKIT_HELPER_PATH="/usr/lib/polkit-1/polkit-agent-helper-1"
export VESHELL_BUILD_COMMIT="%{commit}"
export VESHELL_BUILD_CHANNEL="beta"
export PREFIX="%{_prefix}"
export JOBS="$(nproc)"
bash %{SOURCE1} build

%install
export VESHELL_SRC="%{_builddir}/veshell-%{commit}"
export PREFIX="%{_prefix}"
export DESTDIR="%{buildroot}"
bash %{SOURCE1} install

%files
%license LICENSE
%{_bindir}/veshell
%{_bindir}/veshell-session
%{_bindir}/veshell-session-stop
%{_prefix}/lib/veshell/
%{_datadir}/veshell/
%{_datadir}/wayland-sessions/veshell.desktop
%{_datadir}/applications/veshell.browser.desktop
%{_datadir}/applications/veshell.files.desktop
%{_datadir}/xdg-desktop-portal/veshell-portals.conf
%{_datadir}/xdg-desktop-portal/portals/veshell.portal
%{_userunitdir}/veshell.service
%{_userunitdir}/veshell-shutdown.target
%config(noreplace) %{_sysconfdir}/pam.d/veshell
%config(noreplace) %{_sysconfdir}/pam.d/veshell-fingerprint

%changelog
* Fri Dec 18 2026 Adrien Peslerbe <adrien@pesler.be> - 0.3.0-1
- Veshell 0.3.0 (beta).
