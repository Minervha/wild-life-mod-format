# Reference validator

Tells whether a `.mod` file follows Wild Life Mod Format 1, and why not.

```
python wlmod_validate.py MyMod.mod            # one or more files
python wlmod_validate.py MyMod.mod --json     # machine-readable
python wlmod_validate.py MyMod.mod --offline  # skip the public build list
```

Python 3.9 or later, standard library only. Exit code `1` when at least one file is invalid.

| Verdict | Meaning |
|---|---|
| `valid` | Follows the format. |
| `valid-with-warnings` | Follows the format; something deserves a look (unknown build, missing rule file, no `ModID`…). |
| `legacy` | No `FormatVersion`: an older mod, still accepted by readers. Add the format 1 keys to make it `valid`. |
| `invalid` | Breaks a rule of the specification. Each `ERROR` line names the rule. |

By default the validator downloads the public list of game builds to check `SupportedWLVersions`. Without network,
or with `--offline`, that single check is skipped and reported as a note.

## For app developers

`test_examples.py` runs the validator on every [sample file](../spec/examples/) and compares the result with
`expected.tsv`. Run your own reader against the same files: it should reach the same verdicts.

Every message is explained in [Validator messages](../docs/reference/validator-codes.md). Error and warning codes are
stable identifiers. If the validator and the specification disagree, the specification is right: please open an
issue.
