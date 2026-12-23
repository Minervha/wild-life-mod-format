# Glossary

The words used in these pages.

| Term | Meaning |
|---|---|
| **[Assets-only](../../spec/wild-life-mod-format-1.md#32-mods-without-rule-files) mod** | A mod without any [rule file](../guides/rule-files.md). It adds or replaces game files and adds nothing to the [shared tables](../../spec/wild-life-mod-format-1.md#31-merged-row-tables) |
| **[Build](../guides/game-builds.md)** | One release of the game, named like `2026.09.25_Shipping_Full_Build_1` |
| **Build list** | The public list of [build names](../guides/game-builds.md), used for [`SupportedWLVersions`](../guides/mod-dat.md#supportedwlversions) |
| **Cooked files** | The `.uasset` / `.uexp` files Unreal Engine produces from a project, ready to be loaded by the game |
| **Format 1** | The rules described here, approved by Minervha. Archives declare `FormatVersion = 1`. Record the repository commit to identify the rules under test |
| **Legacy mod** | A `.mod` without [`FormatVersion`](../guides/mod-dat.md#formatversion). Still accepted by readers |
| **Loose files** | Game files stored one by one, as opposed to packed inside a `.pak`. Only legacy mods carry them |
| **[`mod.dat`](../guides/mod-dat.md)** | The text file at the root of a mod that describes it |
| **Mod manager** | An application that installs mods into the game. Also called a reader, or an application |
| **[`ModID`](../guides/mod-id-and-updates.md)** | The identity of a mod: a random [UUID](../guides/mod-id-and-updates.md#how-to-get-one) that never changes |
| **`.pak`** | The archive format of Unreal Engine, the one the game loads. A format 1 mod carries one or more paks in `Paks/` |
| **Reader / writer** | A program that reads `.mod` files / a program that produces them |
| **Rule file** | A `.txt` in the `AutoMod/` folder of a mod that describes entries to add to the game's shared tables |
| **Shared tables** | The game tables every mod contributes to: outfits, customisation options, tattoos, characters, Sandbox props |
| **[Specification](../../spec/wild-life-mod-format-1.md)** | The normative text of the format. Guides explain it; it wins in case of disagreement |
| **UUID** | A universally unique identifier. Version 4 means "random" |
| **[Verdict](validator-codes.md)** | The outcome of validation: valid, valid with warnings, legacy, invalid or unsupported format |
