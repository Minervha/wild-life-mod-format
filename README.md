# Wild Life Mod Format

**An open, documented format for Wild Life mods: the `.mod` file.**

The goal is to let creators publish one file for any [mod manager](docs/reference/glossary.md) that implements
the convention.

![A file explorer window showing the content of BlackDress.mod: the AutoMod and Paks folders, icon.jpg and mod.dat.](docs/assets/mod-structure.svg)

A `.mod` is a plain ZIP archive. You can make one with a pak tool, any ZIP tool and a text editor.

## Start here

| You are… | Start with |
|---|---|
| **New to all this** | [What is a `.mod`?](docs/what-is-a-mod.md) |
| A **mod creator** who wants to package and publish a mod | [Create your first mod](docs/getting-started/create-your-first-mod.md) |
| An **app developer** who wants to read, install or distribute `.mod` files | [Read your first mod](docs/getting-started/read-your-first-mod.md) |
| Working with an **AI coding agent** | [For AI agents](docs/for-ai-agents.md): ready-to-use prompts |
| Looking for something specific | [Documentation index](docs/index.md) |

## What is in this repository

| Folder | Content |
|---|---|
| [`docs/`](docs/index.md) | Guides, scenarios, design decisions, reference |
| [`spec/`](spec/wild-life-mod-format-1.md) | The specification: the only normative text |
| [`spec/examples/`](spec/examples/) | Sample mods, valid and invalid, with their expected verdict |
| [`validator/`](validator/) | A reference validator: checks a `.mod` and explains what is wrong |

## The format in one minute

- **A ZIP with a pak inside.** The game files travel in a `.pak` in `Paks/`. Format 1 accepts V8B, V10 and
  V11. V11 with Oodle compression is recommended for new packages. Stored entries are also allowed.
- **[`mod.dat`](docs/guides/mod-dat.md)** describes the mod in plain `Key = Value` lines.
- **[`ModID`](docs/guides/mod-id-and-updates.md)** is a random [UUID](docs/guides/mod-id-and-updates.md#how-to-get-one) that never changes: it is how applications recognise an update.
- **[`SupportedWLVersions`](docs/guides/mod-dat.md#supportedwlversions)** lists the [exact game builds](docs/guides/game-builds.md) the mod was tested on. A build that is not listed is a
  warning for the player, never a block.
- **Rule files**, in [`AutoMod/`](docs/guides/rule-files.md), are optional: a mod that only replaces or adds files needs none.
- **Readers are tolerant.** Unknown keys are ignored, older mods keep working.

## Status

Format 1 was approved by Minervha on 2026-12-18 and revised to use Oodle on 2026-12-19
and to cover Sandbox props on 2026-12-23. Archives declare
`FormatVersion = 1`. Record the repository commit when testing an implementation. Check the available release
of your target manager for support of this revision. Earlier Format 1 paks using Zlib need to be repacked.
See the [changelog](CHANGELOG.md).
The format can evolve with the needs of the community: see [how to propose a change](CONTRIBUTING.md).
Proposed by Minervha and discussed with other mod manager authors.

## Contributing

Corrections and proposals are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Texts and [sample files](spec/examples/): [CC BY 4.0](LICENSE). Code: [MIT](LICENSE-CODE).
