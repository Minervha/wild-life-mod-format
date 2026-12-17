# Wild Life Mod Format 1

**Status:** draft 5, 2026-12-17.
**Scope:** how a Wild Life mod is packaged and described, so that any mod manager can read the same file.

The key words MUST, MUST NOT, SHOULD and MAY are used as in [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119).

## 1. Goals

- One file per mod, readable by every manager (Minervha Studio, WLMM, WILMA, others).
- Content whose list of files can be checked before it reaches a player's game.
- A stable identity and a comparable version, so libraries and auto-updates work across applications.
- Room to evolve without breaking the mods already published.

The format describes the package. It does not redefine the content of the rule files (`.txt`, known as AutoMod
rules) nor the content of the game files themselves. There is no `.collection` file in this format.

## 2. Container

A mod is a single ZIP archive with the extension **`.mod`**.

- Compression: stored or deflate. No encryption, no multi-volume archive.
- Entry names use `/` as separator, are relative, and MUST NOT contain `..`, a drive letter or a leading `/`.
- Entry names are case-sensitive as written. Two entries MUST NOT differ only by case.
- The file name is free. It is not the mod's identity (see `ModID`).

## 3. Layout

```
MyMod.mod
├─ mod.dat          required   metadata
├─ icon.jpg         optional   picture shown by managers
├─ AutoMod/*.txt    optional   rule files
└─ Paks/*.pak       required   the game files, packed
```

