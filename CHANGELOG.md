# Changelog

Changes to the Wild Life Mod Format and to this repository.

The format has a version ([`FormatVersion`](docs/guides/mod-dat.md#formatversion)). While format 1 is a draft, its rules can still change; each draft is
listed here. Once format 1 is final, only additions that older readers can ignore will be made to it.

## Format 1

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
