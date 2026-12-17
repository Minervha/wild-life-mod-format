# What is a `.mod`?

> **For:** everyone. No technical knowledge needed.

**In short**

- A mod adds something to Wild Life. A `.mod` is the file that **carries one mod from its creator to a player's game**.
- It is an **ordinary ZIP archive** with a known layout: the mod's game files and a short description.
- A player gives it to a [mod manager](reference/glossary.md), which checks it and installs it.

## A mod, and the file that carries it

A **mod** is an addition to the game made by someone other than its developers: an outfit, a hairstyle, a skin, a
tattoo, a whole new character, or a change to how something looks or sounds.

A mod is made of files the game can load. To travel from the person who made it to the people who play with it,
those files need a container, and a note that says what they are. That container is the **`.mod` file**.

## What is inside

A `.mod` is a ZIP archive. Rename it to `.zip` and any computer opens it. Inside, there are up to four things:

![A file explorer window showing the content of BlackDress.mod: the AutoMod and WildLifeC folders, icon.jpg and mod.dat.](assets/mod-structure.svg)

| Part | What it is | Required |
|---|---|---|
| **The game files** (`WildLifeC/…`) | The models, textures and sounds of the mod, in the form the game loads. They sit in the same folders as in the game | Yes |
| **The description** ([`mod.dat`](guides/mod-dat.md)) | A few lines of plain text: the mod's name, its author, its version, the game versions it was tested on, the characters it is for | Yes |
| **The rules** ([`AutoMod/`](guides/rule-files.md), text files) | Instructions such as "this is a new outfit for Maya". They tell a mod manager what to add to the game's own lists | Only if the mod adds something to those lists |
| **The picture** (`icon.jpg`) | What a mod manager shows next to the mod's name | No |

The description is meant to be read by people as well as programs:

```
ModName = Black Dress
ModAuthor = Minervha
ModVersion = 1.0.0
Categories = Outfit
Characters = Maya,Tanya
```

## What happens to it

```
  A creator            A player             A mod manager              The game
  ─────────            ────────             ─────────────              ────────
  makes the mod   →    downloads the   →    reads the description, →   shows the
  and packs it         .mod file            checks it against the      new content
  as a .mod                                 player's game, installs it
```

A player never needs to open a `.mod`. They hand it to a **mod manager**, an application that installs mods into
the game. The manager reads the description, warns if the mod was not tested on the player's version of the game,
and puts everything in place. Removing the mod later is just as simple.

## What a `.mod` is not

| It is not… | Because |
|---|---|
| A program | It contains data only. Nothing in it runs on your computer |
| A `.pak` file | A `.pak` is what the game loads in the end. A mod manager builds it from the `.mod`; it is never inside one |
| Tied to one application | Any mod manager that follows the convention can read it |
| Tied to one website | It can be shared anywhere, and it works without an account |

## Why one format

Wild Life has more than one mod manager. If each one had its own kind of file, a creator would have to publish
every mod several times, and a player's choice of application would decide which mods they can use.

With one format that everyone reads, a creator publishes once and a player uses the application they prefer. That
is what the Wild Life Mod Format is: the agreement on what a `.mod` contains, written down so that anyone can
follow it.

---

**Next:** [Create your first mod](getting-started/create-your-first-mod.md) · [Read your first mod](getting-started/read-your-first-mod.md) · **Words used here:** [Glossary](reference/glossary.md)
