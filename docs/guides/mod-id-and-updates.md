# ModID and updates

> **For:** mod creators and app developers

**In short**

- `ModID` is a random UUID, **generated once**. It says "these two files are the same mod".
- Same `ModID` and a higher [`ModVersion`](mod-dat.md#modversion) **is an update**.
- It is **optional**, and it can be copied: it identifies a mod, **it does not prove who made it**.

## What it looks like

```
ModID = 3f2b8c1e-9a4d-4e7b-b6f0-2d5c8a1e7f93
```

A UUID version 4: 32 hexadecimal digits in five groups, with a `4` at the start of the third group and `8`, `9`,
`a` or `b` at the start of the fourth. Write it in lowercase; readers compare it without regard to case.

## How to get one

| Where you create your mod | How |
|---|---|
| In a [mod manager](../reference/glossary.md) or a creation tool | It generates one for you |
| By hand, on Windows | PowerShell: `[guid]::NewGuid()` |
| By hand, anywhere | Any "UUID v4 generator" web page, or `uuidgen` on macOS and Linux |
| You publish on a site that supports the format | The site can add one to a mod that has none |

There is no registry and nobody to ask. Two tools that never heard of each other produce identifiers that cannot
collide in practice.

## The three rules for creators

1. **Generate it once.** Keep it in your [`mod.dat`](mod-dat.md) for every later version.
2. **Never change it**, even if you rename the mod, change its author name or rename the file.
3. **Never copy it** from another mod. A new mod gets a new `ModID`, including a variant of an existing one.

## What it is used for

| Use | How |
|---|---|
| **Updates** | Same `ModID`, higher [`ModVersion`](mod-dat.md#modversion): a newer version of the same mod |
| **Duplicate detection** | A matching UUID identifies a candidate duplicate. Use provenance before replacing a copy |
| **Dependencies** | A mod names the mods it needs by their `ModID` |
| **Surviving renames** | Name, author and file name can change freely |
| **A shared reference** | A site, a manager and another manager all mean the same mod |
| **Lists of mods** | A preset or a pack can say "these mods are required" |
| **Player state** | Enabled, load order and favourites follow the mod, not its file |

## When there is no `ModID`

| The mod has | What happens |
|---|---|
| A version 4 UUID | Applications can track versions and apply their source policy |
| An empty `ModID` | Applications can install it and may track updates by another means |
| Something else (`MyMod`, `author.name`…) | Read as empty. Never an error |

**An application never refuses to install a mod because of its `ModID`.** It may follow such a mod by its own
means, for example the page it was downloaded from, or not at all.

## Trust: a `ModID` can be copied

Anyone can read a `ModID` and paste it into another file. The format cannot prevent that, and does not try to.
The protection is in where an update comes from:

- **App developers:** accept an update only from the source the mod came from, or from a library that ties each
  `ModID` to the account that first published it. Do not replace an installed mod with a file found elsewhere just
  because its `ModID` matches and its version is higher.
- **Libraries and sites:** refuse a `ModID` that already belongs to another account.
- **Creators:** if someone publishes under your `ModID`, report it to the site it was published on.

---

**Next:** [Publishing a mod](publishing.md) · **Why this design:** [Design decisions](../design-decisions.md)
