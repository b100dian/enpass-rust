Name:       harbour-enpass

# >> macros
# << macros

Summary:    Enpass
Version:    0.3.1
Release:    2
Group:      Qt/Qt
License:    GPL-3.0
Source0:    %{name}-%{version}.tar.bz2
Source1:    https://github.com/b100dian/enpass-rust/releases/download/%{version}/vendor-%{version}.tar.xz
Requires:   sailfishsilica-qt5 >= 0.10.9
Requires:   openssl
# for libmemvfs.so
Requires:   enpass-rust
BuildRequires:  openssl-devel
BuildRequires:  sqlcipher-devel
BuildRequires:  pkgconfig(sailfishapp) >= 1.0.3
BuildRequires:  pkgconfig(Qt5Core)
BuildRequires:  pkgconfig(Qt5Qml)
BuildRequires:  pkgconfig(Qt5Quick)
BuildRequires:  pkgconfig(Qt5Gui)
BuildRequires:  pkgconfig(Qt5Widgets)
BuildRequires:  rust >= 1.75
BuildRequires:  cargo >= 1.75
BuildRequires:  rust-std-static
BuildRequires:  desktop-file-utils

%description
SailfishOS application to show your Enpass vault contents.


%prep
%setup -q -n %{name}-%{version}

# >> setup
# OBS has no network: use the vendored crates. Same as in enpass-rust.spec
%if 0%{?sailfishos_version}
tar -xJf %SOURCE1
%define offline_flag 1
mkdir -p .cargo
cat > .cargo/config <<EOF
[source.crates-io]
replace-with = "vendored-sources"

[source."git+https://gitlab.com/rubdos/qmeta-async.git"]
git = "https://gitlab.com/rubdos/qmeta-async.git"
replace-with = "vendored-sources"

[source."git+https://gitlab.com/whisperfish/sailo-rs.git"]
git = "https://gitlab.com/whisperfish/sailo-rs.git"
replace-with = "vendored-sources"

[source.vendored-sources]
directory = "vendor"
EOF
%endif
# << setup

%build
# >> build pre
# << build pre

# OBS starts in the root of the repository, sfdk and Qt Creator in or next to sailfishos/
if [ -d sailfishos ]; then guidir=$PWD/sailfishos; else guidir=$(realpath %{_sourcedir}/..); fi

%qmake5 "$guidir/harbour-enpass.pro"

make %{?_smp_mflags}

# >> build post
rustc --version
cargo --version

# https://git.sailfishos.org/mer-core/gecko-dev/blob/master/rpm/xulrunner-qt5.spec#L224
# When cross-compiling under SB2 rust needs to know what arch to emit
# when nothing is specified on the command line. That usually defaults
# to "whatever rust was built as" but in SB2 rust is accelerated and
# would produce x86 so this is how it knows differently. Not needed
# for native x86 builds
%ifarch %arm
export SB2_RUST_TARGET_TRIPLE=armv7-unknown-linux-gnueabihf
export CFLAGS_armv7_unknown_linux_gnueabihf=$CFLAGS
export CXXFLAGS_armv7_unknown_linux_gnueabihf=$CXXFLAGS
%endif
%ifarch aarch64
export SB2_RUST_TARGET_TRIPLE=aarch64-unknown-linux-gnu
export CFLAGS_aarch64_unknown_linux_gnu=$CFLAGS
export CXXFLAGS_aarch64_unknown_linux_gnu=$CXXFLAGS
%endif
%ifarch %ix86
export SB2_RUST_TARGET_TRIPLE=i686-unknown-linux-gnu
export CFLAGS_i686_unknown_linux_gnu=$CFLAGS
export CXXFLAGS_i686_unknown_linux_gnu=$CXXFLAGS
%endif

