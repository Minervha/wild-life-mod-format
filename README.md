# Wild Life Mod Format

An open, documented format for Wild Life mods: the **`.mod`** file.

One mod, one file, readable by every mod manager. Creators publish once. Players pick the application they like.
Applications compete on what they do for players, not on which files they can open.

## What a `.mod` is

A ZIP archive with a small text file that describes the mod, and the mod's game files next to it:

```
MyMod.mod
├─ mod.dat          who made it, which version, for which game builds
├─ icon.jpg         optional picture
├─ *.txt            optional rule files
└─ WildLifeC/…      the cooked game files
```

You can make one with any ZIP tool and a text editor.

## Where to go

| You want to… | Read |
|---|---|
| Make and publish a mod | [For mod creators](docs/creators.md), then [Rule files](docs/rule-files.md) |
| Read, install or distribute `.mod` files in your application | [For app developers](docs/developers.md) |
| Know what to do in a specific situation | [Scenarios](docs/scenarios.md) |
| Understand why the format is the way it is | [Design decisions](docs/design-decisions.md) |
| Check a `.mod` file | [Reference validator](validator/) |
| Check the exact rules | [Specification](spec/wild-life-mod-format-1.md) and its [sample files](spec/examples/) |

## How the pages relate

The **specification** is the only normative text. Everything else explains it. If a page and the specification
disagree, the specification is right and the page has a bug: please report it.

## Status

Format 1, draft. Proposed by Minervha and discussed with other mod manager authors. Corrections and proposals are
welcome: open an issue or a pull request.

## License

Texts and sample files: [CC BY 4.0](LICENSE). Code: [MIT](LICENSE-CODE).
