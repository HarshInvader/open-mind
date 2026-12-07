"""Round 23 #1 kill test (label-free). Design: DESIGN.md section 6.

    python -I killtest.py            # 1,000 studies per world -> out/killtest.json (refuses to overwrite one)
    python -I killtest.py smoke      # 50 studies per world -> out/killtest_smoke.json (plumbing only; never a verdict)

One simulated study: for every eligible subject, pseudo-labels are drawn at random among that subject's no-sound trials,
at the subject's real number of trials rated >= 1 (a behaviour total; behaviour_counts() never loads decoder outputs,
and no rating is paired with an output here). The subject's -5 dB minus no-sound mean wave is added to the
pseudo-reported trials, scaled so that its 250-600 ms mean equals D x the subject's no-sound within-block SD. The window
mean is linear in the trial's wave, so the plant is applied to the window means directly. The sealed estimator and
call rule (run.analyse, run.call) are then applied unchanged; the SD unit is recomputed on the planted data.

Worlds D = 0, 0.08, 0.20, 0.30. The four gates, and only these:
  G1 STIMULUS-BOUND >= 0.80 at D = 0        G2 REPORT-BOUND >= 0.80 at D = 0.30
  G3 REPORT-BOUND <= 0.07 at D = 0.08       G4 STIMULUS-BOUND <= 0.07 at D = 0.20
"""
import json, sys, time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as R  # noqa: E402

WORLDS = (0.0, 0.08, 0.20, 0.30)
GATES = (("G1", 0.0, "STIMULUS-BOUND", ">=", 0.80), ("G2", 0.30, "REPORT-BOUND", ">=", 0.80),
         ("G3", 0.08, "REPORT-BOUND", "<=", 0.07), ("G4", 0.20, "STIMULUS-BOUND", "<=", 0.07))
SEED = 20261223


def main(nrun, name):
    f = R.OUT / name
    if f.exists():
        raise RuntimeError(f"{f.name} exists: refusing to overwrite")
    C, Y = R.behaviour_counts(), R.load_outputs()
    subs = R.eligible(C)
    if len(subs) < R.FLOOR:
        raise RuntimeError("fewer eligible subjects than the floor")
    for s in subs:
        if len(Y[s]["late"]) != C[s]["n"]:
            raise RuntimeError(f"{s}: trial counts differ")
        if Y[s]["wave_late"] <= 0:
            raise RuntimeError(f"{s}: the -5 dB minus no-sound wave is not positive in the late window")
    sd0 = {s: R.unit_sd(Y[s]["late"], Y[s]["block"]) for s in subs}
    t0, out = time.time(), dict(n_studies=nrun, seed=SEED, eligible=subs, behaviour_counts=C, worlds={})
    for wi, D in enumerate(WORLDS):
        rng = np.random.default_rng([SEED, wi])
        calls, est, ses = [], [], []
        for _ in range(nrun):
            lab, Z = {}, {}
            for s in subs:
                l = np.zeros(C[s]["n"], int)
                l[rng.choice(C[s]["n"], C[s]["n_rep"], replace=False)] = 1
                lab[s] = l
                Z[s] = dict(block=Y[s]["block"], late=Y[s]["late"] + l * D * sd0[s])   # = l * c * wave, c = D*sd0/wave_late
            st, _ = R.analyse(Z, lab, subs)
            calls.append(R.call(st)); est.append(st["mean"]); ses.append(st["se"])
        calls = np.array(calls)
        out["worlds"][f"{D:.2f}"] = dict(
            D=D, mean_estimate=float(np.mean(est)), sd_estimate=float(np.std(est, ddof=1)), mean_se=float(np.mean(ses)),
            rates={c: float((calls == c).mean()) for c in ("REPORT-BOUND", "STIMULUS-BOUND", "INCONCLUSIVE", "INVALID")})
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
        main(50, "killtest_smoke.json")
    elif len(sys.argv) == 1:
        main(1000, "killtest.json")
    else:
        raise SystemExit(__doc__)