export CFLAGS="-O2 -g -pipe -Wall -Wp,-D_FORTIFY_SOURCE=2 -fexceptions -fstack-protector --param=ssp-buffer-size=4 -Wformat -Wformat-security -fmessage-length=0"
export CXXFLAGS=$CFLAGS
# This avoids a malloc hang in sb2 gated calls to execvp/dup2/chdir
# during fork/exec. It has no effect outside sb2 so doesn't hurt
# native builds.
export SB2_RUST_EXECVP_SHIM="/usr/bin/env LD_PRELOAD=/usr/lib/libsb2/libsb2.so.1 /usr/bin/env"
export SB2_RUST_USE_REAL_EXECVP=Yes
export SB2_RUST_USE_REAL_FN=Yes
export SB2_RUST_NO_SPAWNVP=Yes

%ifnarch %ix86
export HOST_CC=host-cc
export HOST_CXX=host-cxx
export CC_i686_unknown_linux_gnu=$HOST_CC
export CXX_i686_unknown_linux_gnu=$HOST_CXX
%endif

# Set meego cross compilers
# export PATH=/opt/cross/bin/:$PATH
export CARGO_TARGET_ARMV7_UNKNOWN_LINUX_GNUEABIHF_LINKER=armv7hl-meego-linux-gnueabi-gcc
export CC_armv7_unknown_linux_gnueabihf=armv7hl-meego-linux-gnueabi-gcc
export CXX_armv7_unknown_linux_gnueabihf=armv7hl-meego-linux-gnueabi-g++
export AR_armv7_unknown_linux_gnueabihf=armv7hl-meego-linux-gnueabi-ar
export CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_LINKER=aarch64-meego-linux-gnu-gcc
export CC_aarch64_unknown_linux_gnu=aarch64-meego-linux-gnu-gcc
export CXX_aarch64_unknown_linux_gnu=aarch64-meego-linux-gnu-g++
export AR_aarch64_unknown_linux_gnu=aarch64-meego-linux-gnu-ar

# Hack for cross linking (openssl)
export PKG_CONFIG_ALLOW_CROSS_i686_unknown_linux_gnu=1
export PKG_CONFIG_ALLOW_CROSS_armv7_unknown_linux_gnueabihf=1
export PKG_CONFIG_ALLOW_CROSS_aarch64_unknown_linux_gnu=1

export TMPDIR=${TMPDIR:-$(realpath "$guidir/.tmp")}
mkdir -p $TMPDIR

export QMAKE=/usr/bin/qmake
cargo build %{?offline_flag:--offline} \
  -j 1 \
  --verbose \
  --release \
  --features sailfishos \
  --manifest-path "$guidir/Cargo.toml"

# << build post

%install
rm -rf %{buildroot}
# >> install pre
if [ -d sailfishos ]; then guidir=$PWD/sailfishos; else guidir=$(realpath %{_sourcedir}/..); fi
# << install pre
%qmake5_install

# >> install post
%ifarch %arm
targetdir=$guidir/../target/armv7-unknown-linux-gnueabihf/release/
%endif
%ifarch aarch64
targetdir=$guidir/../target/aarch64-unknown-linux-gnu/release/
%endif
%ifarch %ix86
targetdir=$guidir/../target/i686-unknown-linux-gnu/release/
%endif

install -d %{buildroot}%{_datadir}/harbour-enpass/translations
for filename in $guidir/translations/*.ts; do
  base=$(basename -s .ts $filename)
  lrelease \
    -idbased "$guidir/translations/$base.ts" \
    -qm "%{buildroot}%{_datadir}/harbour-enpass/translations/$base.qm";
done

install -D ${targetdir}harbour-enpass %{buildroot}%{_bindir}/harbour-enpass

# << install post

desktop-file-install --delete-original       \
  --dir %{buildroot}%{_datadir}/applications             \
   %{buildroot}%{_datadir}/applications/*.desktop

%files
%defattr(-,root,root,-)
%defattr(0644,root,root,-)
%{_datadir}/%{name}
%{_datadir}/applications/%{name}.desktop
%{_datadir}/icons/hicolor/*/apps/%{name}.png
# >> files
%defattr(0755,root,root,-)
%{_bindir}/*
# << files
