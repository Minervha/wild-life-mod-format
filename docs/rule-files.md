# Rule files

A rule file is a `.txt` at the root of the mod. It tells a manager which entries to add to the game's tables.
The Wild Life Mod Format only says where rule files go; this page documents their content **as read by Minervha's
table builder**. Other managers read the same files; the variants they support can differ.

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
`Hair` takes four values, the others two.

### `Tattoo`

`[TATTOO_ID]`, `[TATTOO_DISPLAY_NAME]`, `[TATTOO_TEXTURE_PATH]`, `[TATTOO_TEXTURE_NAME]`, `[TATTOO_ICON_PATH]`,
`[TATTOO_ICON_NAME]`, `[TATTOO_UV_SET]`, `[TATTOO_TRADER_TYPE]`, `[TATTOO_COLOR_R]`, `[TATTOO_COLOR_G]`,
`[TATTOO_COLOR_B]`, `[TATTOO_COLOR_A]`, `[TATTOO_COVERED_SLOTS]`, `[TATTOO_COST]`.

### `Character`

`[CHARACTER_ID]`, `[CHARACTER_DISPLAY_NAME]`, `[CHARACTER_BASE]`, `[CHARACTER_MESH_PATH]`, `[CHARACTER_MESH_NAME]`,
and optionally `[CHARACTER_NPC_TEMPLATE]`, `[CHARACTER_PROFILE]`, `[CHARACTER_OUTFITS]`.

## Not covered here

The exact meaning and accepted values of each field (physics areas, flex regions, covered slots…) are not
documented yet. Until they are, the most reliable reference is an existing mod of the same kind.
