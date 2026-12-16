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
    ok = rep.verdict == verdict and (not code or code in [c for c, _ in rep.errors])
    failures += not ok
    got = rep.verdict + ("".join(f" {c}" for c, _ in rep.errors + rep.warnings))
    print(f"{'ok  ' if ok else 'FAIL'} {name:36} expected {expected:34} got {got}")

print(f"\n{failures} failure(s)")
sys.exit(1 if failures else 0)
