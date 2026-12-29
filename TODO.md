# TODO

## 0. Add labels to fields and copy to clipboard

Fields are currently shown by type, which works for username, password and other
common types. Custom fields have labels that are needed to tell them apart
(e.g. SSN vs TIN).

- [ ] Return `label` from `dump()` next to the type, and show the type if it is empty.
- [ ] Decide whether the CLI prints labels too.

For the app to be usable, field values also need to be copyable. In the CLI,
the Terminal app already allows this.

- [ ] Tap a field to copy its value. For TOTP, copy only the code.
- [ ] Decide whether to clear the clipboard after a while.

## 1. Merge the specs

Build the CLI and the GUI from one spec, with `harbour-enpass` as a subpackage,
instead of `rpm/enpass-rust.spec` and `sailfishos/rpm/harbour-enpass.spec`.

- One version, one vendor tarball and one offline setup. Today only the CLI spec
  can build offline, so the GUI can't be built on OBS.
- The GUI build has to use the unpacked source, not `%{_sourcedir}/../`.
- The next OBS release needs a new tag and a matching `Version:`. The existing
  vendor tarballs (up to 0.2.1) don't contain the GUI's crates.

## 2. Pass Harbour validation

Run the validator inside the SDK build engine:

```sh
rpmvalidation -t SailfishOS-<version>-<arch>.default harbour-enpass-*.rpm
```

It reports these errors:

- [ ] `libQt5Widgets.so.5` is not allowed. Nothing uses it: `qmetaobject`'s unused
      `QmlEngine` creates a `QApplication`, and `qttypes` always links Widgets.
      Either make that optional upstream (`QGuiApplication` in `QmlEngineHolder`),
      or run `patchelf --remove-needed` on the binary.
- [ ] `libsqlcipher.so.0` is not allowed. Build SQLCipher into the app.
- [ ] `Requires: enpass-rust` is not allowed. It is there for `libmemvfs.so`:
      compile `memvfs.c` into the app, or ship the library in the app's own
      directory.
- [ ] `Requires: openssl` is not allowed.
- [ ] The binary must export `main()`.
- [ ] Icons: only 512x512 is there. It wants 86x86, 108x108, 128x128 and 172x172.
- [ ] The version may only contain digits and periods, so build from a tag.

And one warning worth fixing: `X-Nemo-Application-Type` in the desktop file should
be `silica-qt5`.