- `mod.dat` MUST be at the root, with that exact name.
- Rule files (`.txt`) go directly in the `AutoMod/` folder, not in a folder below it. A mod MAY have none (see [3.2](#32-mods-without-rule-files)).
  - Writers SHOULD write the folder name as `AutoMod`. Readers MUST match it case-insensitively.
  - Readers MUST also read `.txt` files found at the root as rule files: that is where mods made before this rule
    keep them. Writers SHOULD NOT put them there.
  - A `.txt` anywhere else is not a rule file, and readers ignore it as such.
- The game files are packed in **`.pak` files directly in the `Paks/` folder** (see [3.3](#33-pak-files)).
  - A mod MUST have at least one pak and SHOULD have exactly one.
  - Writers SHOULD write the folder name as `Paks`. Readers MUST match it case-insensitively.
  - A pak's file name SHOULD end with `_P.pak`, the suffix the game gives priority to.
- `icon.jpg`, when present, MUST be a JPEG at the root. It SHOULD be square and at least 512 × 512 px.

A mod MUST NOT contain:

| Forbidden | Why |
|---|---|
| Game files outside a pak (a `WildLifeC/` folder in the archive) | There is one way to package a mod: paks. |
| A `.pak` anywhere but directly in `Paks/` | Readers only look there. |
| `.utoc`, `.ucas` files | Their content cannot be listed like a pak's. |
| Executables and scripts (`.exe`, `.dll`, `.bat`, `.ps1`, …), in the archive or in a pak | A mod is data. |
| Other archives (`.zip`, `.7z`, `.mod`…), in the archive or in a pak | Their content could not be checked. |
| The game's merged row tables (see [3.1](#31-merged-row-tables)), in a pak or not | They would erase every other mod's entries. |
| Manager state (`Enabled.dat`, `meta.json`, load order, …) | It belongs to the player's install, not to the mod. |

Any other file at the root, except a `.txt`, SHOULD be ignored by readers.

### 3.1 Merged row tables

Managers build these tables from the rules of every installed mod. A mod MUST NOT ship its own copy at these paths,
inside a pak or not (any extension, case-insensitive):

```
WildLifeC/Content/DataTables/DT_ClothesOutfit
WildLifeC/Content/DataTables/DT_Tattoo
WildLifeC/Content/DataTables/NPC/DT_GameCharacterOutfits
WildLifeC/Content/DataTables/NPC/DT_GameCharacterCustomization
WildLifeC/Content/DataTables/NPC/DT_NPCStaticData
WildLifeC/Content/DataTables/NPC/DT_NPCData_Sandbox
```

A mod describes its entries in its `.txt` rules instead.

### 3.2 Mods without rule files

Rule files tell a manager which entries to add to the game's tables: a new outfit, a hairstyle, a character.
Some mods add nothing to those tables: an in-game interface, replaced textures or sounds, an old mod that only
exists as a pak. Such a mod has **no `.txt`** and is called *assets-only*.

- A manager installs the paks of an assets-only mod as they are and changes no table for it.
- There is no "ignore me" rule file. The absence of rule files is the signal.
- A mod without rule files whose `Categories` normally need rules (`Outfit`, `Hair`, `Beard`, `Skin`,
  `Pubic Hair`, `Eyes`, `Eyeliner`, `Eyeshadow`, `Lipstick`, `Tanlines`, `Fur`, `Character`) is *valid with
  warnings*: the author most likely forgot the file.
- An assets-only mod usually replaces files of the game. When two enabled mods provide the same path under
  `WildLifeC/`, only one can win: a manager SHOULD tell the player.

### 3.3 Pak files

A pak is the archive format of Unreal Engine, the one the game loads. Inside it, every file is at the path it has in
the game, under `WildLifeC/`, for example `WildLifeC/Content/…/SK_MyOutfit.uasset` (mount point `../../../`).

Every pak of a mod MUST:

- be an Unreal Engine pak of **version 8 to 11**;
- have **no encryption**, neither of its index nor of its files;
- keep its **full directory index**, so that its files can be listed without unpacking it;
- hold **only files under `WildLifeC/`**.

Its files SHOULD be uncompressed or compressed with Zlib, which UnrealPak and repak both read. A manager MAY install
the paks as they are, or unpack them to merge or filter their files: that is its choice.

Tools that make a conforming pak include UnrealPak (Unreal Engine 5.4) and repak (`repak pack --version V11`).

## 4. `mod.dat`

Plain text, **UTF-8 without BOM**, one entry per line:

```
Key = Value
```

- The key is everything before the first `=`. Spaces around the key and the value are trimmed.
- Writers MUST write `Key = Value` with one space on each side of `=`. Readers MUST accept any spacing.
- Keys are case-sensitive. A key MUST NOT appear twice.
- Empty lines and lines starting with `#` are ignored.
- A value is a single line. It cannot contain a line break.
- A **list** is values separated by `,`. Spaces around each item are trimmed, empty items are ignored.
  A list item cannot contain a comma.
- Writers SHOULD write every key of the table below, even when its value is empty, in the order given.

### 4.1 Keys

| Key | Required | Type | Rule |
|---|---|---|---|
| `FormatVersion` | yes | integer | `1` for this document |
| `ModID` | no | UUID | see [4.2](#42-modid) ; the key is written, the value MAY be empty |
| `ModName` | yes | text | name shown to players |
| `ModAuthor` | no | text | |
| `ModVersion` | yes | version | see [4.3](#43-modversion) |
| `SupportedWLVersions` | yes | list | see [4.4](#44-supportedwlversions) |
| `ModURL` | no | URL | page of the mod |
| `Categories` | yes | list | see [4.5](#45-categories) |
| `Characters` | yes | list | see [4.6](#46-characters) ; the key is required, the value MAY be empty |
| `Dependencies` | no | list of `ModID` | mods that must also be installed ; items that are not a UUID are ignored |
| `Incompatibilities` | no | list of `ModID` | mods that must not be enabled together with this one |

### 4.2 `ModID`

The identity of the mod: what tells an application that two files are two versions of the same mod.

- **Form:** a random UUID, version 4, written in its usual text form:
  `xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx` (hexadecimal digits, `y` is `8`, `9`, `a` or `b`).
  Pattern: `^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$`
- Writers SHOULD write it in lowercase. Readers compare it case-insensitively.
- It is **generated once**, when the mod is created, by any tool: every programming language, every operating
  system and many web pages can produce one. No registry and no coordination are needed.
- It **never changes** during the life of the mod, even when the mod or its file is renamed. Two versions of the
  same mod share it. Two different mods never do: do not copy it from another mod.

Example: `3f2b8c1e-9a4d-4e7b-b6f0-2d5c8a1e7f93`.

**`ModID` is optional.** A mod with an empty `ModID` is valid; applications simply cannot follow its updates by
identifier. A value that is not a version 4 UUID is *not conventional*: readers MUST treat it as empty, and MUST
NOT refuse to install the mod because of it.

A `ModID` is unique, not secret: anyone can copy one. It identifies a mod, it does not prove who made it.
See section [5](#5-reader-rules), rule 6.

### 4.3 `ModVersion`

Three integers, `MAJOR.MINOR.PATCH`, for example `1.0.0`. Versions are compared number by number, left to right.
A new file for the same mod MUST have a higher version.

### 4.4 `SupportedWLVersions`

The game builds the author has tested the mod on.

- Either the single value `All`,
- or a list of **exact build names**, as published in the build list (section [6](#6-game-builds)), for example
  `2026.03.26_Shipping_Full_Build_1`.

A reader compares each item with the installed build by **exact equality**. There is no engine version and no
wildcard other than `All`.

When the installed build is not in the list, the manager **SHOULD warn** the player and **MUST NOT refuse** to
install or enable the mod for that reason alone. A build released after the mod is not, by itself, a sign that the
mod is broken.

### 4.5 `Categories`

What the mod is. Compared case-insensitively. Known values:

`Outfit`, `Hair`, `Beard`, `Skin`, `Pubic Hair`, `Eyes`, `Eyeliner`, `Eyeshadow`, `Lipstick`, `Tanlines`, `Fur`,
`Audio`, `Character`, `Other`

A reader that meets a value it does not know treats it as `Other`.

### 4.6 `Characters`

The characters the mod applies to, by their name in the game data of the build, or the single value `All`.
The value is empty for a mod that adds a new character instead of targeting existing ones.

## 5. Reader rules

These rules are what keeps the format durable.

1. **Unknown keys** in `mod.dat` MUST be ignored, never treated as an error. A tool that rewrites `mod.dat` MUST keep them.
2. **`FormatVersion` higher than the reader knows:** the reader SHOULD still load the mod using the keys it
   understands, and SHOULD tell the player the file was made for a newer format.
3. **No `FormatVersion`: legacy mod.** Readers MUST still accept it. For a legacy mod:
   - `ModID` follows the same rule as in format 1: a version 4 UUID is used, anything else counts as empty;
   - `ModVersion`, `SupportedWLVersions` may be missing or free-form; a value that cannot be read is "unknown";
   - `SupportedWLVersions = All Versions` means `All`; an engine version such as `UE5.4` means "unknown";
   - the rule files are at the root;
   - the game files are loose under `WildLifeC/`, or in paks;
   - the icon may be `icon.png`, `icon.jpeg` or `icon.webp`;
   - `Dependencies` and `Incompatibilities` may hold mod names instead of `ModID`s.
4. **Dependencies:** a missing dependency SHOULD be reported to the player. Whether the manager blocks or installs
   it automatically is the manager's choice.
5. **Mods without a usable `ModID`** are installed like any other. An application follows them by its own means
   (for example the place it downloaded them from) or not at all.
6. **Updates and trust.** Same `ModID` and a higher `ModVersion` means a newer version of the same mod. Because a
   `ModID` can be copied, an application SHOULD only accept an update from the source the mod came from, or from a
   library that ties each `ModID` to the account that first published it.
7. **Validation outcome:** a file is *valid*, *valid with warnings*, *legacy*, or *invalid*. Only a violation of a
   MUST in sections 2 to 4, on a file that declares `FormatVersion`, makes it invalid.

## 6. Game builds

The reference list of build names is public:

```
GET https://minervha.shop/api/datatables/manifest
```

```json
{ "builds": [ { "name": "2026.03.26_Shipping_Full_Build_1", "size": 6607964,
                "checksum": "sha256:…", "created_at": "2026-03-27T12:58:46Z" } ] }
```

Each build's game data tables can be downloaded at `https://minervha.shop/api/datatables/<name>.zip` and checked
against `checksum`. Any application may use them.

A build name starts with the build date, `YYYY.MM.DD`.

### 6.1 Finding the installed build (informative)

Minervha Studio reads `Manifest_UFSFiles_Win64.txt`, next to the game's executable, and takes the date of its last
dated line (the `WildLifeC/Content/Paks/WildLifeC-Windows.pak` entry). The installed build is the build of the list
whose name starts with that date. When the file is missing, the modification date of the executable is used.

When several builds share the same date, the date alone is not enough. Matching the full timestamp of that line
against the list is the exact method; it is not yet exposed in the public build list.

## 7. Example

```
FormatVersion = 1
ModID = 3f2b8c1e-9a4d-4e7b-b6f0-2d5c8a1e7f93
ModName = Black Dress
ModAuthor = Minervha
ModVersion = 1.0.0
SupportedWLVersions = 2026.03.26_Shipping_Full_Build_1
ModURL = https://minervha.shop
Categories = Outfit
Characters = Maya,Tanya
Dependencies =
Incompatibilities =
```

Sample files, valid and invalid, are in [`examples/`](examples/). Guides, scenarios and the reasons behind each rule
are in the [documentation](../docs/index.md).

## 8. Evolution

The format can evolve with the needs of the community: creators, players and application authors can propose a
change. The rules below make sure that an evolution never breaks the mods that already exist.

- New optional keys can be added to format 1 at any time: old readers ignore them.
- A change that old readers cannot ignore requires `FormatVersion = 2` and a new document.
- A manager converting to its own internal format MUST NOT lose the keys of `mod.dat`.
