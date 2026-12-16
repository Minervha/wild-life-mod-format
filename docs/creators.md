# For mod creators

How to package a mod as a `.mod` file, check it and publish it. This page assumes your game files are already
cooked (the `.uasset` / `.uexp` files produced by Unreal Engine).

## Your first mod

1. **Make a folder** with this content:

   ```
   MyMod/
   ├─ mod.dat
   ├─ icon.jpg                 optional
   ├─ MyOutfit.txt             optional, see "Rule files"
   └─ WildLifeC/Content/…      your cooked files, at their path in the game
   ```

2. **Write `mod.dat`** in a text editor, saved as UTF-8:

   ```
   FormatVersion = 1
   ModID = 3f2b8c1e-9a4d-4e7b-b6f0-2d5c8a1e7f93
   ModName = My Outfit
   ModAuthor = Your Name
   ModVersion = 1.0.0
   SupportedWLVersions = 2026.03.26_Shipping_Full_Build_1
   ModURL =
   Categories = Outfit
   Characters = Maya
   Dependencies =
   Incompatibilities =
   ```

3. **Zip the content of the folder** (not the folder itself: `mod.dat` must be at the top of the archive) and
   rename the archive to `MyMod.mod`.

That is a complete mod. Any compatible manager can install it.

## `mod.dat`, key by key

| Key | What to put |
|---|---|
| `FormatVersion` | `1`. |
| `ModID` | The identity of your mod: a random UUID, generated **once**. Your tool does it for you; by hand, see below. **Never change it and never copy it from another mod**: it is how applications tell an update from a new mod. Optional: leave it empty and your mod still works, it just cannot be followed for updates. |
| `ModName` | The name players see. Change it whenever you like. |
| `ModAuthor` | Your name. |
| `ModVersion` | `1.0.0` style. Raise it every time you publish a new file. |
| `SupportedWLVersions` | The game builds you tested on, separated by commas, or `All`. |
| `ModURL` | A page for your mod, if you have one. |
| `Categories` | What the mod is: `Outfit`, `Hair`, `Beard`, `Skin`, `Pubic Hair`, `Eyes`, `Eyeliner`, `Eyeshadow`, `Lipstick`, `Tanlines`, `Fur`, `Audio`, `Character`, `Other`. |
| `Characters` | The characters it applies to, or `All`. Empty if the mod adds a new character. |
| `Dependencies` | The `ModID` of mods yours needs. |
| `Incompatibilities` | The `ModID` of mods yours cannot be used with. |

### How do I get a `ModID`?

- A mod manager or the publishing site generates it for you. On minervha.shop, a mod uploaded without one receives
  one automatically.
- By hand: any "UUID v4 generator" web page, or in Windows PowerShell: `[guid]::NewGuid()`.

Generate it once, keep it in your `mod.dat` for every later version.

### Which build names?

The public list is at `https://minervha.shop/api/datatables/manifest`. Copy the `name` of each build you tested,
exactly. List only builds you really tested: a manager warns players about other builds, it does not block them.

## Rule files

A rule file (`.txt`) tells the manager what to add to the game: "this is an outfit for Maya, here are its meshes".
See [Rule files](rule-files.md).

You need **no rule file** when your mod adds nothing to the game's lists: an in-game interface, replaced textures
or sounds. Such a mod is *assets-only*: the manager just puts your files in the game.

## What must not be in a `.mod`

- `.pak`, `.utoc`, `.ucas` files: ship the loose cooked files, the manager builds the pak.
- Programs or scripts.
- Other archives.
- Your own copy of the game's shared tables (`DT_ClothesOutfit`, `DT_GameCharacterOutfits`, …): it would erase
  every other mod's entries. Describe your entries in a rule file instead.
- Files a manager writes for itself (`Enabled.dat`, `meta.json`).

## Check your mod

Run the [reference validator](../validator/) (Python 3.9 or later, nothing to install):

```
python wlmod_validate.py MyMod.mod
```

```
INVALID              MyMod.mod
  ERROR    bad_mod_version: "v1" must be three numbers, for example 1.0.0
  WARNING  unknown_build: 2027.01.10_Shipping_Full_Build_1 is not in the public build list
```

Fix every `ERROR`. A `WARNING` does not stop your mod from installing, but read it: it usually points at a real
mistake. The [sample files](../spec/examples/) show one case each.

## Publish an update

Keep the same `ModID`, raise `ModVersion`, publish the new file. Players' applications see it as an update.

## Common mistakes

| Symptom | Cause |
|---|---|
| The mod installs but nothing appears in game | An outfit, hair or character without its rule file. |
| Players get a duplicate instead of an update | `ModID` changed, or was empty, between two versions. |
| "Made for another build" warning | The installed build is not in `SupportedWLVersions`. Test, then add it. |
| Other mods' outfits disappear | The mod ships a shared game table. Remove it. |
