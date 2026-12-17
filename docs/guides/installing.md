# Installing mods

> **For:** app developers

**In short**

- A `.mod` carries [loose cooked files](../reference/glossary.md). Your application turns them into what the game loads.
- [Rule files](rule-files.md) describe entries for the game's [shared tables](../../spec/wild-life-mod-format-1.md#31-merged-row-tables): build those tables **from every enabled mod**.
- No rule file means nothing to add to the tables: **just pack the files**.

## From a `.mod` to the game

```
  .mod files                       your application                     the game
  ─────────────                    ────────────────                     ────────
  WildLifeC/… (loose files)   →    pack into a .pak                →    WildLifeC/Content/Paks/
  AutoMod/*.txt (rule files)  →    merge into the build's tables   →    (inside the same pak)
  mod.dat                     →    your library and your UI
```

How you pack is your choice. The format only guarantees what you receive.

## Loose files

Everything under `WildLifeC/` keeps its path. Pack the files of every enabled mod at those paths.

A `.mod` never contains a `.pak`. If you meet one in a format 1 mod, the mod is invalid.

## Rule files and shared tables

Some game tables are shared by all mods: the lists of outfits, customisation options, tattoos and characters. No
mod may ship its own copy of them. Instead:

1. Take the tables of the installed build (see [Game builds](game-builds.md)).
2. For each enabled mod, read its rule files and add the entries they describe. They are in `AutoMod/`, or at the
   root in older mods: read both places. See [Rule files](rule-files.md).
3. Pack the resulting tables.

The tables a mod must never ship are listed in the [specification, section 3.1](../../spec/wild-life-mod-format-1.md).
If a mod ships one anyway, refuse it or drop those files: applying it would erase every other mod's entries.

## Assets-only mods

A mod without any [rule file](rule-files.md) adds nothing to the [shared tables](../../spec/wild-life-mod-format-1.md#31-merged-row-tables): an interface, replaced textures or sounds, an old
mod converted from a pak. Pack its files and change no table.

![A file explorer window showing a mod without rule file: only the WildLifeC folder and mod.dat.](../assets/mod-assets-only.svg)

Such a mod usually **replaces files of the game**. That is legitimate, and worth showing to the player.

## Conflicts

| Situation | What to do |
|---|---|
| Two enabled mods provide the same path under `WildLifeC/` | Only one wins. Tell the player which |
| A mod lists another in [`Incompatibilities`](mod-dat.md#incompatibilities) | Do not enable both silently |
| A mod lists a missing mod in [`Dependencies`](mod-dat.md#dependencies) | Report it. Installing it automatically is your choice |
| The installed build is not in [`SupportedWLVersions`](mod-dat.md#supportedwlversions) | Warn. Never block |

## After a game update

The [shared tables](../../spec/wild-life-mod-format-1.md#31-merged-row-tables) changed. Rebuild your merged tables from the new build's tables and repack. The mods themselves
do not need to be reinstalled.

## Your own state

Enabled or not, load order, favourites: keep them on your side, keyed by [`ModID`](mod-id-and-updates.md) when the mod has one. Never write
them into the `.mod`.

## Converting to an internal format

Fine, as long as no key of [`mod.dat`](mod-dat.md) is lost, including the ones you do not use: the mod must be exportable back
unchanged.

---

**Next:** [ModID and updates](mod-id-and-updates.md) · **Reference:** [Specification](../../spec/wild-life-mod-format-1.md)
