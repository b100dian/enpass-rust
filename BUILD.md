# Building enpass-rust

## Layout

| Path | What it is | Output |
|------|------------|--------|
| `src/bin/enpass-rust.rs` | Command-line client | `enpass-rust` |
| `lite/` | The `enpass` library: opens and decrypts vaults. Linked statically into both the CLI and the GUI | rlib |
| `rpm/memvfs.c` | SQLite's in-memory VFS extension, plain C | `libmemvfs.so` |
| `rpm/enpass-rust.spec` | Sailfish OS package: CLI + `libmemvfs.so` | `enpass-rust-*.rpm` |
| `sailfishos/` | Silica GUI: Rust in `src/`, QML in `qml/` | `harbour-enpass` |
| `rpm/harbour-enpass.spec` | Sailfish OS package for the GUI. Requires `enpass-rust`, for `libmemvfs.so` | `harbour-enpass-*.rpm` |
| `sailfishos/rpm/harbour-enpass.spec` | Symlink to the above. OBS only looks in the root `rpm/`, Qt Creator next to the `.pro` | |
| `.github/workflows/ci.yml` | On a tag, attaches `vendor-<tag>.tar.xz` to the GitHub release | crates for offline (OBS) builds |

The root `Cargo.toml` is a workspace containing the CLI and `sailfishos/`.
`lite/` is excluded from it and used as a path dependency. There is one
`Cargo.lock`, so adding a dependency to the GUI also affects how the CLI is
vendored and built offline.

Generated and ignored by git:

- `target/`: cargo builds and the GUI RPM build
- `upstream/`: the CLI RPM build
- `vendor/`: output of `cargo vendor`
- `build-harbour-enpass*/`: Qt Creator shadow builds

## CLI on Linux

Needs Rust 1.75 or later, a C compiler, `pkg-config`, and SQLCipher with its
headers (Arch: `sqlcipher`; Debian: `libsqlcipher-dev`; Fedora:
`sqlcipher-devel`).

```sh
cargo build --release
./target/release/enpass-rust --vault /path/to/vault.json list
```

SQLCipher is linked dynamically, so it is needed at run time as well.

`--vault` takes one of:

- `vault.json` or `vault.enpassdb`, kept side by side in the same directory
- `vault.enpassdbsync`, the single-file sync format, which also needs `libmemvfs.so`

### libmemvfs.so

A `.enpassdbsync` file is a 0x400-byte JSON header followed by the database.
The CLI maps the file and opens the database from memory through this SQLite
extension, which it loads by name at run time:

```sh
gcc -g -fPIC -shared rpm/memvfs.c -o target/libmemvfs.so
LD_LIBRARY_PATH=target ./target/release/enpass-rust --vault vault.enpassdbsync list
```

The RPM installs it in the system library directory.

## Sailfish OS RPMs

`sfdk` is in the Sailfish SDK's `bin` directory, e.g. `~/SailfishOS/bin/sfdk`.
Pick a target once:

```sh
sfdk tools list
sfdk config target=SailfishOS-<version>-<arch>     # aarch64, armv7hl or i486
```

Then build the CLI from the repository root, and the GUI from `sailfishos/`:

```sh
sfdk -c specfile=rpm/enpass-rust.spec build    # enpass-rust
(cd sailfishos && sfdk build)                  # harbour-enpass
```

The root `rpm/` has two specs, so `sfdk` has to be told which one to use there.

RPMs go to `RPMS/`, or to `<output-prefix>/<target>/` if `output-prefix` is set
in `sfdk config`. The version comes from the latest git tag, not from the spec.

`sfdk` installs the `BuildRequires` in a snapshot of the target, and cargo
downloads the crates, so these builds need network access.

### How the GUI build works

1. `%qmake5` and `make` run on `harbour-enpass.pro`. It uses `sailfishapp_qml`,
   so this only installs the QML, icon, desktop file and translations. It
   compiles no code.
2. The spec then runs `cargo build --release --features sailfishos`, with
   `QMAKE` set so that `qmetaobject` finds Qt.
3. `%install` copies the binary from the workspace's `target/<triple>/release/`.

