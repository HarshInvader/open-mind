"""Round 24 #1 kill test (label-free). Design: DESIGN.md section 6.

    python -I killtest.py            # 1,000 studies per world -> out/killtest.json (refuses to overwrite one)
    python -I killtest.py smoke      # 20 studies per world, another seed -> out/killtest_smoke.json (plumbing; never a verdict)

One simulated study (run.pseudo_study): for every eligible subject and every level x vowel cell at -13 to -9 dB, a random
subset of the cell's trials is drawn at the subject's real below-cut count, and pseudo-correct labels are drawn inside it
at the subject's real correct count. Only those totals come from behaviour (run.behaviour() loads no decoder output); no
rating or vowel answer is paired with an output here. The subject's -5 dB minus no-sound wave, scaled so that its
250-600 ms mean is D x the subject's no-sound within-block SD, is added to pseudo-correct trials. The estimator and call
rule are run.py's, unchanged.

Worlds D = 0 and 0.15. The four gates, and only these:
  G1 BELOW-FULL-SIZE >= 0.80 at D = 0       G2 LINKED-BELOW-CUT >= 0.80 at D = 0.15
  G3 LINKED-BELOW-CUT <= 0.07 at D = 0      G4 BELOW-FULL-SIZE <= 0.07 at D = 0.15
"""
import importlib.util, json, sys, time
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("below_cut_identity_run", HERE / "run.py")
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)

WORLDS = (0.0, 0.15)
GATES = (("G1", 0.0, "BELOW-FULL-SIZE", ">=", 0.80), ("G2", 0.15, "LINKED-BELOW-CUT", ">=", 0.80),
         ("G3", 0.0, "LINKED-BELOW-CUT", "<=", 0.07), ("G4", 0.15, "BELOW-FULL-SIZE", "<=", 0.07))
CALLS = ("LINKED-BELOW-CUT", "BELOW-FULL-SIZE", "INCONCLUSIVE", "INVALID")
SEED = 20261224


def main(nrun, name, seed):
    f = R.OUT / name
    if f.exists():
        raise RuntimeError(f"{f.name} exists: refusing to overwrite")
    C, Y = R.behaviour(), R.load_outputs()
    subs = R.eligible(C)
    if len(subs) < R.FLOOR:
        raise RuntimeError("fewer eligible subjects than the floor")
    for s in subs:
        if Y[s]["wave_late"] <= 0:
            raise RuntimeError(f"{s}: the -5 dB minus no-sound wave is not positive in the late window")
    t0 = time.time()
    out = dict(n_studies=nrun, seed=seed, eligible=subs, behaviour_counts=C,
               sha={c: R.sha(R.ROOT / c) for c in R.CODE}, worlds={})
    for wi, D in enumerate(WORLDS):
        rng = np.random.default_rng([seed, wi])
        calls, est, ses, wsum = [], [], [], []
        for _ in range(nrun):
            st, w = R.pseudo_study(rng, C, Y, subs, D)
            calls.append(R.call(st)); est.append(st["mean"]); ses.append(st["se"]); wsum.append(sum(w))
        calls = np.array(calls)
        out["worlds"][f"{D:.2f}"] = dict(
            D=D, mean_estimate=float(np.mean(est)), sd_estimate=float(np.std(est, ddof=1)), mean_se=float(np.mean(ses)),
            mean_weight_sum=float(np.mean(wsum)), rates={c: float((calls == c).mean()) for c in CALLS})
        print(f"D {D:.2f}: estimate {np.mean(est):+.3f} (SD {np.std(est, ddof=1):.3f}, mean SE {np.mean(ses):.3f}) "
              f"{out['worlds'][f'{D:.2f}']['rates']}  [{time.time() - t0:.0f} s]", flush=True)
    out["gates"] = {}
    for g, D, c, op, thr in GATES:
        v = out["worlds"][f"{D:.2f}"]["rates"][c]
        ok = v >= thr if op == ">=" else v <= thr
        out["gates"][g] = dict(world=D, call=c, rule=f"{op} {thr}", rate=v, PASS=bool(ok))
        print(f"{g}: {c} at D = {D:.2f}: {v:.3f} ({op} {thr}) -> {'PASS' if ok else 'FAIL'}", flush=True)
    out["PASS"] = bool(all(g["PASS"] for g in out["gates"].values())) and nrun >= 1000
    print("KILL TEST", "PASS" if out["PASS"] else ("FAIL" if nrun >= 1000 else "smoke run: no verdict"), flush=True)
    R.OUT.mkdir(exist_ok=True)
    f.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "smoke":
        main(20, "killtest_smoke.json", SEED + 7)
    elif len(sys.argv) == 1:
        main(1000, "killtest.json", SEED)
    else:
        raise SystemExit(__doc__)
