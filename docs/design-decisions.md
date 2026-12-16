# Design decisions

Why the format is the way it is. Each entry has the same shape: the problem, the options, the choice, and what the
choice costs. If you want to challenge a decision, this is the page to quote.

## 1. Keep `.mod`, do not invent a new format

**Problem.** Several applications each had their own package: `.mod`, `.wlmm`, and others.
**Options.** A brand new neutral format; or freeze and document one that already exists.
**Choice.** Freeze the existing `.mod`. Its metadata keys are the same ones WLMM uses in its own
`Metadata.dat`, and WLMM converts `.mod` files.
**Cost.** We inherit a plain `Key = Value` file and a generic extension, instead of designing from a blank page.

## 2. Loose files, never a `.pak` inside

**Problem.** The game loads `.pak` files, so shipping the pak directly looks simpler.
**Options.** Ship the pak; ship loose cooked files; allow both.
**Choice.** Loose files only.
- A pak is opaque: nobody can check what it replaces before it reaches a player's game.
- Managers merge the entries of many mods into shared game tables. They need the files, not a sealed pak.
- Turning loose files into a pak is mechanical. Each application does it its own way.

**Cost.** A manager has to build a pak. An old mod that only exists as a pak must be unpacked once
(see [Scenarios](scenarios.md#i-only-have-an-old-pak)).

## 3. `mod.dat` stays `Key = Value`, not JSON

**Problem.** `Key = Value` has no nesting and no escaping.
**Options.** Move to JSON; keep the current file with a strict grammar.
**Choice.** Keep it, and write the grammar down: UTF-8, one key per line, comma-separated lists.
Every existing reader and every existing mod keeps working, and a creator can edit it by hand without breaking it.
**Cost.** A list item cannot contain a comma, and a value cannot span lines.

## 4. A stable `ModID`, separate from the name and the file name

**Problem.** Identifying a mod by its file name or display name breaks as soon as it is renamed, and two creators
can pick the same name.
**Choice.** `ModID = author.mod-name`, lowercase, never changed. The display name and the file name are free.
**Cost.** One more thing to choose once, carefully. Existing mods need an identifier assigned.

## 5. Exact game builds, not an engine version

**Problem.** "Works on UE5.4" does not say whether a mod survives a game update: the game's tables change between
builds of the same engine.
**Options.** Engine version; exact build names; both.
**Choice.** Exact build names from one public list, or `All`.
**Cost.** After each game update, mods are "not declared compatible" until their author says so. See decision 6.

## 6. An unknown build is a warning, never a block

**Problem.** With exact builds, every game update would disable every mod.
**Choice.** A manager warns and lets the player decide. Most mods keep working across builds; blocking them would
punish players for an author's missing metadata.
**Cost.** A player can enable a mod that is really broken. The warning is there to explain why.

## 7. Rule files are optional

**Problem.** Some mods add nothing to the game's tables: an in-game interface, replaced textures, sounds.
**Options.** Require an empty rule file; add an "ignore me" instruction; make rule files optional.
**Choice.** Optional. No rule file means *assets-only*: the manager packs the files and changes no table.
An empty or special rule file would be a new word every application has to learn.
**Cost.** A creator who forgets the rule file of an outfit gets a mod that installs but shows nothing. The validator
warns when the category normally needs rules.

## 8. No manager state in the file

**Problem.** Some packages carry "enabled", load order or editor data.
**Choice.** Forbidden. That state belongs to one player's install. A mod file must be identical for everyone.
**Cost.** None for players; managers keep their state on their side.

## 9. No `.collection`

**Problem.** WLMM can read `.collection` files, a ZIP of rule files.
**Choice.** Not part of the format. It is unused in practice, and plain `.txt` files do the job.
**Cost.** None known.

## 10. Readers ignore what they do not know

**Problem.** A format that rejects unknown data cannot grow.
**Choice.** Unknown keys are ignored and preserved. Old mods without `FormatVersion` are still accepted.
New optional keys can be added at any time.
**Cost.** A typo in a key name is silently ignored. The validator reports unknown keys as a note.
