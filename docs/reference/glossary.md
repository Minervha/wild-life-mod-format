# Glossary

The words used in these pages.

| Term | Meaning |
|---|---|
| **Assets-only mod** | A mod without any rule file. It adds or replaces game files and adds nothing to the shared tables |
| **Build** | One release of the game, named like `2026.09.25_Shipping_Full_Build_1` |
| **Build list** | The public list of build names, used for `SupportedWLVersions` |
| **Cooked files** | The `.uasset` / `.uexp` files Unreal Engine produces from a project, ready to be loaded by the game |
| **Format 1** | The rules described here, declared by `FormatVersion = 1` |
| **Legacy mod** | A `.mod` without `FormatVersion`. Still accepted by readers |
| **Loose files** | Files stored one by one in the archive, as opposed to packed inside a `.pak` |
| **`mod.dat`** | The text file at the root of a mod that describes it |
| **Mod manager** | An application that installs mods into the game. Also called a reader, or an application |
| **`ModID`** | The identity of a mod: a random UUID that never changes |
| **`.pak`** | The archive format the game loads. Built by a mod manager, never shipped inside a `.mod` |
| **Reader / writer** | A program that reads `.mod` files / a program that produces them |
| **Rule file** | A `.txt` in the `AutoMod/` folder of a mod that describes entries to add to the game's shared tables |
| **Shared tables** | The game tables every mod contributes to: outfits, customisation options, tattoos, characters |
| **Specification** | The normative text of the format. Guides explain it; it wins in case of disagreement |
| **UUID** | A universally unique identifier. Version 4 means "random" |
| **Verdict** | The outcome of validation: valid, valid with warnings, legacy, or invalid |
