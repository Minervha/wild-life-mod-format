# Create your first mod

> **For:** mod creators · **You need:** your cooked game files, a pak tool, a text editor, a ZIP tool

> **Check manager support.** Use a release that supports Format 1 when packaging, installing and testing
> your archive.

**In short**

- A `.mod` **is a ZIP** with a [`mod.dat`](../guides/mod-dat.md) text file and your game files packed in a `.pak`.
- Keep your `ModID` when you update the contents or metadata of the same mod.
- The [validator](../../validator/) checks how you packaged the mod. Test the result in a compatible manager and in the game.

This page assumes your files are already cooked: the `.uasset` and `.uexp` files produced by Unreal Engine.

## 1. Pack your game files

Make a folder named after your mod, ending with `_P`, for example `MyOutfit_P`. Inside it, put your cooked files
in a `WildLifeC/` folder that mirrors the game: a file the game reads at `WildLifeC/Content/Mods/MyOutfit/…` goes at
`MyOutfit_P/WildLifeC/Content/Mods/MyOutfit/…`. Then pack that folder into **one pak**.

With [repak](https://github.com/trumank/repak) and its Oodle support:

```
repak pack --version V11 --compression Oodle MyOutfit_P
```

It writes `MyOutfit_P.pak` next to the folder, with the mount point `../../../` the game expects. UnrealPak (Unreal
Engine 5.4) can make a conforming Oodle pak too. V11 is the recommended version. V8B and V10 are also allowed.
Oodle is the only accepted compression codec inside the pak. A pak may also contain uncompressed entries.
Keep its full directory index and leave encryption off. See the [pak rules](../../spec/wild-life-mod-format-1.md#33-pak-files).

## 2. Make the folder

![A file explorer window showing the folder to prepare: the AutoMod and Paks folders, icon.jpg and mod.dat.](../assets/mod-folder.svg)

Put the pak in a folder named `Paks/`.

## 3. Write `mod.dat`

Create a text file named `mod.dat`, saved as **UTF-8 without BOM**:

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

A rule file tells a mod manager about something new: "this is an outfit for Maya, here are its meshes". It is a `.txt` file,
placed in a folder named `AutoMod/` next to [`mod.dat`](../guides/mod-dat.md). A mod can have several.

- **A mod that adds entries to the shared tables** needs rules. See [Rule files](../guides/rule-files.md).
- **A mod that only replaces or adds files** (an interface, textures, sounds) ships no rules.

## 5. Zip it

Select **the content** of the folder, not the folder itself, and compress it to a ZIP. Rename the archive to
`MyOutfit.mod`.

[`mod.dat`](../guides/mod-dat.md) must be at the top level of the archive. If you open the `.mod` and see a single folder, you zipped one
level too high.

## 6. Check it

Run the [reference validator](../../validator/) (Python 3.9 or later, no other package needed):

```
python wlmod_validate.py MyOutfit.mod
```

```
VALID                MyOutfit.mod
```

Fix each `ERROR` and review each `WARNING`. Use a manager that supports Format 1 to verify that the mod appears
and works in the game. Every diagnostic is explained in [Validator messages](../reference/validator-codes.md).

## You are done

`MyOutfit.mod` can be published anywhere, and installed by any [mod manager](../reference/glossary.md) that supports format 1.

---

**Next:** [Publishing a mod](../guides/publishing.md) · **Also useful:** [`mod.dat`, key by key](../guides/mod-dat.md)
