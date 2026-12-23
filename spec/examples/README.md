# Sample files

Small mods that each show one case of the format. They are structural samples: the paks are real Unreal Engine paks, but
they and the [rule files](../../docs/guides/rule-files.md) hold placeholders. These mods do nothing in the game.

Use them to check a package validator. [`expected.tsv`](expected.tsv) lists each verdict and the expected diagnostic
code where applicable. These samples do not test what an installer puts in the game.

## Read them without unzipping

Three valid samples are also available as plain folders in [`unpacked/`](unpacked/):

| Folder | Shows |
|---|---|
| [`unpacked/valid-minimal/`](unpacked/valid-minimal/) | The smallest mod without any warning |
| [`unpacked/valid-full/`](unpacked/valid-full/) | Every key of [`mod.dat`](../../docs/guides/mod-dat.md), an icon, a [rule file](../../docs/guides/rule-files.md) |
| [`unpacked/valid-assets-only/`](unpacked/valid-assets-only/) | A mod without rule file |

## The files

| File | Expected verdict | Shows |
|---|---|---|
| `valid-minimal.mod` | valid | Required keys and a [`ModID`](../../docs/guides/mod-id-and-updates.md) |
| `valid-full.mod` | valid | Every key, with an icon |
| `valid-all-builds.mod` | valid | `SupportedWLVersions = All` |
| `valid-unknown-key.mod` | valid | A key the format does not define: ignored, never an error |
| `valid-assets-only.mod` | valid | No [rule file](../../docs/guides/rule-files.md), category `Other` |
| `warning-unknown-build.mod` | valid-with-warnings | A [build name](../../docs/guides/game-builds.md) that is not in the public list |
| `warning-outfit-without-rules.mod` | valid-with-warnings | An outfit without its rule file |
| `warning-rules-at-root.mod` | valid-with-warnings | A rule file at the root instead of `AutoMod/`: still read |
| `warning-no-mod-id.mod` | valid-with-warnings | An empty `ModID` |
| `warning-unconventional-mod-id.mod` | valid-with-warnings | A `ModID` that is not a [UUID](../../docs/guides/mod-id-and-updates.md#how-to-get-one) |
| `legacy-no-format-version.mod` | legacy | An older mod, without [`FormatVersion`](../../docs/guides/mod-dat.md#formatversion), its rule file at the root |
| `invalid-loose-files.mod` | invalid | Game files outside a pak |
| `invalid-pak-outside-folder.mod` | invalid | A pak at the root instead of `Paks/` |
| `invalid-encrypted-pak.mod` | invalid | An encrypted pak |
| `invalid-row-datatable.mod` | invalid | A copy of a shared game table, inside the pak |
| `invalid-bad-mod-version.mod` | invalid | `ModVersion = v1` |
| `invalid-missing-key.mod` | invalid | No [`ModVersion`](../../docs/guides/mod-dat.md#modversion) |
| `invalid-missing-mod-dat.mod` | invalid | No [`mod.dat`](../../docs/guides/mod-dat.md) |
| `invalid-manager-state.mod` | invalid | `Enabled.dat` left in the archive |
| `invalid-missing-pak.mod` | invalid | No pak in `Paks/` |
| `invalid-v8a-zlib.mod` | invalid | V8A pak with Zlib |
| `invalid-v8a-raw.mod` | invalid | Uncompressed V8A pak |
| `valid-v8b.mod` | valid | V8B pak with the four-byte compression field |
| `valid-v8b-oodle.mod` | valid | V8B pak with Oodle, made with repak |
| `valid-v10-oodle.mod` | valid | V10 pak with Oodle, made with repak |
| `valid-v11-stored.mod` | valid | Uncompressed V11 pak |
| `valid-v11-unencoded.mod` | valid | V11 with a stored, unencoded entry in the index |
| `invalid-v8b-zlib.mod` | invalid | V8B pak with Zlib |
| `invalid-v10-zlib.mod` | invalid | V10 pak with Zlib |
| `invalid-v11-zlib.mod` | invalid | V11 pak with Zlib |
| `invalid-pak-unused-codec.mod` | invalid | An additional Gzip slot in the footer, unused by the entries |
| `invalid-pak-codec-name.mod` | invalid | The compression name is `oodle` instead of `Oodle` |
| `invalid-v8b-compression-index.mod` | invalid | An entry's sequential compression index exceeds the footer table |
| `invalid-v10-compression-index.mod` | invalid | An encoded entry's compression index exceeds the footer table |
| `invalid-v11-empty-compression-slot.mod` | invalid | An encoded entry refers to an empty compression slot |
| `invalid-v11-unencoded-compression-index.mod` | invalid | An unencoded entry's compression index is invalid |
| `legacy-zlib-pak.mod` | legacy | No format version, an older archive carrying V11/Zlib |
| `invalid-v9.mod` | invalid | Uncompressed V9 pak, even with its frozen flag off |
| `invalid-v9-zlib.mod` | invalid | V9 pak with Zlib |
| `valid-v10.mod` | valid | V10 pak with a full directory index |
| `invalid-mixed-pak-versions.mod` | invalid | A mod combining V11 and V9 paks |
| `legacy-v8a-pak.mod` | legacy | No format version, an older archive carrying V8A |
| `legacy-v9-pak.mod` | legacy | No format version, an older archive carrying V9 |
| `invalid-fake-icon.mod` | invalid | Text in place of a JPEG |
| `invalid-bom.mod` | invalid | A BOM in format 1 metadata |
| `invalid-mixed-builds.mod` | invalid | `All` together with a build name |
| `invalid-mixed-characters.mod` | invalid | `All` together with a character name |
| `invalid-empty-categories.mod` | invalid | A category list containing only separators |
| `invalid-metadata-line.mod` | invalid | A line missing the key-value separator |
| `invalid-format-version.mod` | invalid | `FormatVersion = 0` |
| `invalid-format-version-colon.mod` | invalid | `FormatVersion: 1` is an explicit malformed declaration |
| `invalid-format-version-bare.mod` | invalid | A bare `FormatVersion` declaration |
| `invalid-format-version-space.mod` | invalid | A declaration missing its equals sign |
| `invalid-format-version-colon-equals.mod` | invalid | A colon incorrectly included in the key |
| `legacy-format-version-note.mod` | legacy | Comments about the format and unrelated keys are not declarations |
| `invalid-zip-compression.mod` | invalid | ZIP entries using Bzip2 |
| `unsupported-future-format.mod` | unsupported-format | `FormatVersion = 2` with a layout that a format 1 validator cannot check |
| `warning-tattoo-without-rules.mod` | valid-with-warnings | A tattoo with no rule file |
| `valid-props.mod` | valid | A [Sandbox prop](../../docs/guides/rule-files.md#props), category `Prop`, no character |
| `invalid-props-datatable.mod` | invalid | A copy of the props table, inside the pak, next to a rule file |

Each message is explained in [Validator messages](../../docs/reference/validator-codes.md).

## Regenerating

The files are generated by [`build_examples.py`](build_examples.py). The compressed pak examples are made with
repak 0.2.3 built with Oodle support and its runtime library. For example, with repak available on `PATH`:

```
python spec/examples/build_examples.py --repak repak
python validator/test_examples.py
```

If the executable is elsewhere, pass its full path. The validator and tests on existing samples need only Python.
