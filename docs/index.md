# Documentation

Everything about the Wild Life Mod Format, organised by what you want to do.

## The life of a mod

```
  CREATE            CHECK             PUBLISH            INSTALL             UPDATE
  cooked files  →   validator    →    any site or    →   a mod manager   →   same ModID,
  + mod.dat         says "valid"      direct share       builds its pak      higher ModVersion
  (creator)         (creator)         (creator)          (application)       (creator + application)
```

The format covers the file that travels between these steps. How a mod is cooked before, and how a manager builds
its pak after, are outside of it.

## New here?

[What is a `.mod`?](what-is-a-mod.md) explains the file in plain words, with no technical knowledge needed.

## Getting started

| Page | For | You will |
|---|---|---|
| [Create your first mod](getting-started/create-your-first-mod.md) | Mod creators | Package a mod as a `.mod` and check it, in ten minutes |
| [Read your first mod](getting-started/read-your-first-mod.md) | App developers | Open a `.mod`, read its metadata and decide what to do with it |
| [For AI agents](for-ai-agents.md) | Anyone using an AI coding agent | Give your agent a prompt that makes it follow the convention |

## Guides

| Page | For | About |
|---|---|---|
| [`mod.dat`, key by key](guides/mod-dat.md) | Both | Every key: what it means, an example, common mistakes |
| [Rule files](guides/rule-files.md) | Both | What rule files add to the game, their syntax and values |
| [Game builds](guides/game-builds.md) | Both | Build names, the [public build list](guides/game-builds.md#the-public-build-list), finding the installed build |
| [ModID and updates](guides/mod-id-and-updates.md) | Both | Identity, updates, duplicates and trust |
| [Publishing a mod](guides/publishing.md) | Mod creators | Checking, publishing and updating |
| [Installing mods](guides/installing.md) | App developers | From [loose files](reference/glossary.md) to the game, [shared tables](../spec/wild-life-mod-format-1.md#31-merged-row-tables), conflicts |

## Situations and reasons

| Page | About |
|---|---|
| [Scenarios](scenarios.md) | What to do in a given situation, one short answer each |
| [Design decisions](design-decisions.md) | Why the format is the way it is, and what each choice costs |

## Reference

| Page | About |
|---|---|
| [Specification](../spec/wild-life-mod-format-1.md) | The normative rules. If a guide and the specification disagree, the specification is right |
| [Sample files](../spec/examples/) | Valid and invalid mods with their expected verdict |
| [Validator](../validator/) | The reference validator |
| [Validator messages](reference/validator-codes.md) | Every error and warning, with its fix |
| [Glossary](reference/glossary.md) | The words used in these pages |
| [FAQ](reference/faq.md) | Short answers to common questions |
