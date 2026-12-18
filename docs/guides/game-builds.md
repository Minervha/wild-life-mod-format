# Game builds

> **For:** mod creators and app developers

**In short**

- Every release of the game has a **build name**, such as `2026.09.25_Shipping_Full_Build_1`.
- A mod lists the builds it was **tested on**. One public list gives the names everyone uses.
- If a known installed build is absent from the mod's list, warn the player and allow them to continue.

## Why builds matter

The game's [shared tables](../../spec/wild-life-mod-format-1.md#31-merged-row-tables) (the lists of outfits, hairstyles, characters…) change from one build to the next. A mod
that adds entries to those tables is built against the tables of a given build. The engine version alone does not
tell whether a mod survives a game update; the build does.

## The public build list

```
GET https://minervha.shop/api/datatables/manifest
```

```json
{
  "builds": [
    {
      "name": "2026.03.26_Shipping_Full_Build_1",
      "size": 6607964,
      "checksum": "sha256:2e40f6c2a06e3748d2ed64bc133822ebdde677788f0bb88fea59a781aa23020b",
      "created_at": "2026-03-27T12:58:46Z"
    }
  ]
}
```

- `name` is the build name to write in [`SupportedWLVersions`](mod-dat.md#supportedwlversions), exactly as given.
- A build name starts with the build date: `YYYY.MM.DD`.
- The same names are used by other [mod managers](../reference/glossary.md) for the builds they share.

## The tables of a build

```
https://minervha.shop/api/datatables/<name>.zip
```

The archive holds the game tables of that build. Check it against the `checksum` of the list. Any application may
use these files to build its merged tables.

## For creators: what to write

```
SupportedWLVersions = 2026.09.25_Shipping_Full_Build_1
```

- List the builds you tested on, separated by commas.
- After a game update: test, add the new build name, raise [`ModVersion`](mod-dat.md#modversion), publish.
- `All` is for mods that do not depend on the build at all.

## For app developers: finding the installed build

1. Next to the game's executable, open `Manifest_UFSFiles_Win64.txt`.
2. Find the line of `WildLifeC/Content/Paks/WildLifeC-Windows.pak`. It ends with a timestamp.
3. If its date matches exactly one build name, use that as a candidate.
4. If the file is missing, the modification date of the executable can serve as a hint. Ask the player to choose
   or report the build as unknown if you cannot resolve it.

Two builds can share a date. An exact match by the line's full timestamp requires reference timestamps, which
the public list does not expose. For a creator, the installed build alone does not establish a test result.

## Comparing

| Mod says | Installed build | Result |
|---|---|---|
| `All` | anything | Compatible |
| a list containing the installed build name | | Compatible |
| a list without it | a known build | **Warning**: "not tested on your build" |
| a list | unknown | Unknown: report that the installed build could not be determined |
| unreadable or empty (legacy mod) | | Unknown: say nothing, or a discreet note |

Compare by exact equality, item by item. Do not block installation: most mods keep working across builds, and a
player should not lose a mod because its author has not updated a line of text.

---

**Next:** [ModID and updates](mod-id-and-updates.md) · **Reference:** [Specification, section 6](../../spec/wild-life-mod-format-1.md)
