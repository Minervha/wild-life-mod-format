"""Run the reference validator on every sample file and compare with expected.tsv.

    python validator/test_examples.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from wlmod_validate import validate  # noqa: E402

EXAMPLES = Path(__file__).parent.parent / "spec" / "examples"
BUILDS = {"2026.03.26_Shipping_Full_Build_1"}  # fixed list: the test never uses the network

failures = 0
for line in (EXAMPLES / "expected.tsv").read_text(encoding="utf-8").splitlines():
    name, expected = line.split("\t")
    rep = validate(str(EXAMPLES / name), BUILDS)
    verdict, _, code = expected.partition(":")
    failure_codes = [c for c, _ in rep.errors]
    warnings = [c for c, _ in rep.warnings]
    notes = [c for c, _ in rep.notes]
    if verdict == "valid-with-warnings":
        matches = warnings == code.split(",")
    elif verdict == "invalid":
        matches = code in failure_codes
    else:
        matches = not code or code in notes
    ok = rep.verdict == verdict and matches
    failures += not ok
    got = " ".join([rep.verdict, *failure_codes, *warnings, *notes])
    print(f"{'ok  ' if ok else 'FAIL'} {name:36} expected {expected:34} got {got}")

print(f"\n{failures} failure(s)")
sys.exit(1 if failures else 0)
