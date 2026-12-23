# FAQ

## General

**Is this a new format?**
Partly. It keeps the `.mod` extension and its `mod.dat`, and takes the layout of WLMM's `.wlmm`: rules in
`AutoMod/`, game files in a pak in `Paks/`. Mod managers must be updated to read it. Existing `.mod` files keep
working: without [`FormatVersion`](../guides/mod-dat.md#formatversion) they are read as [legacy mods](glossary.md).

**Who owns it?**
Nobody owns the ability to read or write it. The texts are under CC BY 4.0 and the code under MIT. Changes are
discussed in the open, see [CONTRIBUTING](../../CONTRIBUTING.md).

**Can the format change?**
Yes. It can **evolve with the needs of the community**, and anyone can
[propose a change](../../CONTRIBUTING.md). The approved Format 1 convention includes the Oodle revision.
New optional keys can be added to Format 1. Incompatible changes require a new version. See the
[specification, section 8](../../spec/wild-life-mod-format-1.md#8-evolution).

**Do I need a specific application or website?**
No. A `.mod` can be made by hand, shared anywhere and read by any application that follows the [specification](../../spec/wild-life-mod-format-1.md).

## For creators

**Why a `.pak` and not loose files?**
A pak is the file the game loads: a manager can install it as it is, without unpacking anything. As long
as it is not encrypted, its list of files can still be checked. See
[Design decisions](../design-decisions.md).

**I only have an old `.pak`. Can it become a `.mod`?**
Check its version, compression, readable directory index, encryption and paths against the
[pak rules](../../spec/wild-life-mod-format-1.md#33-pak-files). Repack it with V11/Oodle if it uses an
excluded version or codec. Remove shared tables before repacking. If the mod adds entries to those tables,
provide the rules in `AutoMod/`. See [Scenarios](../scenarios.md).

**Do I need Oodle to package a mod?**
Oodle is the required codec whenever a Format 1 pak uses compression. A pak may also contain stored entries.
Use a pak tool with Oodle support, such as repak, to compress the assets. The outer `.mod` remains a ZIP file.
Earlier Format 1 packages using Zlib need repacking. Legacy archives without `FormatVersion` remain supported.

**Do I need a `ModID`?**
No, but without it applications cannot recognise your updates. It takes ten seconds to generate. See
[ModID and updates](../guides/mod-id-and-updates.md).

**Can I pick a readable `ModID`, like my name and the mod's name?**
No. A readable identifier cannot be unique without a central registry. Anything that is not a [UUID](../guides/mod-id-and-updates.md#how-to-get-one) is ignored.
Your name and the mod's name go in [`ModAuthor`](../guides/mod-dat.md#modauthor) and [`ModName`](../guides/mod-dat.md#modname).

**The game was updated and my mod shows a warning. Is it broken?**
Not necessarily. The warning means "not tested on this build". Test it, add the [build name](../guides/game-builds.md), publish.

**My mod installs but nothing shows up in game.**
Most often an outfit, hair, character or prop without its rule file. See [Rule files](../guides/rule-files.md).

## For app developers

**Must I refuse a mod made for another build?**
No. Warn, never block.

**Must I refuse a mod with a missing or odd `ModID`?**
No. Treat the `ModID` as empty and install the mod.

**What do I do with keys I do not know?**
Ignore them, and keep them if you rewrite [`mod.dat`](../guides/mod-dat.md).

**Can I convert a `.mod` to my own internal format?**
Yes. When exporting again, keep the metadata keys and values, including unknown keys. The ZIP representation
and text formatting can change.

**How do I know my reader is correct?**
Compare your validator with [`expected.tsv`](../../spec/examples/expected.tsv) for the structural
[sample files](../../spec/examples/). Also try real mods and inspect the files and rules the reader keeps.

**Is a matching `ModID` enough to replace an installed mod?**
A `ModID` can be copied. Prefer the original source or a library that binds UUIDs to their first publisher's account.
See [ModID and updates](../guides/mod-id-and-updates.md).
