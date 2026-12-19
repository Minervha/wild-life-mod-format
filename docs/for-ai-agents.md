# For AI agents

> **For:** anyone who builds a mod or an application with the help of an AI coding agent

**In short**

- Give your agent **one of the prompts below**. It points the agent at the [specification](../spec/wild-life-mod-format-1.md) and tells it how to check its work.
- The first prompt is for building or adapting an application. The second is for packaging a mod.
- The [sample files](../spec/examples/) and the [validator](../validator/) check packaging and metadata. Use real
  content to test installation and behaviour in the game.

> **Format 1 is approved by Minervha.** Record the repository commit you use. Check that the release of
> your target manager supports this layout before distributing Format 1 mods.

## Why a prompt

An AI agent writes plausible code quickly, and guesses what it does not know. A file format is exactly where a
guess goes wrong: a key spelled differently, a rule made stricter than the convention, a mod refused for a detail.
These prompts make the agent read the convention first and verify against the same [sample files](../spec/examples/) every
implementation uses.

## Prompt 1 — build or adapt an application

Copy it as is, then add what your application does.

```text
You are working on an application that reads, installs or distributes Wild Life mods.
It must conform to the Wild Life Mod Format, the open convention for .mod files.

Before writing any code, read these, in this order:
1. The specification (the only normative text):
   https://raw.githubusercontent.com/Minervha/wild-life-mod-format/main/spec/wild-life-mod-format-1.md
2. The guide for application developers:
   https://raw.githubusercontent.com/Minervha/wild-life-mod-format/main/docs/getting-started/read-your-first-mod.md
3. Installing mods, game builds, ModID and updates:
   https://github.com/Minervha/wild-life-mod-format/tree/main/docs/guides
Record the same repository commit for the specification, guides, samples and validator.

Rules you must not break:
- A .mod is a ZIP archive. Treat it as untrusted: reject entries with "..", absolute paths or drive
  letters, and bound entry count, total size and compression ratio.
- mod.dat is UTF-8 without BOM, one "Key = Value" per line, "#" for comments, comma-separated lists.
  Accept any spacing around "=". Write "Key = Value" with one space on each side.
- Ignore keys you do not know, and keep them when you rewrite mod.dat.
- No FormatVersion means a legacy mod: accept it, do not hold it to the format 1 rules.
- ModID is an optional version 4 UUID. If it is empty or not a UUID, treat it as absent.
  Never refuse to install a mod because of its ModID.
- SupportedWLVersions lists exact game build names, or "All" on its own. Compare known builds by exact equality.
  Warn if the known installed build is absent from the list. Keep the build unknown if detection is ambiguous.
- Game files are in .pak files directly in Paks/ (match the folder name in any case). Format 1
  allows Unreal Engine pak versions V8B, V10 and V11. Writers should use V11. Every pak must
  be unencrypted, with its full directory index, holding only files under WildLifeC/.
  Oodle is the only allowed pak compression codec. Uncompressed entries are allowed. Validate the
  declared compression slots and entry method indices (sequential, encoded and unencoded). Reject
  V8A, V9, Zlib and other codecs in format 1. Check both version and compression before installing
  a pak directly. An unpacking tool must support Oodle.
- Legacy mods (no FormatVersion) may still carry loose files under WildLifeC/ or paks using Zlib: accept them.
- Rule files are the .txt files directly in AutoMod/ (match the folder name in any case). Also read
  .txt files at the root: older mods keep them there.
- Rule files are optional. A mod without any is assets-only: install its paks and change no
  shared game table.
- A mod must never ship the game's shared row tables (specification, section 3.1).
- Same ModID and a higher ModVersion identify an update candidate. A ModID can be copied.
  Prefer the original source or a library that binds each ModID to its first publisher's account.
- Never write your own state (enabled, load order) into a .mod.

How to prove your work:
- Download the sample files and expected.tsv:
  https://github.com/Minervha/wild-life-mod-format/tree/main/spec/examples
- If your application validates packages, run the samples against its validator and assert the
  listed verdict and diagnostic code. For an installer, test the actual files and rules kept,
  handling of warnings, and preservation of unknown keys on export.
- Compare your behaviour with the reference validator:
  https://github.com/Minervha/wild-life-mod-format/tree/main/validator

- Test install, update and removal with real mods. In the game, confirm that two mods adding
  entries coexist and that removing one leaves the other working.

Explain any implementation policy the specification leaves open, such as resource limits or
how to resolve conflicting assets and rules.
```

## Prompt 2 — package a mod

```text
You are helping me package a Wild Life mod as a .mod file that conforms to the
Wild Life Mod Format.

Read first:
1. https://raw.githubusercontent.com/Minervha/wild-life-mod-format/main/docs/getting-started/create-your-first-mod.md
2. https://raw.githubusercontent.com/Minervha/wild-life-mod-format/main/docs/guides/mod-dat.md
3. The specification, for anything the guides do not cover:
   https://raw.githubusercontent.com/Minervha/wild-life-mod-format/main/spec/wild-life-mod-format-1.md

Use the same repository commit for the guides and validator. Verify the archive using a release of the
target mod manager that supports Format 1.

What to produce:
- A ZIP archive renamed to .mod, with mod.dat at its top level and my cooked game files packed in
  one pak, Paks/<ModName>_P.pak, at the exact path they have in the game under WildLifeC/.
  Make the pak with repak (repak pack --version V11 --compression Oodle) or UnrealPak configured to
  write a conforming Oodle pak. Use V11 where possible (V8B and V10 are also allowed). Uncompressed
  entries are permitted, Oodle is the only accepted pak compression codec. No encryption, full
  directory index, mount point ../../../.
- A mod.dat in UTF-8 without BOM with: FormatVersion = 1, ModID, ModName, ModAuthor, ModVersion,
  SupportedWLVersions, ModURL, Categories, Characters, Dependencies, Incompatibilities.

Rules:
- ModID: generate one random version 4 UUID and tell me to keep it for every later version.
  If I already have one, reuse it. Never copy it from another mod.
- ModVersion: three numbers, for example 1.0.0. Higher than my previous release.
- SupportedWLVersions: only build names I confirm I tested, copied exactly from
  https://minervha.shop/api/datatables/manifest . Do not guess. Use "All" only if I say so.
- Categories and Characters: use the values listed in the mod.dat guide. Ask me if unsure.
- Put rules that add entries to the shared tables directly in AutoMod/. Omit rules for a mod
  that only adds or replaces game files. Ask me before authoring a rule.
- Never include loose game files outside the pak, a program, another archive, or a copy of the
  game's shared tables (not even inside the pak).

Then check the result with the reference validator and show me its full output:
  python wlmod_validate.py MyMod.mod
  https://github.com/Minervha/wild-life-mod-format/tree/main/validator
Fix every ERROR. Explain every WARNING to me instead of hiding it.
Report which mod manager and build were used for any in-game check.
```

## What the agent cannot decide for you

| Question | Why it is yours |
|---|---|
| Which [game builds](guides/game-builds.md) the mod was tested on | Only a real test in the game tells |
| The [`ModID`](guides/mod-id-and-updates.md) of an existing mod | Changing it breaks updates for every player |
| Whether a warning is acceptable | A warning describes your mod; you know whether it is intended |
| How to handle a missing dependency or conflicting assets | Explain the policy to players. A build mismatch alone is a warning |

---

**Next:** [Read your first mod](getting-started/read-your-first-mod.md) · [Create your first mod](getting-started/create-your-first-mod.md) · **Check your work:** [Sample files](../spec/examples/)
