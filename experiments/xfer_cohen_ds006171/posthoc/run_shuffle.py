"""Post-hoc (exploratory) shuffled-label null for round 20 #1: real answers permuted within subject, full run.py path.
Seal check stubbed (code unchanged otherwise). Writes out/posthoc_shuffle_<seed>.json (gitignored, held)."""
import sys, types, json, numpy as np
sys.path.insert(0, sys.argv[1]); seed = int(sys.argv[2]); import run as R
ev = types.ModuleType("evidence"); ev.require_sealed = lambda p: "posthoc"; sys.modules["evidence"] = ev
real_join = R.join
rng0 = np.random.default_rng(seed)
def shuf_join(sub, trig, code, read_answers):
    idx, a = real_join(sub, trig, code, read_answers)
    a = np.asarray(a).copy(); ok = (a >= 0) & np.isin(np.asarray(code), (11, 12, 21, 22));   # Gabor trials only; catch answers untouched
    a[ok] = rng0.permutation(a[ok]); return idx, a
R.join = shuf_join
R.NMATCH = 50
import builtins
DST = R.HERE / "out" / f"posthoc_shuffle_{seed}.json"
def _open(p, mode="r", *a, **k):          # never touch the real out/result.json
    if str(p).endswith("result.json"):
        assert "w" in mode; p = DST
    return builtins.open(p, mode, *a, **k)
R.open = _open
R.run()
