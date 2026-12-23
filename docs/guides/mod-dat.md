# `mod.dat`, key by key

> **For:** mod creators and app developers

**In short**

- `mod.dat` is a UTF-8 text file at the root of the mod, **one `Key = Value` per line**.
- **Six keys are required**. [`ModID`](mod-id-and-updates.md) is optional but worth having.
- Readers **ignore keys they do not know**, so the file can grow without breaking anything.

## A complete file

```
FormatVersion = 1
ModID = 3f2b8c1e-9a4d-4e7b-b6f0-2d5c8a1e7f93
ModName = Black Dress
ModAuthor = Minervha
ModVersion = 1.0.0
SupportedWLVersions = 2026.09.25_Shipping_Full_Build_1
ModURL = https://minervha.shop
Categories = Outfit
Characters = Maya,Tanya
Dependencies =
Incompatibilities =
```

## Writing rules

| Rule | Detail |
|---|---|
| Encoding | UTF-8, without BOM |
| One entry per line | `Key = Value`. A value cannot span several lines |
| Spacing | Write one space on each side of `=`. Readers accept any spacing |
| Comments | A line starting with `#` is ignored. So are empty lines |
| Lists | Values separated by `,`. An item cannot contain a comma |
| Case | Keys are case-sensitive: `ModName`, not `modname` |
| Order | Free. Writers should use the order shown above |
| Empty values | Keep required keys. Only `Characters` can be empty among those keys |

## The keys

### `FormatVersion`

**Required.** `1`.

It tells readers which rules the file follows. Use `1` for the approved Format 1 convention, including the
Oodle revision. Older archives without this key are *legacy* and still need a readable
ZIP and root `mod.dat`. See [reader rules](../../spec/wild-life-mod-format-1.md#5-reader-rules).

### `ModID`

**Optional.** A random [UUID](mod-id-and-updates.md#how-to-get-one), version 4.

```
ModID = 3f2b8c1e-9a4d-4e7b-b6f0-2d5c8a1e7f93
```

The identity of the mod. Generated once, never changed, never copied from another mod. Empty is allowed. A value
that is not a UUID is ignored, as if it were empty.

Common mistakes: changing it when renaming the mod; reusing the same one for two different mods.
Full explanation in [ModID and updates](mod-id-and-updates.md).

### `ModName`

**Required.** The name players see. Free text, can change at any time.

### `ModAuthor`

**Optional.** Your name as players should see it.

### `ModVersion`

**Required.** Three numbers: `MAJOR.MINOR.PATCH`.

```
ModVersion = 1.2.0
```

Raise it every time you publish a new file. Applications compare the numbers left to right: `1.10.0` is newer than
`1.9.0`.

Common mistakes: `v1.0`, `1.0`, `1.0.0-beta`. None of them is valid.

### `SupportedWLVersions`

**Required.** The exact game builds you tested on, or `All`.

```
SupportedWLVersions = 2026.06.15_Shipping_Full_Build_1,2026.09.25_Shipping_Full_Build_1
```

Copy the names from the [public build list](game-builds.md#the-public-build-list): see [Game builds](game-builds.md). List only builds you really tested.
A player on another known build gets a warning. Use `All` on its own for a mod that truly does not depend on the build.

### `ModURL`

**Optional.** A page about the mod.

### `Categories`

**Required.** What the mod is. One or more of:

| Value | Value | Value |
|---|---|---|
| `Outfit` | `Hair` | `Beard` |
| `Skin` | `Pubic Hair` | `Eyes` |
| `Eyeliner` | `Eyeshadow` | `Lipstick` |
| `Tanlines` | `Tattoo` | `Fur` |
| `Audio` | `Character` | `Prop` |
| `Other` | | |

Case does not matter. A value that is not in the list is read as `Other`.

### `Characters`

**Required key, value may be empty.** The characters the mod applies to, by their name in the game, or `All`.

```
Characters = Maya,Tanya
```

Leave it empty for a mod that adds a new character, or that applies to no character at all.

### `Dependencies`

**Optional.** The `ModID` of every mod yours needs.

### `Incompatibilities`

**Optional.** The `ModID` of every mod yours cannot be enabled with.

## Keys you do not know

A reader **ignores** unknown keys and **keeps** them when it rewrites the file. This is how the format evolves: a
new optional key can appear at any time without breaking an older application.

Some applications add keys of their own, for example to remember which product of a site a file came from. They
are not part of the format; leave them in place.

---

**Next:** [Rule files](rule-files.md) · **Reference:** [Specification, section 4](../../spec/wild-life-mod-format-1.md)
