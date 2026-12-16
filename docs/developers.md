# For app developers

How to read, install and distribute `.mod` files in your application. The normative rules are in the
[specification](../spec/wild-life-mod-format-1.md); this page is the practical path through them.

## 1. Read a `.mod`

1. Open it as a ZIP. Reject entries with `..`, absolute paths or drive letters. Bound what you extract
   (entry count, total size, compression ratio): a `.mod` comes from the internet.
2. Read `mod.dat` as UTF-8: one `Key = Value` per line, any spacing around `=`, `#` for comments.
3. Keep keys you do not know. Never fail on them.
4. No `FormatVersion` → a *legacy* mod. Accept it: same `ModID` rule as below;
   unreadable version or builds are "unknown".

A good reader ends with one of four outcomes: valid, valid with warnings, legacy, invalid. Run yours against the
[sample files](../spec/examples/); `expected.tsv` gives the expected outcome for each. The
[reference validator](../validator/) is a small, readable implementation of these rules.

## 2. Install

A `.mod` holds **loose cooked files** under `WildLifeC/`, never a pak. Your application turns them into what the
game loads:

- **Pack** the files of the enabled mods into your pak, keeping their paths.
- **Rule files** (`.txt` at the root) describe entries to add to the game's shared tables. Build those tables from
  the rules of every enabled mod, on top of the tables of the installed build. See [Rule files](rule-files.md).
- **No rule file** → assets-only mod: pack its files, change no table.
- A mod never ships the shared tables themselves. If you meet one that does, refuse it or drop those files: it
  would erase the other mods' entries.

Keep your own state (enabled, load order) outside the `.mod`.

## 3. Game builds

Tables differ from one game build to the next, so you need to know which build is installed.

- **The list of builds:** `GET https://minervha.shop/api/datatables/manifest`
- **The tables of a build:** `https://minervha.shop/api/datatables/<name>.zip`, to check against the manifest's
  `checksum`.
- **The installed build:** read `Manifest_UFSFiles_Win64.txt` next to the game's executable, take the date of the
  `WildLifeC/Content/Paks/WildLifeC-Windows.pak` line, and pick the build whose name starts with that date
  (`YYYY.MM.DD`). Two builds can share a date: see the specification, section 6.1.

Compare the installed build name with the mod's `SupportedWLVersions` by exact equality. `All` matches everything.
**No match → warn, never block.**

## 4. Dependencies and conflicts

- `Dependencies`: list of `ModID`. Report a missing one; installing it automatically is your choice. Ignore items
  that are not a UUID.
- `Incompatibilities`: list of `ModID`. Do not enable both silently.
- Two enabled mods providing the same path under `WildLifeC/`: only one wins. Tell the player.

## 5. Updates

`ModID` is a version 4 UUID. Compare it case-insensitively.

- Same `ModID` + higher `ModVersion` (compared number by number) = an update. Replace, do not duplicate.
- A renamed file or a new `ModName` with the same `ModID` is still the same mod.
- **Empty or not a UUID → no identifier.** Install the mod anyway. Never refuse a mod for its `ModID`. Follow it by
  your own means, or not at all.
- **A `ModID` can be copied.** Only accept an update from the source the mod came from, or from a library that
  ties each `ModID` to the account that first published it. Do not replace an installed mod with a file from
  somewhere else just because the `ModID` matches.

## 6. Your own internal format

Converting a `.mod` into an internal package is fine. Do not lose any key of `mod.dat` on the way, including the
ones you do not use, so the mod can be exported back unchanged.

## 7. Getting mods

The catalogue API of minervha.shop is being documented separately. This page will link to it when it is public.
