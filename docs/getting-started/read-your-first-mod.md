# Read your first mod

> **For:** app developers · **Time:** fifteen minutes · **You need:** a ZIP library and a text parser

**In short**

- A `.mod` **is a ZIP**. Its metadata is [`mod.dat`](../guides/mod-dat.md), a `Key = Value` text file at the root.
- **Be tolerant**: ignore what you do not know, accept older mods, **never refuse a mod for a detail**.
- The [sample files](../../spec/examples/) and the [reference validator](../../validator/) tell you whether your reader behaves like everyone else's.

## 1. Open the archive safely

A `.mod` comes from the internet. Before extracting anything:

- reject entries with `..`, an absolute path or a drive letter;
- bound the number of entries, the total size and the compression ratio.

## 2. Read `mod.dat`

```python
def read_mod_dat(text):
    fields = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        fields[key.strip()] = value.strip()
    return fields
```

That is the whole grammar: UTF-8, one entry per line, any spacing around `=`, `#` for comments. Lists are
comma-separated. The keys are described in [`mod.dat`, key by key](../guides/mod-dat.md).

## 3. Decide what kind of mod it is

| You find | It is | What to do |
|---|---|---|
| `FormatVersion = 1` | A format 1 mod | Apply the rules of the [specification](../../spec/wild-life-mod-format-1.md) |
| No [`FormatVersion`](../guides/mod-dat.md#formatversion) | A *legacy* mod | Accept it. Missing or free-form values are "unknown" |
| `FormatVersion` higher than you know | A newer mod | Tell the player and read the metadata you understand. Install only if your reader understands the layout |

**Keep every key you do not know.** If you rewrite [`mod.dat`](../guides/mod-dat.md), write them back.

## 4. Use the metadata

| Key | Use |
|---|---|
| `ModID` | Recognise the same mod again: updates and duplicates. Only when it is a version 4 [UUID](../guides/mod-id-and-updates.md#how-to-get-one); otherwise treat it as empty. See [ModID and updates](../guides/mod-id-and-updates.md) |
| [`ModVersion`](../guides/mod-dat.md#modversion) | Compare `MAJOR.MINOR.PATCH` number by number |
| [`SupportedWLVersions`](../guides/mod-dat.md#supportedwlversions) | Compare known installed builds by exact equality. `All` matches every build. Warn about a known mismatch and let the player continue. See [Game builds](../guides/game-builds.md) |
| [`Dependencies`](../guides/mod-dat.md#dependencies), [`Incompatibilities`](../guides/mod-dat.md#incompatibilities) | Lists of `ModID`. Report what is missing or clashing |

## 5. Install

The game files are in **paks**, in the `Paks/` folder. Install them as they are, or unpack them if your application
needs the files: see [Installing mods](../guides/installing.md). A legacy mod may still carry loose files under
`WildLifeC/`.

Use the [pak rules](../../spec/wild-life-mod-format-1.md#33-pak-files) to check the version, compression names
and entry method indices. Format 1 accepts Oodle as its only compression codec and also accepts stored entries.
An unpacking tool needs Oodle support. Legacy packages may use earlier codecs such as Zlib.

Rule files are the `.txt` files in [`AutoMod/`](../guides/rule-files.md). Older mods keep them at the root: **read both places**.

## 6. Check your reader

The [sample files](../../spec/examples/) exercise package validation. Compare a validator's verdict and diagnostic
against [`expected.tsv`](../../spec/examples/expected.tsv) and the [reference validator](../../validator/).
For an installer, also check which assets and rules arrive in the library, then test installation, update and
removal with real mods.

---

**Next:** [Installing mods](../guides/installing.md) · **Also useful:** [Specification](../../spec/wild-life-mod-format-1.md)
