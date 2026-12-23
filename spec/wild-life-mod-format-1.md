# Wild Life Mod Format 1

**Status:** Format 1, approved by Minervha on 2026-12-18, Oodle revision on 2026-12-19, Sandbox props revision on 2026-12-23. Archives use `FormatVersion = 1`.
**Scope:** how a Wild Life mod is packaged and described, so that any mod manager can read the same file.

The key words MUST, MUST NOT, SHOULD and MAY are used as in [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119).

## 1. Goals

- One file per mod, readable by any manager that implements this convention.
- Content whose list of files can be checked before it reaches a player's game.
- A stable identity and a comparable version, so libraries and auto-updates work across applications.
- Room to evolve without breaking the mods already published.

The format describes the package. It does not redefine the content of the rule files (`.txt`, known as AutoMod
rules) nor the content of the game files themselves. There is no `.collection` file in this format.

## 2. Container

A mod is a single ZIP archive with the extension **`.mod`**.

- Compression: stored or deflate. No encryption, no multi-volume archive.
- Entry names MUST be relative paths separated by `/`, with no empty, `.` or `..` component and no drive
  prefix. A directory entry ends with `/`.
- Entry names retain their case. A path MUST appear only once, regardless of case, and MUST NOT be both a file
  and a directory.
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
| Manager state (`Enabled.dat`, `meta.json`, load order, …), in the archive or in a pak | It belongs to the player's install. |

Any other file at the root, except a `.txt`, SHOULD be ignored by readers.

### 3.1 Merged row tables

Managers build these tables from the rules of every enabled mod. A mod MUST NOT ship its own copy at these paths,
inside a pak or not (any extension, case-insensitive):

```
WildLifeC/Content/DataTables/DT_ClothesOutfit
WildLifeC/Content/DataTables/DT_Tattoo
WildLifeC/Content/DataTables/NPC/DT_GameCharacterOutfits
WildLifeC/Content/DataTables/NPC/DT_GameCharacterCustomization
WildLifeC/Content/DataTables/NPC/DT_NPCStaticData
WildLifeC/Content/DataTables/NPC/DT_NPCData_Sandbox
WildLifeC/Content/DataTables/Sandbox/DT_SandboxProps
```

A mod describes its entries in its `.txt` rules instead.

### 3.2 Mods without rule files

Rule files tell a manager which entries to add to the game's tables: a new outfit, a hairstyle, a character, a Sandbox prop.
Some mods add nothing to those tables: an in-game interface, replaced textures or sounds, an old mod that only
exists as a pak. Such a mod has **no rule files** and is called *assets-only*.

- A manager installs the paks of an assets-only mod as they are and changes no table for it.
- There is no "ignore me" rule file. The absence of rule files is the signal.
- A mod without rule files whose `Categories` normally need rules (`Outfit`, `Hair`, `Beard`, `Skin`,
  `Pubic Hair`, `Eyes`, `Eyeliner`, `Eyeshadow`, `Lipstick`, `Tanlines`, `Tattoo`, `Fur`, `Character`, `Prop`) is
  *valid with warnings*: the author most likely forgot the file.
- An assets-only mod usually replaces files of the game. When two enabled mods provide the same path under
  `WildLifeC/`, only one can win: a manager SHOULD tell the player.

### 3.3 Pak files

A pak is the archive format of Unreal Engine, the one the game loads. Use `../../../` as its normal mount point.
After applying the mount point and removing that prefix, each path is the file's game path under `WildLifeC/`.
For example, the mount point `../../../WildLifeC/` with the entry `Content/Example.uasset` resolves to
`WildLifeC/Content/Example.uasset`.

Every pak of a mod MUST:

- be an Unreal Engine pak of **version V8B, V10 or V11**. Writers SHOULD use V11;
- have **no encryption**, neither of its index nor of its files;
- keep its **full, readable directory index**, so that its files can be listed without unpacking it. Use the
  sequential index for V8B;
