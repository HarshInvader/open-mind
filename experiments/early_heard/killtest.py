"""Round 23 #4 kill test (label-free). Design: DESIGN.md section 6.

    python -I killtest.py            # 1,000 studies per world -> out/killtest.json (refuses to overwrite one)
    python -I killtest.py smoke      # 5 studies per world -> out/killtest_smoke.json (plumbing only; never a verdict)

One simulated study: for every eligible subject and every level (-13 to -7 dB), pseudo-labels are drawn at random among
that level's trials, at the subject's real number of heard trials at that level (a behaviour total;
behaviour_counts() never loads decoder outputs, and no rating is paired with an output here). D x the subject's
no-sound SD unit is added to the early window mean of pseudo-heard trials (the window mean is linear in the trial's
wave, so a wave scaled to that window mean gives the same thing). The no-sound trials, and so the unit, are untouched.
The estimator and the call rule (run.analyse, run.call) are then applied unchanged.

Worlds D = 0 (the null world), 0.08, 0.12. The three gates of the spec, and only these. A gate counts the spec's
condition, whatever else holds: "lower bound > 0" = calls ABOVE-0 and ABOVE-0-BELOW-0.08 (the spec's LINKED);
"upper bound < 0.08" = calls BELOW-0.08 and ABOVE-0-BELOW-0.08 (the spec's NOT-LINKED).
  G1 lower bound > 0 in <= 0.07 of studies at D = 0
  G2 upper bound < 0.08 in >= 0.80 of studies at D = 0
  G3 lower bound > 0 in >= 0.80 of studies at D = 0.12
The D = 0.08 world is reported and has no gate.
"""
import json, sys, time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as R  # noqa: E402

WORLDS = (0.0, 0.08, 0.12)
COND = {"lower bound > 0": ("ABOVE-0", "ABOVE-0-BELOW-0.08"), "upper bound < 0.08": ("BELOW-0.08", "ABOVE-0-BELOW-0.08")}
GATES = (("G1", 0.0, "lower bound > 0", "<=", 0.07), ("G2", 0.0, "upper bound < 0.08", ">=", 0.80),
         ("G3", 0.12, "lower bound > 0", ">=", 0.80))
SEED = 20261224


def main(nrun, name):
    f = R.OUT / name
    if f.exists():
        raise RuntimeError(f"{f.name} exists: refusing to overwrite")
    C, Y = R.behaviour_counts(), R.load_outputs()
    subs = R.eligible(C)
    if len(subs) < R.FLOOR:
        raise RuntimeError("fewer eligible subjects than the floor")
    for s in subs:
        if len(Y[s]["early"]) != sum(C[s][str(L)]["n"] for L in R.LEVELS):
            raise RuntimeError(f"{s}: trial counts differ")
    t0 = time.time()
    out = dict(n_studies=nrun, seed=SEED, eligible=subs, behaviour_counts=C, worlds={},
               sha={p: R.FA.sha(R.ROOT / p) for p in ("experiments/early_heard/run.py", "experiments/early_heard/killtest.py",
                                                     "experiments/false_alarm_late/run.py")},
               inputs_manifest_sha=R.hashlib.sha256(R.manifest_text().encode()).hexdigest())
    for wi, D in enumerate(WORLDS):
        rng = np.random.default_rng([SEED, wi])
        calls, est, ses = [], [], []
        for _ in range(nrun):
            lab, Z = {}, {}
            for s in subs:
                lab[s] = R.pseudo_labels(rng, Y[s]["level"], C[s])
                Z[s] = dict(level=Y[s]["level"], cell=Y[s]["cell"], unit_early=Y[s]["unit_early"],
                            early=Y[s]["early"] + lab[s] * D * Y[s]["unit_early"])
            st, _ = R.analyse(Z, lab, subs)
            calls.append(R.call(st)); est.append(st["mean"]); ses.append(st["se"])
        calls = np.array(calls)
        w = dict(D=D, mean_estimate=float(np.mean(est)), sd_estimate=float(np.std(est, ddof=1)), mean_se=float(np.mean(ses)),
                 rates={c: float((calls == c).mean()) for c in R.CALLS},
                 conditions={k: float(np.isin(calls, v).mean()) for k, v in COND.items()})
        out["worlds"][f"{D:.2f}"] = w
        print(f"D {D:.2f}{' (null world)' if D == 0 else ''}: estimate {w['mean_estimate']:+.3f} (SD {w['sd_estimate']:.3f}, "
              f"mean SE {w['mean_se']:.3f}) {w['rates']} {w['conditions']}  [{time.time() - t0:.0f} s]", flush=True)
    out["gates"] = {}
    for g, D, c, op, thr in GATES:
        v = out["worlds"][f"{D:.2f}"]["conditions"][c]
        ok = v >= thr if op == ">=" else v <= thr
        out["gates"][g] = dict(world=D, condition=c, rule=f"{op} {thr}", rate=v, PASS=bool(ok))
        print(f"{g}: {c} at D = {D:.2f}: {v:.3f} ({op} {thr}) -> {'PASS' if ok else 'FAIL'}", flush=True)
    out["PASS"] = bool(all(g["PASS"] for g in out["gates"].values())) and nrun >= 1000
    print("KILL TEST", "PASS" if out["PASS"] else ("FAIL" if nrun >= 1000 else "smoke run: no verdict"), flush=True)
    R.OUT.mkdir(exist_ok=True)
    f.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "smoke":
        main(5, "killtest_smoke.json")
    elif len(sys.argv) == 1:
        main(1000, "killtest.json")
    else:
        raise SystemExit(__doc__)
