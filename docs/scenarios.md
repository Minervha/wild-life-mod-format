# Scenarios

> **For:** mod creators and app developers

What to do in a given situation, one short answer each. Every answer points to the rule in the
[specification](../spec/wild-life-mod-format-1.md) ("spec 4.2" means section 4.2).

## The game was just updated

**Creator.** Test your mod on the new build. If it works, add the new [build name](guides/game-builds.md) to [`SupportedWLVersions`](guides/mod-dat.md#supportedwlversions) and
publish a higher [`ModVersion`](guides/mod-dat.md#modversion). Use `All` only if your mod really does not depend on the build.
**App developer.** The installed build is not in the mod's list: warn the player, do not block ([spec 4.4](../spec/wild-life-mod-format-1.md#44-supportedwlversions)).
Rebuild your merged tables from the new build's data ([spec 6](../spec/wild-life-mod-format-1.md#6-game-builds)).

## My mod adds nothing to the game's tables

An interface, replaced textures or sounds: ship no [rule file](guides/rule-files.md). The mod is *[assets-only](../spec/wild-life-mod-format-1.md#32-mods-without-rule-files)* ([spec 3.2](../spec/wild-life-mod-format-1.md#32-mods-without-rule-files)). Use a category
that does not need rules, for example `Other` or `Audio`.
**App developer.** Pack the files as they are and touch no table.

## Two mods replace the same game file

Only one can win. **App developers** should detect that two enabled mods provide the same path under `WildLifeC/`
and tell the player which one is applied ([spec 3.2](../spec/wild-life-mod-format-1.md#32-mods-without-rule-files)). **Creators** who know about a clash can declare it in
[`Incompatibilities`](guides/mod-dat.md#incompatibilities).

## I only have an old `.pak`

First check the [pak rules](../spec/wild-life-mod-format-1.md#33-pak-files). If it qualifies, put it in `Paks/`,
write a [`mod.dat`](guides/mod-dat.md), and zip. If it uses Zlib or another excluded codec, or an unsupported
pak version, unpack it and repack it with V11/Oodle. If the pak only replaces or adds files,
the result is an [assets-only](../spec/wild-life-mod-format-1.md#32-mods-without-rule-files) mod and needs no [rule file](guides/rule-files.md). A pak that ships the game's [merged row tables](../spec/wild-life-mod-format-1.md#31-merged-row-tables) must be
repacked without them: those tables are forbidden ([spec 3.1](../spec/wild-life-mod-format-1.md#31-merged-row-tables)) and its entries must be written as rules instead.

## My mod needs another mod

List the other mod's [`ModID`](guides/mod-id-and-updates.md) in [`Dependencies`](guides/mod-dat.md#dependencies). **App developers** report a missing dependency; installing it
automatically is your choice ([spec 5](../spec/wild-life-mod-format-1.md#5-reader-rules)).

## I want to rename my mod

Change [`ModName`](guides/mod-dat.md#modname) and the file name freely. Never change [`ModID`](guides/mod-id-and-updates.md): it is what tells applications that this is the
same mod, so that players get the update instead of a duplicate ([spec 4.2](../spec/wild-life-mod-format-1.md#42-modid)).

## My mod has no `ModID`, or one that is not a UUID

Readers can install it as far as the rest of the package and game content allow. Applications cannot follow
its updates by identifier ([spec 4.2](../spec/wild-life-mod-format-1.md#42-modid)). To fix it,
generate a [UUID](guides/mod-id-and-updates.md#how-to-get-one) once and keep it. A publishing site may add one for you.

## Someone reuses my `ModID`

A [`ModID`](guides/mod-id-and-updates.md) is not secret. Applications are asked to accept updates only from the source a mod came from
([spec 5](../spec/wild-life-mod-format-1.md#5-reader-rules), rule 6), and a library can refuse a `ModID` that already belongs to another account. Report the copy to
the library it was published on.

## I publish an update

Same [`ModID`](guides/mod-id-and-updates.md), higher [`ModVersion`](guides/mod-dat.md#modversion) ([spec 4.3](../spec/wild-life-mod-format-1.md#43-modversion)). Applications compare versions number by number.

## My mod adds a new character

Leave [`Characters`](guides/mod-dat.md#characters) empty: the mod targets no existing character ([spec 4.6](../spec/wild-life-mod-format-1.md#46-characters)). The key itself stays in [`mod.dat`](guides/mod-dat.md).

## An application meets an old `.mod`

No [`FormatVersion`](guides/mod-dat.md#formatversion) means *legacy*: accept it, use [`ModID`](guides/mod-id-and-updates.md) only if it is a [UUID](guides/mod-id-and-updates.md#how-to-get-one), and treat
unreadable versions as unknown ([spec 5](../spec/wild-life-mod-format-1.md#5-reader-rules)).

## My earlier Format 1 mod has a Zlib pak

Unpack the assets and repack with `repak pack --version V11 --compression Oodle`, preserving the game paths,
AutoMod rules and metadata. Keep the same [`ModID`](guides/mod-id-and-updates.md) and raise `ModVersion`
when publishing the replacement. `FormatVersion` stays `1`. Check the package with the current validator.

## An application uses its own internal package

Converting a `.mod` to an internal format is fine, as long as no key of [`mod.dat`](guides/mod-dat.md) is lost on the way ([spec 8](../spec/wild-life-mod-format-1.md#8-evolution)).

---

**Related:** [Design decisions](design-decisions.md) · [FAQ](reference/faq.md)
