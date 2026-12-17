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
[propose a change](../../CONTRIBUTING.md). An evolution must not break the mods that already exist: see the
[specification, section 8](../../spec/wild-life-mod-format-1.md#8-evolution).

**Do I need a specific application or website?**
No. A `.mod` can be made by hand, shared anywhere and read by any application that follows the [specification](../../spec/wild-life-mod-format-1.md).

## For creators

**Why a `.pak` and not loose files?**
A pak is the file the game loads: a manager can install it as it is, without unpacking anything. As long
as it is not encrypted, its list of files can still be checked. See
[Design decisions](../design-decisions.md).

**I only have an old `.pak`. Can it become a `.mod`?**
Yes, if it is not encrypted: put it in `Paks/`, write a [`mod.dat`](../guides/mod-dat.md), zip. If it only replaces or adds files, it
needs no rule file. See [Scenarios](../scenarios.md).

**Do I need a `ModID`?**
No, but without it applications cannot recognise your updates. It takes ten seconds to generate. See
[ModID and updates](../guides/mod-id-and-updates.md).

**Can I pick a readable `ModID`, like my name and the mod's name?**
No. A readable identifier cannot be unique without a central registry. Anything that is not a [UUID](../guides/mod-id-and-updates.md#how-to-get-one) is ignored.
Your name and the mod's name go in [`ModAuthor`](../guides/mod-dat.md#modauthor) and [`ModName`](../guides/mod-dat.md#modname).

**The game was updated and my mod shows a warning. Is it broken?**
Not necessarily. The warning means "not tested on this build". Test it, add the [build name](../guides/game-builds.md), publish.

**My mod installs but nothing shows up in game.**
Most often an outfit, hair or character without its rule file. See [Rule files](../guides/rule-files.md).

## For app developers

**Must I refuse a mod made for another build?**
No. Warn, never block.

**Must I refuse a mod with a missing or odd `ModID`?**
No. Treat the `ModID` as empty and install the mod.

**What do I do with keys I do not know?**
Ignore them, and keep them if you rewrite [`mod.dat`](../guides/mod-dat.md).

**Can I convert a `.mod` to my own internal format?**
Yes, as long as no key of `mod.dat` is lost and the mod can be exported back unchanged.

**How do I know my reader is correct?**
Run it against the [sample files](../../spec/examples/) and compare with [`expected.tsv`](../../spec/examples/expected.tsv).

**Is a matching `ModID` enough to replace an installed mod?**
No. A `ModID` can be copied. Accept updates from the source the mod came from. See
[ModID and updates](../guides/mod-id-and-updates.md).
