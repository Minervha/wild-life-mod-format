# Validator messages

> **For:** mod creators and app developers

Every message of the [reference validator](../../validator/), what it means and how to fix it. The codes are stable
identifiers: an application can rely on them.

## Verdicts

| Verdict | Meaning |
|---|---|
| `valid` | Follows the format |
| `valid-with-warnings` | Follows the format; something deserves a look |
| `legacy` | Readable ZIP and root `mod.dat`, with no [`FormatVersion`](../guides/mod-dat.md#formatversion) |
| `invalid` | Format violation, archive read failure or validator resource limit |
| `unsupported-format` | Declares a newer format. This tool cannot check its package rules |

## Errors

An error makes the mod `invalid`.

### The archive

| Code | Meaning | Fix |
|---|---|---|
| `not_a_zip` | The file is not a readable ZIP archive | Create it with a ZIP tool, then rename it to `.mod` |
| `archive_unreadable` | An entry or the archive itself could not be read | Check file access and rebuild the archive if damaged |
| `unsafe_entry` | An unsafe path, encryption or validator resource limit prevents inspection | Rebuild the archive from a clean folder, without a password |
| `unsupported_zip_volume` | An entry belongs to another ZIP volume | Rebuild a single ZIP archive |
| `unsupported_zip_compression` | An entry uses a compression method outside format 1 | Use stored or deflate compression |
| `duplicate_entry` | Multiple entries name the same path | Keep one entry for the path |
| `case_collision` | Two entries differ only by upper and lower case | Rename one of them |
| `missing_mod_dat` | No [`mod.dat`](../guides/mod-dat.md) at the top level | Zip the **content** of your folder, not the folder itself |
| `missing_pak` | No `.pak` in the `Paks/` folder | Pack your game files into a pak and put it in `Paks/`. See [Create your first mod](../getting-started/create-your-first-mod.md) |
| `bad_icon` | `icon.jpg` has no readable JPEG frame and scan | Export the picture as JPEG |

### Paks

| Code | Meaning | Fix |
|---|---|---|
| `unsupported_pak_version` | A recognised pak version (V8A or V9) is excluded from format 1 | Unpack and repack with V11/Oodle |
| `unsupported_pak_compression` | A pak declares a codec other than Oodle or an entry refers to an absent or invalid compression slot | Unpack and repack with `repak pack --version V11 --compression Oodle` |
| `pak_unreadable` | A pak cannot be listed. The footer, supported version, index layout, checksum or entry offsets could be wrong | Rebuild it with UnrealPak or `repak pack --version V11 --compression Oodle` |
| `encrypted_pak` | A pak, or files in it, are encrypted | Rebuild it without encryption |
| `empty_pak` | A pak holds no file | Rebuild it from your game files |
| `pak_outside_wildlifec` | A file in a pak is not under `WildLifeC/` | Pack only the `WildLifeC/` folder, with the mount point `../../../` |

### `mod.dat`

| Code | Meaning | Fix |
|---|---|---|
| `bad_encoding` | `mod.dat` is not UTF-8 | Save it as UTF-8 without BOM |
| `bom` | A format 1 `mod.dat` starts with a byte order mark | Save it as UTF-8 without BOM |
| `bad_mod_dat_line` | A nonempty line is neither a comment nor a key and value | Write `Key = Value` with a nonempty key or start the line with `#` |
| `duplicate_key` | A key appears twice | Keep one |
| `mod_dat_missing_key` | A required field is missing or empty in an archive that declares format 1 | Add the [required field](../../spec/wild-life-mod-format-1.md#41-keys). The `Characters` key can have an empty value |
| `bad_format_version` | `FormatVersion` is not a positive decimal integer without leading zeros | Write `FormatVersion = 1` |
| `bad_mod_version` | `ModVersion` is not three numbers | Use `1.0.0` style |
| `empty_list` | A required list field contains only spaces and separators | Write at least one item |
| `all_with_builds` | `All` appears alongside other items in `SupportedWLVersions` | Keep `All` alone, or list the exact build names |
| `all_with_characters` | `All` appears alongside other items in `Characters` | Keep `All` alone, or list the character names |

### Forbidden content

| Code | Meaning | Fix |
|---|---|---|
| `contains_loose_files` | Game files are in the archive outside a pak (a `WildLifeC/` folder) | Pack them into the mod's pak |
| `pak_outside_paks_folder` | A `.pak` is not directly in `Paks/` | Move it into `Paks/` |
| `contains_iostore` | A `.utoc` or `.ucas` file is inside | Ship a `.pak` instead |
| `contains_executable` | A program or a script is inside | Remove it |
| `contains_archive` | Another archive is inside, in the mod or in a pak | Remove it, or put its content in the mod's pak |
| `contains_manager_state` | A file a mod manager writes for itself is in the archive or a pak (`Enabled.dat`, `meta.json`, `Metadata.dat`…) | Remove it |
| `ships_row_datatable` | The mod ships a copy of one of the game's [shared tables](../../spec/wild-life-mod-format-1.md#31-merged-row-tables) | Remove it and describe your entries in a [rule file](../guides/rule-files.md) |

## Warnings

A warning never makes a mod invalid.

| Code | Meaning | What to do |
|---|---|---|
| `no_mod_id` | `ModID` is empty | Nothing, or generate a [UUID](../guides/mod-id-and-updates.md#how-to-get-one) once so applications can follow updates. See [ModID and updates](../guides/mod-id-and-updates.md) |
| `unconventional_mod_id` | `ModID` is not a version 4 UUID; readers ignore it | Replace it with a UUID |
| `unknown_build` | A name in [`SupportedWLVersions`](../guides/mod-dat.md#supportedwlversions) is not in the [public build list](../guides/game-builds.md#the-public-build-list) | Check the spelling against the [build list](../guides/game-builds.md) |
| `unknown_category` | A value of [`Categories`](../guides/mod-dat.md#categories) is not known; readers treat it as `Other` | Use a [known category](../guides/mod-dat.md) |
| `no_rule_file` | The category normally needs a [rule file](../guides/rule-files.md) and there is none | Add the rule file, or change the category if the mod really is [assets-only](../../spec/wild-life-mod-format-1.md#32-mods-without-rule-files) |
| `rule_file_at_root` | A rule file is at the root of the archive. It is still read | Move it into `AutoMod/` |
| `rule_file_in_subfolder` | A `.txt` is neither directly in `AutoMod/` nor at the root: it is not read as a rule file | Move it directly into `AutoMod/` |
| `bad_reference` | An item of [`Dependencies`](../guides/mod-dat.md#dependencies) or [`Incompatibilities`](../guides/mod-dat.md#incompatibilities) is not a `ModID` | Use the other mod's `ModID` |
| `icon_name` | An image named like an icon will be ignored | Export the icon as `icon.jpg` |
| `icon_dimensions` | The JPEG falls outside the recommended dimensions | Use a square image of at least 512 × 512 pixels |

## Notes

Information only.

| Code | Meaning |
|---|---|
| `legacy` | No [`FormatVersion`](../guides/mod-dat.md#formatversion): read as a legacy mod |
| `newer_format` | `FormatVersion` is higher than `1`. The package was not checked against format 1 |
| `several_paks` | The mod has more than one pak; one per mod is recommended |
| `builds_not_checked` | The [public build list](../guides/game-builds.md#the-public-build-list) could not be reached, or `--offline` was used |

---

**Related:** [Publishing a mod](../guides/publishing.md) · [Validator](../../validator/)
