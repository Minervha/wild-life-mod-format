# Installing mods

> **For:** app developers

**In short**

- A `.mod` carries its game files in **paks**, ready for the game. Install them as they are, or unpack them.
- [Rule files](rule-files.md) describe entries for the game's [shared tables](../../spec/wild-life-mod-format-1.md#31-merged-row-tables): build those tables **from every enabled mod**.
- No rule file means nothing to add to the tables: **just install the paks**.

## From a `.mod` to the game

```
  .mod files                       your application                     the game
  ─────────────                    ────────────────                     ────────
  Paks/*.pak                  →    install as is, or unpack        →    WildLifeC/Content/Paks/
  AutoMod/*.txt (rule files)  →    merge into the build's tables   →    (a pak of your own)
  mod.dat                     →    your library and your UI
```

How you pack is your choice. The format only guarantees what you receive.

## Paks

The game files of a format 1 mod are in one or more paks, directly in `Paks/`. Each pak keeps the game's paths
under `WildLifeC/`. Two ways to install, both valid:

| Approach | How | Trade-off |
|---|---|---|
| **Keep the paks** | Copy each mod's paks into the game's pak folder | No unpacking. Adding or removing a mod touches only its own pak, plus your tables |
| **Unpack** | Extract the files, then pack them your own way | Lets you filter or merge files, at the cost of unpacking |

A pak can be listed without unpacking it: read its index to check what a mod replaces before installing it. A format 1
pak is never encrypted, so its index is always readable.

Check the [pak version and compression](../../spec/wild-life-mod-format-1.md#33-pak-files) before copying it
into the game. Format 1 accepts V8B, V10 and V11 with Oodle as its only compression codec. Uncompressed entries
are allowed. Use V11/Oodle when repacking V8A, V9 or a pak using Zlib for distribution as format 1.
Any tool that unpacks format 1 needs an Oodle decoder.

A legacy mod (no `FormatVersion`) may carry loose files under `WildLifeC/` or paks using older codecs such as
Zlib. Its old paks may need conversion before mounting in the game.

## Rule files and shared tables

Some game tables are shared by all mods: the lists of outfits, customisation options, tattoos, characters and Sandbox props. No
mod may ship its own copy of them. Instead:

1. Take the tables of the installed build (see [Game builds](game-builds.md)).
2. For each enabled mod, read its rule files and add the entries they describe. They are in `AutoMod/`, or at the
   root in older mods: read both places. See [Rule files](rule-files.md).
3. Pack the resulting tables.

The [specification lists the shared tables](../../spec/wild-life-mod-format-1.md#31-merged-row-tables).
An archive that ships one fails validation. An installer may refuse it or report that it filtered out the
conflicting files before installation.

## Assets-only mods

A mod without any [rule file](rule-files.md) adds nothing to the [shared tables](../../spec/wild-life-mod-format-1.md#31-merged-row-tables): an interface, replaced textures or sounds, an old
mod converted from a pak. Install its paks and change no table.

![A file explorer window showing a mod without rule file: only the Paks folder and mod.dat.](../assets/mod-assets-only.svg)

Such a mod usually **replaces files of the game**. That is legitimate, and worth showing to the player.

## Conflicts

| Situation | What to do |
|---|---|
| Two enabled mods provide the same path under `WildLifeC/` | Only one wins. Tell the player which |
| Two paks use the same filename | Keep their installed paths distinct and track each pak by mod, so updating or removing one leaves the other intact |
| Two rules target the same row of a shared table | Apply a consistent merge order and report which entry takes effect |
| A mod lists another in [`Incompatibilities`](mod-dat.md#incompatibilities) | Do not enable both silently |
| A mod lists a missing mod in [`Dependencies`](mod-dat.md#dependencies) | Report it. Installing it automatically is your choice |
| A known installed build is absent from [`SupportedWLVersions`](mod-dat.md#supportedwlversions) | Warn and let the player continue |

The package format leaves merge order and asset precedence to the manager. Make their effects visible to the
player, including when a conflict changes after a mod is disabled.

## After a game update

Use the new build's [shared tables](../../spec/wild-life-mod-format-1.md#31-merged-row-tables) to rebuild the
merged pak. Reuse existing mod paks where they still work. If a mod needs new cooked files, install the corrected
release when the creator has tested it.

## Your own state

Enabled or not, load order, favourites: keep them on your side, keyed by [`ModID`](mod-id-and-updates.md) when the mod has one. Never write
them into the `.mod`.

## Converting to an internal format

Preserve all metadata keys and their values when you re-export a mod, including keys your application does not
understand. ZIP byte layout, metadata spacing and key order may change.

---

**Next:** [ModID and updates](mod-id-and-updates.md) · **Reference:** [Specification](../../spec/wild-life-mod-format-1.md)
