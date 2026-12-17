# For AI agents

> **For:** anyone who builds a mod or an application with the help of an AI coding agent

**In short**

- Give your agent **one of the prompts below**. It points the agent at the [specification](../spec/wild-life-mod-format-1.md) and tells it how to check its work.
- The first prompt is for building or adapting an application. The second is for packaging a mod.
- An agent is **not a proof of conformance**. The [sample files](../spec/examples/) and the [validator](../validator/) are.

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

Rules you must not break:
- A .mod is a ZIP archive. Treat it as untrusted: reject entries with "..", absolute paths or drive
  letters, and bound entry count, total size and compression ratio.
- mod.dat is UTF-8, one "Key = Value" per line, "#" for comments, comma-separated lists.
  Accept any spacing around "=". Write "Key = Value" with one space on each side.
- Ignore keys you do not know, and keep them when you rewrite mod.dat.
- No FormatVersion means a legacy mod: accept it, do not hold it to the format 1 rules.
- ModID is an optional version 4 UUID. If it is empty or not a UUID, treat it as absent.
  Never refuse to install a mod because of its ModID.
- SupportedWLVersions lists exact game build names, or "All". Compare by exact equality.
  A build that is not listed is a warning to the player, never a reason to block.
- Game files are in .pak files directly in Paks/ (match the folder name in any case). A pak is
  Unreal Engine version 8 to 11, never encrypted, with its full directory index, holding only files
  under WildLifeC/. You may install the paks as they are, or unpack them.
- Legacy mods (no FormatVersion) may still carry loose files under WildLifeC/: accept them.
- Rule files are the .txt files directly in AutoMod/ (match the folder name in any case). Also read
  .txt files at the root: older mods keep them there.
- Rule files are optional. A mod without any is assets-only: install its paks and change no
  shared game table.
- A mod must never ship the game's shared row tables (specification, section 3.1).
- Same ModID and a higher ModVersion is an update. Accept an update only from the source
  the mod came from: a ModID can be copied.
- Never write your own state (enabled, load order) into a .mod.

How to prove your work:
- Download the sample files and expected.tsv:
  https://github.com/Minervha/wild-life-mod-format/tree/main/spec/examples
- Write an automated test that runs your reader on every sample file and asserts the verdict
  listed in expected.tsv (valid, valid-with-warnings, legacy, invalid:<code>).
- Compare your behaviour with the reference validator:
  https://github.com/Minervha/wild-life-mod-format/tree/main/validator

If the specification does not answer a question, say so and ask. Do not invent a rule, and do not
make a rule stricter than the specification.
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

What to produce:
- A ZIP archive renamed to .mod, with mod.dat at its top level and my cooked game files packed in
  one pak, Paks/<ModName>_P.pak, at the exact path they have in the game under WildLifeC/.
  Make the pak with repak (repak pack --version V11) or UnrealPak: version 8 to 11, uncompressed
  or Zlib, no encryption, mount point ../../../.
- A mod.dat in UTF-8 with: FormatVersion = 1, ModID, ModName, ModAuthor, ModVersion,
  SupportedWLVersions, ModURL, Categories, Characters, Dependencies, Incompatibilities.

Rules:
- ModID: generate one random version 4 UUID and tell me to keep it for every later version.
  If I already have one, reuse it. Never copy it from another mod.
- ModVersion: three numbers, for example 1.0.0. Higher than my previous release.
- SupportedWLVersions: only build names I confirm I tested, copied exactly from
  https://minervha.shop/api/datatables/manifest . Do not guess. Use "All" only if I say so.
- Categories and Characters: use the values listed in the mod.dat guide. Ask me if unsure.
- Rule files (.txt, in a folder named AutoMod/ next to mod.dat): needed for an outfit, hair, skin, make-up, tattoo or character.
  Not needed for a mod that only adds or replaces files. Ask me before writing one.
- Never include loose game files outside the pak, a program, another archive, or a copy of the
  game's shared tables (not even inside the pak).

Then check the result with the reference validator and show me its full output:
  python wlmod_validate.py MyMod.mod
  https://github.com/Minervha/wild-life-mod-format/tree/main/validator
Fix every ERROR. Explain every WARNING to me instead of hiding it.
```

## What the agent cannot decide for you

| Question | Why it is yours |
|---|---|
| Which [game builds](guides/game-builds.md) the mod was tested on | Only a real test in the game tells |
| The [`ModID`](guides/mod-id-and-updates.md) of an existing mod | Changing it breaks updates for every player |
| Whether a warning is acceptable | A warning describes your mod; you know whether it is intended |
| Whether to block or warn in your application | The convention says warn; blocking is a deliberate departure |

---

**Next:** [Read your first mod](getting-started/read-your-first-mod.md) · [Create your first mod](getting-started/create-your-first-mod.md) · **Check your work:** [Sample files](../spec/examples/)
