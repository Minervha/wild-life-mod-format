# Changelog

Changes to the Wild Life Mod Format and to this repository.

The format has a version ([`FormatVersion`](docs/guides/mod-dat.md#formatversion)). Its prototype drafts and
approved revisions are recorded here. Optional additions may be made within the approved Format 1.
Incompatible changes require a new format version.

## Format 1

### New website address — 2026-12-30

- Minervha moved to `minervha.net`. The build list, the game data tables, the examples and the reference validator use it.
- Package rules are unchanged. Existing mods stay valid, including those whose `ModURL` points to `minervha.shop`.

### Sandbox props revision — 2026-12-23

- `DT_SandboxProps` joins the [merged row tables](spec/wild-life-mod-format-1.md#31-merged-row-tables) a mod must not ship. A format 1
  mod that contains it was valid and is now refused with `ships_row_datatable`: describe its props in a rule file.
- New [category](docs/guides/mod-dat.md#categories) `Prop`. Readers that do not know it treat it as `Other`.
- The [`Props` variant](docs/guides/rule-files.md#props) of WLMM rule files is documented. The format does not define the content of rule files.
- Two sample files: `valid-props.mod` and `invalid-props-datatable.mod`.

### Documentation clarification — 2026-12-19

- Clarified that the approved Oodle revision is Format 1 and future incompatible changes require a new format version. Package rules and validator behaviour are unchanged.

### Oodle revision — 2026-12-19

- Following Lucky's feedback, Oodle is the only permitted compression codec inside Format 1 paks. Writers
  should use V11/Oodle. Uncompressed entries are valid.
- The reference validator checks compression names and entry method indices for V8B, V10 and V11 and reports
  `unsupported_pak_compression` for disallowed codecs or invalid method indices. Real repak samples cover Oodle,
  Zlib, stored entries, and invalid index references.
- Minervha retained `FormatVersion = 1` for the revision. Repack the previous Format 1 Zlib archives and
  keep their `ModID`. Packages without `FormatVersion` remain legacy, including those using Zlib internally.

### Approved — 2026-12-18

- Minervha approved the draft 7 convention, with `FormatVersion = 1`. The package rules are unchanged.
- The reference validator and sample files cover the approved rules.
- The validator rejects malformed explicit `FormatVersion` declarations, including missing equals signs,
  with `bad_format_version`. Packages without the key remain legacy.

### Draft 7 — 2026-12-17

- Format 1 accepts only V8B, V10 and V11 paks. V11 is recommended for new packages.
- Tests on Wild Life build `2026.09.25_Shipping_Full_Build_1` confirmed loading of the same mod with V8B,
  V10 and V11. V8A was ignored and V9 caused a startup crash. The validator rejects these variants with
  `unsupported_pak_version`.
- `FormatVersion = 1` and the handling of legacy archives remain as defined in the previous draft.

### Draft 6 — 2026-12-17

- The prototype keeps `FormatVersion = 1` across drafts. Published legacy mods without that key keep their layout.
- The validator distinguishes V8A and V8B and checks pak index checksums. The examples exercise V8A with Zlib,
  plus V8B, V9, V10 and V11.
- The validator checks ZIP compression, the JPEG header, metadata syntax and list rules. It reports an unknown
  future format separately and identifies itself when fetching the public build list.
- The guides separate package checks, manager support and tests in the game. `Tattoo` is a recognised category.

### Draft 5 — 2026-12-17

- **Game files travel in paks**, directly in a `Paks/` folder, and only there. Requested by Lucky. Loose files under
  `WildLifeC/` are no longer allowed in a format 1 mod; legacy mods keep them.
- A pak must be version 8 to 11, unencrypted, with its full directory index, and hold only files under `WildLifeC/`.
- The validator reads the index of each pak: the shared tables stay forbidden inside a pak.

### Draft 4 — 2026-12-17

- Rule files (`.txt`) now go in an [`AutoMod/`](docs/guides/rule-files.md) folder instead of the root of the archive. Requested by Lucky, the
  author of [WLMM](https://github.com/Lucky-ImF/WLMM): a mod can carry more than a hundred of them.
- Readers must accept both places. Rule files at the root of a format 1 mod are a warning, never a refusal, and older
  mods are not affected.

### Draft 3 — 2026-12-17

- [`ModID`](docs/guides/mod-id-and-updates.md) is now a random [UUID](docs/guides/mod-id-and-updates.md#how-to-get-one) (version 4) and is **optional**. It replaces the readable `author.mod-name` form,
  which could not be unique without a central registry.
- A `ModID` that is not a UUID is ignored instead of refused.
- Readers must not refuse to install a mod because of its `ModID`.
- New rule on updates and trust: accept an update only from the source the mod came from.

### Draft 2 — 2026-12-16

- Rule files (`.txt`) are optional. A mod without any is *[assets-only](spec/wild-life-mod-format-1.md#32-mods-without-rule-files)*.
- No `.collection` file in the format.

### Draft 1 — 2026-12-16

- First written version: container, layout, [`mod.dat`](docs/guides/mod-dat.md) grammar and keys, reader rules, [game builds](docs/guides/game-builds.md).

## Repository

- 2026-12-17 — File explorer illustrations of the structure of a mod; prompts for AI coding agents.
- 2026-12-17 — Plain-language introduction "What is a `.mod`?".
- 2026-12-17 — Documentation reorganised: getting started, guides, reference, glossary, FAQ.
- 2026-12-16 — Reference validator and sample files.