- hold **at least one file**, with all files **under `WildLifeC/`** after applying the mount point. The resulting paths MUST be relative
  and contain no empty, `.` or `..` component or drive prefix. Check the directory and shared-table paths
  without regard to case.

Writers SHOULD use Oodle compression. A compressed entry MUST use Oodle. Uncompressed entries are valid,
including a pak that contains only uncompressed entries. Zlib and other pak compression methods are excluded
from format 1. This restriction applies to the inner pak, independent of the ZIP compression allowed in section 2.

Each of the five 32-byte compression name slots in the pak footer MUST be either all zero bytes (unused) or
the ASCII name `Oodle` followed by zero padding. An entry with method index 0 is stored uncompressed. Any other
method index MUST refer to one of the declared Oodle slots, numbered 1 to 5 in footer order. This applies to
the sequential entries used by V8B and to both encoded and unencoded entries used by V10 and V11. Other named
methods in the footer are invalid even if no entry references them.

A manager MAY install the paks as they are, or unpack them to merge or filter their files. Its unpacking tool
MUST support Oodle to read all conforming paks. Use repak with Oodle support (`repak pack --version V11
--compression Oodle`) or UnrealPak (Unreal Engine 5.4) configured to produce a conforming Oodle pak.
V8A and V8B both store the number 8 in the pak footer. Readers must distinguish their layouts. V8B has five
compression name slots in the footer and a four-byte compression index in each sequential entry. V8A has
four name slots and a one-byte compression index.

V8A and V9 are excluded from format 1. Repack an existing pak of either variant, or one using a different codec,
with V11 and Oodle before packaging a format 1 mod.

## 4. `mod.dat`

Plain text, **UTF-8 without BOM**, one entry per line:

```
Key = Value
```

