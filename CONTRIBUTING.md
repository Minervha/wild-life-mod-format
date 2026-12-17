# Contributing

The format is meant to be shared by every Wild Life mod manager and creator. It can evolve with the needs of the
community: corrections and proposals are welcome.

## Reporting a problem

Open an issue when:

- a page is wrong, unclear or contradicts the specification;
- the reference validator and the specification disagree;
- a real mod is refused, or accepted, when it should not be.

Attach the smallest `mod.dat` that shows the problem. Do not attach paid or private content.

## Proposing a change to the format

1. Open an issue that states **the problem**, not only the solution: who is blocked, in which situation.
2. Say what the change costs: which existing mods or readers would be affected.
3. If the change can be an optional key that older readers ignore, it can be added to format 1. If older readers
   cannot ignore it, it belongs to a future `FormatVersion`.

A change to the format is made of four parts, in the same pull request:

| Part | Where |
|---|---|
| The rule | `spec/wild-life-mod-format-1.md` |
| A sample file showing it | `spec/examples/build_examples.py` (regenerate the files) |
| The check | `validator/wlmod_validate.py` |
| The explanation | `docs/`, and an entry in `docs/design-decisions.md` and `CHANGELOG.md` |

## Checking your changes

```
python spec/examples/build_examples.py
python validator/test_examples.py
```

Every sample file must reach its expected verdict.

The pictures of `docs/assets/` are generated too: change `docs/assets/build_illustrations.py`, then run it.

## Writing style

- English, short sentences, one idea per sentence.
- Each page says who it is for, starts with an "In short" list, and ends with a "Next" link.
- The specification uses MUST, SHOULD and MAY. Guides use plain language.
- Do not copy rules from the specification into guides: link to the section.

## License

By contributing you agree that your texts are published under CC BY 4.0 and your code under MIT.
