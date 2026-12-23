# Rule files

> **For:** mod creators and app developers

**In short**

- A rule file is a `.txt` in the `AutoMod/` folder of the mod. It tells a manager which entries to add to the game's tables.
- A mod that adds nothing to those tables has **no rule file at all**.
- This page documents rule files as read by Minervha's table builder; the variants other managers support can differ.

The Wild Life Mod Format only says where rule files go. Their content is described here for convenience.

## Where they go

```
MyOutfit.mod
├─ mod.dat
├─ AutoMod/
│  ├─ MyOutfit_Maya.txt
│  └─ MyOutfit_Tanya.txt
└─ Paks/MyOutfit_P.pak
```

Directly in `AutoMod/`, with any file name and as many files as needed. Mods made before this rule keep them at the
root of the archive: readers accept that too, and the [validator](../../validator/) suggests moving them.

## Syntax

One `Key: Value` per line. Keys are case-sensitive. A missing key means an empty value.

```
ModName: My Outfit
Author: Your Name
Character: Maya
Variant: Add
```

`Variant` selects the kind of entry. **Without a `Variant` line, or with an unknown value, the file is read as
`Add`** (a new outfit). This is why a mod that adds nothing ships no rule file at all, rather than an empty one.

## Variants

| `Variant:` | Adds | Main keys |
|---|---|---|
| `Add` (default) | A new outfit for a character | `Character`, `[CLOTHING_ID]`, `[CLOTHING_NAME]`, `NameMap`, slot keys |
| `Port` | An existing outfit to another character | `Character`, `[CLOTHING_ID]` |
| `Character Customization` | Hair, skin, make-up… options | `Character`, `NameMap`, one line per option |
| `Tattoo` | A tattoo (not tied to a character) | `NameMap`, `[TATTOO_…]` keys |
| `Character` | A new character | `[CHARACTER_…]` keys |
| `Outfit Set` | Shares one character's outfits with another | `[OUTFITS_FROM]`, `[OUTFITS_TO]` |
| `Props` | Props in the Sandbox menu (not tied to a character) | `NameMap`, one `Prop:` line per prop |

`NameMap` is a comma-separated list of the asset names the entry refers to.

### `Add`: slot keys

An outfit has five slots: `HEAD`, `CHEST`, `HANDS`, `LEGS`, `FEET`. For each slot, replace `SLOT` by its name:

| Key | Meaning |
|---|---|
| `[SLOT_MESH_PATH]`, `[SLOT_MESH_NAME]` | The mesh of the slot |
| `[SLOT_SEX_MESH_PATH]`, `[SLOT_SEX_MESH_NAME]` | The mesh used in sex scenes |
| `[SLOT_ICON_PATH]`, `[SLOT_ICON_NAME]` | The icon |
| `[SLOT_FURMASK_PATH]`, `[SLOT_FURMASK_NAME]`, `[SLOT_SEX_FURMASK_PATH]`, `[SLOT_SEX_FURMASK_NAME]` | Fur masks |
| `[SLOT_PHYSICSAREAS]`, `[SLOT_FLEXREGIONS]` | Integers |
| `[SLOT_MORPHTARGET]`, `[SLOT_MORPHTARGETVALUE]` | Morph target and its value |
| `[SLOT_CONSTRAINTPROFILE]`, `[SLOT_AROUSALBLEND]` | Constraint profile, arousal blend |

### `Character Customization`: option lines

One line per option, the key being the kind of option:

```
Hair: <asset path>, <asset name>, <physics path>, <physics name>
Skin: <asset path>, <asset name>
```

Kinds: `Hair`, `Beard`, `Skin`, `PubicHair`, `Eyes`, `EyeLiner`, `EyeShadow`, `Lipstick`, `Tanlines`.
Each takes an asset path and name. Minervha's table builder also reads a physics path and name as the third
and fourth values for `Hair` when supplied.

### `Tattoo`

`[TATTOO_ID]`, `[TATTOO_DISPLAY_NAME]`, `[TATTOO_TEXTURE_PATH]`, `[TATTOO_TEXTURE_NAME]`, `[TATTOO_ICON_PATH]`,
`[TATTOO_ICON_NAME]`, `[TATTOO_UV_SET]`, `[TATTOO_TRADER_TYPE]`, `[TATTOO_COLOR_R]`, `[TATTOO_COLOR_G]`,
`[TATTOO_COLOR_B]`, `[TATTOO_COLOR_A]`, `[TATTOO_COVERED_SLOTS]`, `[TATTOO_COST]`.