- The key is the non-empty text before the first `=`. Spaces around the key and the value are trimmed.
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
| `FormatVersion` | yes | integer | Positive decimal integer, without leading zeros. `1` for this document |
| `ModID` | no | UUID | See [4.2](#42-modid). The value MAY be empty |
| `ModName` | yes | text | name shown to players |
| `ModAuthor` | no | text | |
| `ModVersion` | yes | version | see [4.3](#43-modversion) |
| `SupportedWLVersions` | yes | list | see [4.4](#44-supportedwlversions) |
| `ModURL` | no | URL | page of the mod |
| `Categories` | yes | list | see [4.5](#45-categories) |
| `Characters` | yes | list | See [4.6](#46-characters). The key is required, the value MAY be empty |
| `Dependencies` | no | list of `ModID` | Mods that must also be installed. Ignore items that are not version 4 UUIDs |
| `Incompatibilities` | no | list of `ModID` | Mods that must not be enabled together with this one. Ignore items that are not version 4 UUIDs |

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

Three non-negative integers written in decimal digits, `MAJOR.MINOR.PATCH`, for example `1.0.0`. Versions
are compared number by number, left to right.
A new file for the same mod MUST have a higher version.

### 4.4 `SupportedWLVersions`

The game builds the author has tested the mod on.

- Either the single value `All`,
- or a nonempty list of **exact build names**, as published in the build list (section [6](#6-game-builds)), for example
  `2026.03.26_Shipping_Full_Build_1`.

A reader compares each item with the installed build by **exact equality**. There is no engine version and no
wildcard other than `All`.

When the installed build is known and is not in the list, the manager **SHOULD warn** the player and **MUST NOT refuse** to
install or enable the mod for that reason alone. A build released after the mod is not, by itself, a sign that the
mod is broken.

### 4.5 `Categories`

What the mod is. The list MUST contain at least one value after trimming and dropping empty items. Known values
are compared case-insensitively:

`Outfit`, `Hair`, `Beard`, `Skin`, `Pubic Hair`, `Eyes`, `Eyeliner`, `Eyeshadow`, `Lipstick`, `Tanlines`, `Tattoo`, `Fur`,
`Audio`, `Character`, `Prop`, `Other`

A reader that meets a value it does not know treats it as `Other`.

### 4.6 `Characters`

The characters the mod applies to, by their name in the game data of the build, or the single value `All`.
Leave the value empty when the mod targets no existing character, for example when it adds a new character
or replaces a user interface.

## 5. Reader rules

These rules are what keeps the format durable.

1. **Unknown keys** in `mod.dat` MUST be ignored, never treated as an error. A tool that rewrites `mod.dat` MUST keep them.
2. **`FormatVersion` higher than the reader knows:** the reader SHOULD tell the player the file was made for
   a newer format and read the metadata it understands. It MAY install the mod if it understands the layout
   and can do so safely. A format 1 validator reports that it cannot check the declared format.
3. **No `FormatVersion`: legacy mod.** Readers MUST keep support for older `.mod` files. They still need a
   readable ZIP and a readable root `mod.dat`. Archive safety checks still apply. For a legacy mod:
   - `ModID` follows the same rule as in format 1: a version 4 UUID is used, anything else counts as empty;
   - `ModVersion`, `SupportedWLVersions` may be missing or free-form; a value that cannot be read is "unknown";
   - `SupportedWLVersions = All Versions` means `All`; an engine version such as `UE5.4` means "unknown";
   - the rule files are at the root;
   - the game files are loose under `WildLifeC/`, or in paks. Legacy paks may use older codecs such as Zlib.
     Check their game compatibility before installing them directly. Convert unsupported pak versions if needed;
   - the icon may be `icon.png`, `icon.jpeg` or `icon.webp`;
   - `Dependencies` and `Incompatibilities` may hold mod names instead of `ModID`s.
4. **Dependencies:** a missing dependency SHOULD be reported to the player. Whether the manager blocks or installs
   it automatically is the manager's choice.
5. **Mods without a usable `ModID`** are installed like any other. An application follows them by its own means
   (for example the place it downloaded them from) or not at all.
6. **Updates and trust.** Same `ModID` and a higher `ModVersion` means a newer version of the same mod. Because a
   `ModID` can be copied, an application SHOULD only accept an update from the source the mod came from, or from a
   library that ties each `ModID` to the account that first published it.
7. **Validation outcome:** a format 1 file is *valid*, *valid with warnings*, or *invalid*. Warnings cover
   advisory rules and values the reader can ignore. *Legacy* identifies an older archive. *Unsupported format*
   means the declared version cannot be checked by the validator. Unreadable archives and files outside the
   validator's resource limits can also be rejected. A validation verdict checks packaging and metadata.
   It does not confirm that the assets or AutoMod rules work in the game.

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

The line for `WildLifeC/Content/Paks/WildLifeC-Windows.pak` in `Manifest_UFSFiles_Win64.txt` carries a
timestamp. If that date matches exactly one build name, a reader can offer it as a candidate. The
modification date of the executable is a weaker hint because copying or reinstalling the game can change it.

The public build list does not expose a reference timestamp for that line yet. When several names match the
date, leave the installed build unknown or ask the user to select it. Installation alone does not establish
which builds the creator tested.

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

The community can propose changes. All prototype drafts used `FormatVersion = 1`. The approved Format 1
convention includes the Oodle revision of 2026-12-19 and the Sandbox props revision of 2026-12-23. Use the repository commit to identify the revision tested.
Packages from the earlier Zlib-based draft must be repacked with Oodle,
preserving their `ModID` and increasing `ModVersion` for a new release. Older `.mod` packages without
`FormatVersion` remain legacy.

- New optional keys can be added to Format 1: old readers ignore them.
- A change that old readers cannot ignore requires `FormatVersion = 2` and a new document.
- A manager converting to its own internal format MUST NOT lose the keys of `mod.dat`.
