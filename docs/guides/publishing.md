# Publishing a mod

> **For:** mod creators

**In short**

- Validate the archive and test it in each manager and game build you plan to support.
- To update: same [`ModID`](mod-id-and-updates.md), higher [`ModVersion`](mod-dat.md#modversion).
- **After a game update**: test, add the [build name](game-builds.md), publish again.

> **Check manager support.** Before publishing a Format 1 mod, verify that the available releases of your
> target managers support the convention.

## Before you publish

1. Run the [validator](../../validator/) and fix every `ERROR`:

   ```
   python wlmod_validate.py MyMod.mod
   ```

2. Read the warnings. See [Validator messages](../reference/validator-codes.md).
3. Install your own `.mod` in a [mod manager](../reference/glossary.md) and look at it in the game.

### Checklist

| Check | Why |
|---|---|
| [`mod.dat`](mod-dat.md) is at the top level of the archive | Otherwise no application finds it |
| [`ModID`](mod-id-and-updates.md) is your own [UUID](mod-id-and-updates.md#how-to-get-one), the same as in your previous version | Otherwise players get a duplicate instead of an update |
| [`ModVersion`](mod-dat.md#modversion) is higher than the last one you published | Otherwise applications see nothing new |
| Every build in [`SupportedWLVersions`](mod-dat.md#supportedwlversions) is one you tested | Players trust this line |
| At least one pak directly in `Paks/` | One pak per mod is recommended. Programs and nested archives are forbidden |
| Paks use V11/Oodle where possible | Format 1 allows only Oodle-compressed or stored entries. Repack Zlib archives before publishing |
| No copy of the game's [shared tables](../../spec/wild-life-mod-format-1.md#31-merged-row-tables) | It would erase other mods' content. Use a [rule file](rule-files.md) |
| Each new entry in a shared table has a usable rule | Install it and verify that the entry appears in the game |

## Where to publish

Anywhere. A `.mod` is a self-contained file: a site, a Discord message, a shared folder.

A site that supports the format can do more with it: show the right builds, offer updates, list what your mod
needs. Such a site may add a [`ModID`](mod-id-and-updates.md) when yours is empty, while preserving the other
metadata. Download the published file and keep its UUID for later releases from all sources.

## Publishing an update

1. Keep the same [`ModID`](mod-id-and-updates.md).
2. Raise [`ModVersion`](mod-dat.md#modversion): `1.0.0` → `1.0.1` for a fix, `1.1.0` for an addition, `2.0.0` for a rework.
3. Validate and publish the new file.

## After a game update

1. Install the new build and test your mod.
2. If it works, add the new [build name](game-builds.md) to [`SupportedWLVersions`](mod-dat.md#supportedwlversions), raise [`ModVersion`](mod-dat.md#modversion), publish.
3. If it needs a fix, fix it first.

Until you do, players on the new build see a "not tested on your build" warning. They can still use your mod.

## Common mistakes

| Symptom | Cause |
|---|---|
| The mod installs but nothing appears in game | An outfit, hair or character without its [rule file](rule-files.md) |
| Players get a duplicate instead of an update | [`ModID`](mod-id-and-updates.md) changed, or was empty, between two versions |
| "Not tested on your build" on every install | The installed build is missing from [`SupportedWLVersions`](mod-dat.md#supportedwlversions) |
| Other mods' outfits disappear | The mod ships a shared game table. Remove it |
| "mod.dat must be at the root" | The folder itself was zipped, not its content |

---

**Next:** [Scenarios](../scenarios.md) · **Reference:** [Validator messages](../reference/validator-codes.md)