### `Character`

`[CHARACTER_ID]`, `[CHARACTER_DISPLAY_NAME]`, `[CHARACTER_BASE]`, `[CHARACTER_MESH_PATH]`, `[CHARACTER_MESH_NAME]`,
and optionally `[CHARACTER_NPC_TEMPLATE]`, `[CHARACTER_PROFILE]`, `[CHARACTER_OUTFITS]`.

### `Props`

One `Prop:` line per prop, as many as needed in one file. This is the syntax WLMM writes.

```
ModName: Picnic
Author: Your Name
Variant: Props
NameMap: Picnic_Meat,/Game/Mods/Picnic/T_Meat,T_Meat,/Game/Mods/Picnic/SM_Meat,SM_Meat
Prop: Picnic_Meat | Fried Meat | Food | /Game/Mods/Picnic/T_Meat | /Game/Mods/Picnic/SM_Meat | None | None | 0,0,0 | 0,0,0 | True | 0,0,0 | 0,0,0 | 32,32,32 | None | None | True
```

A line holds 16 values in this order, separated by vertical bars. Write `None` for an asset the prop does not use. The values
are explained in [`Prop` values](#prop-values).

## Field values

Bit values and names below come from the game's own enumerations (build `2026.09.25_Shipping_Full_Build_1`).
What the game *does* with them is marked **observed** when it is deduced from the game's own outfits rather than
read in its code.

### `[SLOT_PHYSICSAREAS]`: body areas

A sum of these values:

| Value | Area | Value | Area |
|---|---|---|---|
| 1 | All | 4096 | LeftLeg |
| 2 | Spine | 8192 | RightLeg |
| 4 | Head | 16384 | LeftFoot |
| 8 | LeftBreast | 32768 | RightFoot |
| 16 | RightBreast | 65536 | Hair |
| 32 | LeftButt | 131072 | UpperBelly |
| 64 | RightButt | 262144 | LowerBelly |
| 128 | Tail | 524288 | Back |
| 256 | Penis | 1048576 | LeftHand |
| 512 | Balls | 2097152 | RightHand |
| 1024 | LeftArm | 4194304 | LeftThigh |
| 2048 | RightArm | 8388608 | RightThigh |

**Observed:** the areas of the body whose physics stays active while the slot is worn. Common values in the game:

| Slot | Value | Meaning |
|---|---|---|
| Chest | `24` | Both breasts (most outfits) |
| Chest | `917528` | Breasts, belly and back (the naked body) |
| Chest | `0` | None (armour) |
| Legs | `12583008` | Thighs and butt (most outfits) |
| Legs | `12583904` | Thighs, butt, tail, penis, balls (the naked body) |
| Legs | `12582912` | Thighs only |
| Head | `65536` | Hair |
| Hands, Feet | `0` | |

### `[SLOT_FLEXREGIONS]`: muscle flex regions

A sum of these values:

| Value | Region | Value | Region |
|---|---|---|---|
| 1 | RightArmUpper | 64 | Neck |
| 2 | LeftArmUpper | 128 | RightLegUpper |
| 4 | RightArmLower | 256 | LeftLegUpper |
| 8 | LeftArmLower | 512 | RightLegLower |
| 16 | RightShoulder | 1024 | LeftLegLower |
| 32 | LeftShoulder | 2048 | Spine |

**Observed** common values: Chest `2160` (spine, neck, shoulders), Hands `15` (arms), Legs `1920` (legs),
Head and Feet `0`.

### `[SLOT_MORPHTARGET]` and `[SLOT_MORPHTARGETVALUE]`

The name of a shape key of the **body** that the slot applies (for example to push the body in under the garment),
and its weight. `null` for none. The weight is `1.0` on almost every outfit of the game.

### `[SLOT_CONSTRAINTPROFILE]`

The name of a physics constraint profile, or `null`. Known names: `BoobsBound`, `Shirt`, `Bra`, `Bikini`, `Wrapped`,
`Wrapped2`, `ChestRigid`, `ClothedCleavageMed`, `ClothedCleavageMed2`, `ShirtPullTogetherSlightly`,
`ShirtPullTogetherSlightly2`, `ShirtPullTogetherMore`, `BraLower`, `BraLowerB`, `BraLowerC`, `SoftButt`.
**Observed:** it limits how the breasts move under the garment.

### Sex meshes and fur masks

`[SLOT_SEX_MESH_*]` is a second mesh for the same slot; the game's own ones carry `Sex` in their name. Empty when
the outfit has none. `[SLOT_FURMASK_*]` and `[SLOT_SEX_FURMASK_*]` are textures that hide the fur of furred
characters under the garment, for each of the two meshes.

### `[TATTOO_COVERED_SLOTS]`: tattoo slots

A sum of these values:

| Value | Slot | Value | Slot |
|---|---|---|---|
| 1 | Face | 64 | LowerArmLeft |
| 2 | Neck | 128 | LowerArmRight |
| 4 | Chest | 256 | LegLeft |
| 8 | Back | 512 | LegRight |
| 16 | UpperArmLeft | 1024 | Custom |
| 32 | UpperArmRight | | |

### `[TATTOO_UV_SET]`, `[TATTOO_TRADER_TYPE]`, `[TATTOO_COST]`

- `[TATTOO_UV_SET]`: `Set1` or `Set2`. Each character also has one; most are `Set1`. Every tattoo of the game is `Set1`.
- `[TATTOO_TRADER_TYPE]`: `Unknown` or `All`.
- `[TATTOO_COST]`: an integer, `100` on most tattoos of the game.

### `Character` keys

- `[CHARACTER_BASE]`: the existing character the new one is copied from (species, animations, physics…). Only the mesh changes.
- `[CHARACTER_NPC_TEMPLATE]`: optional, the existing sandbox character whose settings are copied. Defaults to the base.
- `[CHARACTER_PROFILE]`: optional, the name of an appearance profile.
- `[CHARACTER_OUTFITS]`: optional, the outfit list to use: a character's name or a list name. Empty keeps the base's list.

### `Prop` values

| # | Value | Meaning |
|---|---|---|
| 1 | ID | The name of the row. Saved scenes find the prop by it: never change it once published |
| 2 | Name | The name shown to the player. It cannot contain a vertical bar or a colon |
| 3 | Category | The kind of prop, one of the game's names below |
| 4 | Icon | A texture |
| 5 | Mesh | A static mesh |
| 6 | Skeletal mesh | A skeletal mesh |
| 7 | Actor | An actor. No prop of the game uses it |
| 8 | Pivot offset | `x,y,z` |
| 9 | Placement offset | `x,y,z` |
| 10 | Placement collision | `True` or `False` |
| 11 | Collision box offset | `x,y,z` |
| 12 | Collision box rotation | `pitch,yaw,roll` |
| 13 | Collision box extents | `x,y,z`. `32,32,32` on most props of the game |
| 14 | Blueprint | The path of the blueprint that runs the prop |
| 15 | Blueprint class | Its name followed by `_C` |
| 16 | Distance field lighting | `True` or `False` |

- **Paths** are package paths, such as `/Game/Mods/Picnic/SM_Meat`. The asset has the name of the last part.
- **Numbers** use a decimal point: `0.5`, never `0,5`. The comma separates the three values.
- **Categories:** `Rocks`, `Decorations`, `Flora`, `Furniture`, `Food`, `Assorted`, `Effects`, `Lights`,
  `Architecture`, `Prototype`, `Weapons`, `Automation`, `UI`.
- **Put the name of the mod in the ID** (`Picnic_Meat`). An ID that already exists in the game replaces that prop.
- **Observed:** a prop appears with or without a blueprint. `BP_SandboxProp_XPropBase`, the most common one in the
  game, only shows a static mesh: a skeletal mesh on it is invisible.

## Not established yet

- The exact in-game effect of physics areas, flex regions and constraint profiles (their names are known, their
  behaviour is observed, not read from the game's logic).
- What `[SLOT_AROUSALBLEND]` does. It is a number; the game uses values from `0` to `4`.
- When the game switches to the sex mesh.
- The effect of `[TATTOO_TRADER_TYPE]`, and of a tattoo whose UV set differs from the character's.

---

**Next:** [Game builds](game-builds.md) · **Related:** [Installing mods](installing.md)
