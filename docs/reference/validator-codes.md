# Validator messages

> **For:** mod creators and app developers

Every message of the [reference validator](../../validator/), what it means and how to fix it. The codes are stable
identifiers: an application can rely on them.

## Verdicts

| Verdict | Meaning |
|---|---|
| `valid` | Follows the format |
| `valid-with-warnings` | Follows the format; something deserves a look |
| `legacy` | No [`FormatVersion`](../guides/mod-dat.md#formatversion): an older mod, accepted by readers and held to no rule |
| `invalid` | Breaks a rule of the [specification](../../spec/wild-life-mod-format-1.md) |

## Errors

An error makes the mod `invalid`.

### The archive

| Code | Meaning | Fix |
|---|---|---|
| `not_a_zip` | The file is not a ZIP archive | Create it with a ZIP tool, then rename it to `.mod` |
| `unsafe_entry` | An entry has an absolute path, `..`, a drive letter, a backslash, is encrypted, or the archive expands to an unreasonable size | Rebuild the archive from a clean folder, without a password |
| `case_collision` | Two entries differ only by upper and lower case | Rename one of them |
| `missing_mod_dat` | No [`mod.dat`](../guides/mod-dat.md) at the top level | Zip the **content** of your folder, not the folder itself |
| `missing_wildlifec` | No file under `WildLifeC/` | Put your game files under `WildLifeC/`, at their path in the game |

### `mod.dat`

| Code | Meaning | Fix |
|---|---|---|
| `bad_encoding` | `mod.dat` is not UTF-8 | Save it as UTF-8 |
| `duplicate_key` | A key appears twice | Keep one |
| `mod_dat_missing_key` | A required key is missing or empty | Add it. Required: [`FormatVersion`](../guides/mod-dat.md#formatversion), [`ModName`](../guides/mod-dat.md#modname), [`ModVersion`](../guides/mod-dat.md#modversion), [`SupportedWLVersions`](../guides/mod-dat.md#supportedwlversions), [`Categories`](../guides/mod-dat.md#categories), and the [`Characters`](../guides/mod-dat.md#characters) key (its value may be empty) |
| `bad_format_version` | `FormatVersion` is not a whole number | Write `FormatVersion = 1` |
| `bad_mod_version` | `ModVersion` is not three numbers | Use `1.0.0` style |

### Forbidden content

| Code | Meaning | Fix |
|---|---|---|
| `contains_pak` | A `.pak`, `.utoc` or `.ucas` file is inside | Ship the [loose cooked files](glossary.md) instead |
| `contains_executable` | A program or a script is inside | Remove it |
| `contains_archive` | Another archive is inside | Remove it, or unpack its content into the mod |
| `contains_manager_state` | A file a mod manager writes for itself is at the root (`Enabled.dat`, `meta.json`, `Metadata.dat`…) | Remove it |
| `ships_row_datatable` | The mod ships a copy of one of the game's [shared tables](../../spec/wild-life-mod-format-1.md#31-merged-row-tables) | Remove it and describe your entries in a [rule file](../guides/rule-files.md) |

## Warnings

A warning never makes a mod invalid.

| Code | Meaning | What to do |
|---|---|---|
| `no_mod_id` | `ModID` is empty | Nothing, or generate a [UUID](../guides/mod-id-and-updates.md#how-to-get-one) once so applications can follow updates. See [ModID and updates](../guides/mod-id-and-updates.md) |
| `unconventional_mod_id` | `ModID` is not a version 4 UUID; readers ignore it | Replace it with a UUID |
| `unknown_build` | A name in [`SupportedWLVersions`](../guides/mod-dat.md#supportedwlversions) is not in the [public build list](../guides/game-builds.md#the-public-build-list) | Check the spelling against the [build list](../guides/game-builds.md) |
| `all_with_builds` | `All` is listed together with build names | Keep `All` alone, or only the build names |
| `unknown_category` | A value of [`Categories`](../guides/mod-dat.md#categories) is not known; readers treat it as `Other` | Use a [known category](../guides/mod-dat.md) |
| `no_rule_file` | The category normally needs a [rule file](../guides/rule-files.md) and there is none | Add the rule file, or change the category if the mod really is [assets-only](../../spec/wild-life-mod-format-1.md#32-mods-without-rule-files) |
| `rule_file_at_root` | A rule file is at the root of the archive. It is still read | Move it into `AutoMod/` |
| `rule_file_in_subfolder` | A `.txt` is neither directly in `AutoMod/` nor at the root: it is not read as a rule file | Move it directly into `AutoMod/` |
| `bad_reference` | An item of [`Dependencies`](../guides/mod-dat.md#dependencies) or [`Incompatibilities`](../guides/mod-dat.md#incompatibilities) is not a `ModID` | Use the other mod's `ModID` |
| `icon_name` | An icon is present under another name than `icon.jpg` | Rename or convert it to `icon.jpg` |
| `bom` | `mod.dat` starts with a byte order mark | Save it as UTF-8 without BOM |

## Notes

Information only.

| Code | Meaning |
|---|---|
| `legacy` | No [`FormatVersion`](../guides/mod-dat.md#formatversion): read as a legacy mod |
| `newer_format` | `FormatVersion` is higher than `1`; the file was checked as format 1 |
| `builds_not_checked` | The [public build list](../guides/game-builds.md#the-public-build-list) could not be reached, or `--offline` was used |

---

**Related:** [Publishing a mod](../guides/publishing.md) · [Validator](../../validator/)
