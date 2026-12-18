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
| `valid-v8b-zlib.mod` | valid | V8B pak with Zlib |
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
| `invalid-zip-compression.mod` | invalid | ZIP entries using Bzip2 |
| `unsupported-future-format.mod` | unsupported-format | `FormatVersion = 2` with a layout that a format 1 validator cannot check |
| `warning-tattoo-without-rules.mod` | valid-with-warnings | A tattoo with no rule file |

Each message is explained in [Validator messages](../../docs/reference/validator-codes.md).

## Regenerating

The files are generated: change [`build_examples.py`](build_examples.py), then

```
python spec/examples/build_examples.py
python validator/test_examples.py
```
