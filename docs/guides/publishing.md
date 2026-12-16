# Publishing a mod

> **For:** mod creators

**In short**

- Validate, then publish the `.mod` file as it is. The same file works for every manager.
- To update: same `ModID`, higher `ModVersion`.
- After a game update: test, add the build name, publish again.

## Before you publish

1. Run the validator and fix every `ERROR`:

   ```
   python wlmod_validate.py MyMod.mod
   ```

2. Read the warnings. See [Validator messages](../reference/validator-codes.md).
3. Install your own `.mod` in a mod manager and look at it in the game.

### Checklist

| Check | Why |
|---|---|
| `mod.dat` is at the top level of the archive | Otherwise no application finds it |
| `ModID` is your own UUID, the same as in your previous version | Otherwise players get a duplicate instead of an update |
| `ModVersion` is higher than the last one you published | Otherwise applications see nothing new |
| Every build in `SupportedWLVersions` is one you tested | Players trust this line |
| No `.pak`, no program, no archive inside | The format forbids them |
| No copy of the game's shared tables | It would erase other mods' content. Use a [rule file](rule-files.md) |
| An outfit, hair or character has its rule file | Otherwise it installs but never appears |

## Where to publish

Anywhere. A `.mod` is a self-contained file: a site, a Discord message, a shared folder.

A site that supports the format can do more with it: show the right builds, offer updates, list what your mod
needs. Such a site may write into the `mod.dat` of the distributed file, for example to add a `ModID` when yours is
empty. Download your own mod afterwards and keep that `ModID` for your next version.

## Publishing an update

1. Keep the same `ModID`.
2. Raise `ModVersion`: `1.0.0` → `1.0.1` for a fix, `1.1.0` for an addition, `2.0.0` for a rework.
3. Validate and publish the new file.

## After a game update

1. Install the new build and test your mod.
2. If it works, add the new build name to `SupportedWLVersions`, raise `ModVersion`, publish.
3. If it needs a fix, fix it first.

Until you do, players on the new build see a "not tested on your build" warning. They can still use your mod.

## Common mistakes

| Symptom | Cause |
|---|---|
| The mod installs but nothing appears in game | An outfit, hair or character without its rule file |
| Players get a duplicate instead of an update | `ModID` changed, or was empty, between two versions |
| "Not tested on your build" on every install | The installed build is missing from `SupportedWLVersions` |
| Other mods' outfits disappear | The mod ships a shared game table. Remove it |
| "mod.dat must be at the root" | The folder itself was zipped, not its content |

---

**Next:** [Scenarios](../scenarios.md) · **Reference:** [Validator messages](../reference/validator-codes.md)
