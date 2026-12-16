# Scenarios

> **For:** mod creators and app developers

What to do in a given situation, one short answer each. Every answer points to the rule in the
[specification](../spec/wild-life-mod-format-1.md) ("spec 4.2" means section 4.2).

## The game was just updated

**Creator.** Test your mod on the new build. If it works, add the new build name to `SupportedWLVersions` and
publish a higher `ModVersion`. Use `All` only if your mod really does not depend on the build.
**App developer.** The installed build is not in the mod's list: warn the player, do not block (spec 4.4).
Rebuild your merged tables from the new build's data (spec 6).

## My mod adds nothing to the game's tables

An interface, replaced textures or sounds: ship no rule file. The mod is *assets-only* (spec 3.2). Use a category
that does not need rules, for example `Other` or `Audio`.
**App developer.** Pack the files as they are and touch no table.

## Two mods replace the same game file

Only one can win. **App developers** should detect that two enabled mods provide the same path under `WildLifeC/`
and tell the player which one is applied (spec 3.2). **Creators** who know about a clash can declare it in
`Incompatibilities`.

## I only have an old `.pak`

Unpack it once into loose files under `WildLifeC/`, write a `mod.dat`, zip. If the pak only replaces or adds files,
the result is an assets-only mod and needs no rule file. A pak that ships the game's merged row tables cannot be
converted as is: those tables are forbidden (spec 3.1) and its entries must be written as rules instead.

## My mod needs another mod

List the other mod's `ModID` in `Dependencies`. **App developers** report a missing dependency; installing it
automatically is your choice (spec 5).

## I want to rename my mod

Change `ModName` and the file name freely. Never change `ModID`: it is what tells applications that this is the
same mod, so that players get the update instead of a duplicate (spec 4.2).

## My mod has no `ModID`, or one that is not a UUID

It installs and works everywhere. Applications cannot follow its updates by identifier (spec 4.2). To fix it,
generate a UUID once and keep it. A publishing site may add one for you.

## Someone reuses my `ModID`

A `ModID` is not secret. Applications are asked to accept updates only from the source a mod came from
(spec 5, rule 6), and a library can refuse a `ModID` that already belongs to another account. Report the copy to
the library it was published on.

## I publish an update

Same `ModID`, higher `ModVersion` (spec 4.3). Applications compare versions number by number.

## My mod adds a new character

Leave `Characters` empty: the mod targets no existing character (spec 4.6). The key itself stays in `mod.dat`.

## An application meets an old `.mod`

No `FormatVersion` means *legacy*: accept it, use `ModID` only if it is a UUID, and treat
unreadable versions as unknown (spec 5).

## An application uses its own internal package

Converting a `.mod` to an internal format is fine, as long as no key of `mod.dat` is lost on the way (spec 8).

---

**Related:** [Design decisions](design-decisions.md) · [FAQ](reference/faq.md)
