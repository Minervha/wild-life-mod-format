# Reference validator

Checks the package and metadata of a `.mod` against Format 1. Test the assets and AutoMod rules in a
compatible manager and in the game to establish that they work.

```
python wlmod_validate.py MyMod.mod            # one or more files
python wlmod_validate.py MyMod.mod --json     # machine-readable
python wlmod_validate.py MyMod.mod --offline  # skip the public build list
```

Python 3.9 or later, standard library only. The command exits with `1` if any file is invalid, `2` if any file
declares an unsupported format and none is invalid, and `0` otherwise.

| Verdict | Meaning |
|---|---|
| `valid` | Follows the format. |
| `valid-with-warnings` | Follows the format; something deserves a look (unknown build, missing [rule file](../docs/guides/rule-files.md), no [`ModID`](../docs/guides/mod-id-and-updates.md)…). |
| `legacy` | Older archive with a readable root `mod.dat` and no [`FormatVersion`](../docs/guides/mod-dat.md#formatversion). |
| `invalid` | A format violation, a read error or a validator resource limit. See the diagnostic code. |
| `unsupported-format` | The declared format is newer than 1. The format 1 rules were skipped. |

By default the validator downloads the [public list of game builds](../docs/guides/game-builds.md#the-public-build-list) to check [`SupportedWLVersions`](../docs/guides/mod-dat.md#supportedwlversions). Without network,
or with `--offline`, that single check is skipped and reported as a note. `All` requires no online check.

The validator reads pak indexes and JPEG headers. It does not decode all pak payloads, validate rule semantics
or render images. Its limits are 20,000 ZIP entries, 8 GiB total declared uncompressed ZIP size, a 200:1 overall
expansion ratio, 1 MiB for `mod.dat`, 20 MiB for `icon.jpg` and 64 MiB per pak index.

For format 1, the accepted pak versions are V8B, V10 and V11. New packages should use V11/Oodle.
`unsupported_pak_version` is returned for V8A or V9. `unsupported_pak_compression` is returned if the
compression name slots declare another codec or if an entry references an invalid slot. Uncompressed
entries are accepted. The validator checks the indices without an Oodle library. Its result does not
prove the payload can be decoded.

## For app developers

`test_examples.py` runs the validator on every [sample file](../spec/examples/) and compares the result with
[`expected.tsv`](../spec/examples/expected.tsv). Run your package validator against the same files. In an
installer, exercise the files and rules it keeps and any installation policy it applies.

Every message is explained in [Validator messages](../docs/reference/validator-codes.md). Error and warning codes are
stable identifiers. If the validator and the [specification](../spec/wild-life-mod-format-1.md) disagree, the specification is right: please open an
issue.
