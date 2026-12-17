# Create your first mod

> **For:** mod creators · **Time:** ten minutes · **You need:** your cooked game files, a text editor, a ZIP tool, a pak tool

**In short**

- A `.mod` **is a ZIP** with a [`mod.dat`](../guides/mod-dat.md) text file and your game files packed in a `.pak`.
- You write `mod.dat` **once**, then only its version changes.
- The [validator](../../validator/) tells you if anything is wrong **before a player finds out**.

This page assumes your files are already cooked: the `.uasset` and `.uexp` files produced by Unreal Engine.

## 1. Pack your game files

Put your cooked files in a folder that mirrors the game: a file the game reads at
`WildLifeC/Content/Mods/MyOutfit/…` goes at exactly that path. Then pack that folder into **one pak**.

With [repak](https://github.com/trumank/repak), from the folder that contains `WildLifeC/`:

```
repak pack --version V11 MyOutfit_P MyOutfit_P.pak
```

UnrealPak (Unreal Engine 5.4) works too, as does any mod manager that exports to this format. The pak must not be
encrypted. Name it after your mod and end the name with `_P.pak`.

## 2. Make the folder

![A file explorer window showing the folder to prepare: the AutoMod and Paks folders, icon.jpg and mod.dat.](../assets/mod-folder.svg)

Put the pak in a folder named `Paks/`.

## 3. Write `mod.dat`

Create a text file named `mod.dat`, saved as **UTF-8**:

```
FormatVersion = 1
ModID = 3f2b8c1e-9a4d-4e7b-b6f0-2d5c8a1e7f93
ModName = My Outfit
ModAuthor = Your Name
ModVersion = 1.0.0
SupportedWLVersions = 2026.09.25_Shipping_Full_Build_1
ModURL =
Categories = Outfit
Characters = Maya
Dependencies =
Incompatibilities =
```

Three values deserve attention:

| Key | What to do |
|---|---|
| `ModID` | Generate **your own** random [UUID](../guides/mod-id-and-updates.md#how-to-get-one), once. Do not copy the one above. In Windows PowerShell: `[guid]::NewGuid()`. You may also leave it empty: your mod still works, it just cannot be followed for updates. More in [ModID and updates](../guides/mod-id-and-updates.md). |
| [`SupportedWLVersions`](../guides/mod-dat.md#supportedwlversions) | The game builds you tested on. Copy their names from the [public build list](../guides/game-builds.md). |
| [`Categories`](../guides/mod-dat.md#categories), [`Characters`](../guides/mod-dat.md#characters) | What your mod is and who it is for. Allowed values in [`mod.dat`, key by key](../guides/mod-dat.md). |

## 4. Add a rule file, if your mod needs one

A rule file tells the game about something new: "this is an outfit for Maya, here are its meshes". It is a `.txt` file,
placed in a folder named `AutoMod/` next to [`mod.dat`](../guides/mod-dat.md). A mod can have several.

- **Outfits, hair, skins, make-up, tattoos, characters** need one. See [Rule files](../guides/rule-files.md).
- **A mod that only replaces or adds files** (an interface, textures, sounds) needs **none**.

## 5. Zip it

Select **the content** of the folder, not the folder itself, and compress it to a ZIP. Rename the archive to
`MyOutfit.mod`.

[`mod.dat`](../guides/mod-dat.md) must be at the top level of the archive. If you open the `.mod` and see a single folder, you zipped one
level too high.

## 6. Check it

Run the [reference validator](../../validator/) (Python 3.9 or later, nothing to install):

```
python wlmod_validate.py MyOutfit.mod
```

```
VALID                MyOutfit.mod
```

An `ERROR` must be fixed. A `WARNING` does not stop your mod from installing, but read it: it usually points at a
real mistake. Every message is explained in [Validator messages](../reference/validator-codes.md).

## You are done

`MyOutfit.mod` can be installed by any compatible [mod manager](../reference/glossary.md) and published anywhere.

---

**Next:** [Publishing a mod](../guides/publishing.md) · **Also useful:** [`mod.dat`, key by key](../guides/mod-dat.md)
