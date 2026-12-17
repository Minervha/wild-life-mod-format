# Create your first mod

> **For:** mod creators · **Time:** ten minutes · **You need:** your cooked game files, a text editor, a ZIP tool

**In short**

- A `.mod` is a ZIP with a `mod.dat` text file and your game files under `WildLifeC/`.
- You write `mod.dat` once, then only its version changes.
- The validator tells you if anything is wrong before a player finds out.

This page assumes your files are already cooked: the `.uasset` and `.uexp` files produced by Unreal Engine.

## 1. Make the folder

![A file explorer window showing the folder to prepare: the AutoMod and WildLifeC folders, icon.jpg and mod.dat.](../assets/mod-folder.svg)

The `WildLifeC/` folder must mirror the game: a file the game reads at `WildLifeC/Content/Mods/MyOutfit/…` goes at
exactly that path in your folder.

## 2. Write `mod.dat`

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
| `ModID` | Generate **your own** random UUID, once. Do not copy the one above. In Windows PowerShell: `[guid]::NewGuid()`. You may also leave it empty: your mod still works, it just cannot be followed for updates. More in [ModID and updates](../guides/mod-id-and-updates.md). |
| `SupportedWLVersions` | The game builds you tested on. Copy their names from the [public build list](../guides/game-builds.md). |
| `Categories`, `Characters` | What your mod is and who it is for. Allowed values in [`mod.dat`, key by key](../guides/mod-dat.md). |

## 3. Add a rule file, if your mod needs one

A rule file tells the game about something new: "this is an outfit for Maya, here are its meshes". It is a `.txt` file,
placed in a folder named `AutoMod/` next to `mod.dat`. A mod can have several.

- **Outfits, hair, skins, make-up, tattoos, characters** need one. See [Rule files](../guides/rule-files.md).
- **A mod that only replaces or adds files** (an interface, textures, sounds) needs **none**.

## 4. Zip it

Select **the content** of the folder, not the folder itself, and compress it to a ZIP. Rename the archive to
`MyOutfit.mod`.

`mod.dat` must be at the top level of the archive. If you open the `.mod` and see a single folder, you zipped one
level too high.

## 5. Check it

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

`MyOutfit.mod` can be installed by any compatible mod manager and published anywhere.

---

**Next:** [Publishing a mod](../guides/publishing.md) · **Also useful:** [`mod.dat`, key by key](../guides/mod-dat.md)