The main crates are `qmetaobject` (Rust/Qt bindings), `sailors` from
[sailo-rs](https://gitlab.com/whisperfish/sailo-rs) (libsailfishapp bindings)
and [qmeta-async](https://gitlab.com/rubdos/qmeta-async) (tokio on the Qt event
loop). The last two are git dependencies pinned in `Cargo.lock`.

The user interface is behind the `sailfishos` feature, which needs
libsailfishapp. Build and run the GUI through the SDK, not on desktop Linux.

In Qt Creator, open `sailfishos/harbour-enpass.pro`. It runs the same spec.

## Offline builds (OBS)

OBS has no network, so both specs unpack `vendor-<version>.tar.xz`
(`Source1`), point cargo at it, and build with `--offline`. This part of the
specs is only active where `%sailfishos_version` is defined, which is the case on
OBS but not in the SDK targets.

Each RPM is its own OBS package, using the `tar_git` service on this repository.
The package name selects the spec in `rpm/`, so they must be called exactly
`enpass-rust` and `harbour-enpass`. Keep them in the same project, because the
GUI needs the CLI package at install time.

To release a version:

1. Create a GitHub release with a new tag, e.g. `0.3.1`. CI runs `cargo vendor`
   on the tag and uploads the tarball to the release. If you push the tag first,
   the upload fails until the release exists.
2. Wait for `vendor-<tag>.tar.xz` to appear there.
3. Let OBS build exactly that tag. `tar_git` takes the version from it, and the
   specs download the tarball by version. Any later commit gets a suffix like
   `+master.<date>`, for which there is no tarball.

To create the tarball by hand:

```sh
cargo vendor --locked
tar -cJf vendor-<version>.tar.xz vendor/
```

To try the offline mode in the SDK, define the macro yourself, with `vendor/`
present and the source replacement described below in `.cargo/config`:

```sh
sfdk -c specfile=rpm/enpass-rust.spec build -- --define 'sailfishos_version 50100'
```

## Changing dependencies

- **Native library** (a `-sys` crate, or anything using `pkg-config`): add its
  `-devel` package as a `BuildRequires` in every spec that links it. Both
  packages link `lite/`, so both need what `lite/` needs, e.g.
  `BuildRequires: sqlcipher-devel`.
- **Git dependency**: add a source replacement for it to the cargo config in the
  `%prep` section of both specs in `rpm/`, even if only the GUI uses it.
  `cargo vendor` prints the exact lines, for example:

  ```toml
  [source."git+https://gitlab.com/rubdos/qmeta-async.git"]
  git = "https://gitlab.com/rubdos/qmeta-async.git"
  replace-with = "vendored-sources"
  ```

- **`[patch]` sections** only work in the root `Cargo.toml`. Cargo ignores them
  in `sailfishos/Cargo.toml`, with a warning.
- **Rust version**: crates must build with the Rust version in the Sailfish
  target, which is usually much older than the current stable.

## Troubleshooting

**`Multiple RPM SPEC files found`**: `sfdk build` in the root needs
`-c specfile=rpm/enpass-rust.spec`.

**`cannot find -l<library>`**: a missing `BuildRequires`. It can stay hidden,
because packages installed by other builds remain in the SDK snapshot. To check
a spec against a clean one, run `sfdk build-requires reset` and build again.

**`failed to get <crate>` ... `you are in the offline mode`**: a git dependency
without a source replacement, or a vendor tarball older than `Cargo.lock`.

**`Could not resolve host`** during `sfdk build`: a network problem in the build
engine, not in the project. It uses the host's DNS servers. Try again.

**`output filename collision`**, or cargo panicking on a rebuild with
`assertion failed: mtimes.insert(...)`: two crate types produce the same file.
`lib` and `rlib` are the same, so list only one of them in `crate-type`.

**`openssl-sys` rejects the OpenSSL version**: the host's OpenSSL is newer than
the locked crate supports. Only the GUI depends on it, so on desktop Linux build
just the CLI with `cargo build -p enpass-rust`.

**`Need memvfs.c extension`**, then `file is not a database`: the CLI could not
load `libmemvfs.so`. See [above](#libmemvfsso). Without the first message,
`file is not a database` usually means a wrong password.
