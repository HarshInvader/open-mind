"""Round 24 #3 kill test. The real after-loud contrast is never computed here. Design: DESIGN.md section 6.

    python -I killtest.py            # 1,000 studies per world -> out/killtest.json (refuses to overwrite one)
    python -I killtest.py smoke      # 50 studies per world -> out/killtest_smoke.json (plumbing only; never a verdict)

One simulated study: for every eligible subject, the previous-trial levels are shuffled within block among the
trials that have a true predecessor (run.permuted_prev), which breaks every link between a trial's output and what
came before it. Trials at -11 to -7 dB whose pseudo previous level is loud or quiet are kept, and D x the subject's
no-sound SD unit is added to the late output of the pseudo after-loud ones (outputs are already in that unit; the
window mean is linear in the trial's wave, so the plant is applied to the window mean). The estimator and call rule
of run.py (run.contrast, run.call, run.flags) are applied unchanged.

Worlds D = 0, +0.19, -0.19, +0.25. The six gates of the spec, and only these:
  G1 FLAT-WITHIN-25% >= 0.80 at 0            G2 AFTER-LOUD-LARGER >= 0.80 at +0.25
  G3 AFTER-LOUD-LARGER <= 0.07 at 0          G4 AFTER-LOUD-SMALLER <= 0.07 at 0
  G5 within-25% <= 0.07 at +0.19             G6 within-25% <= 0.07 at -0.19
Counting (the stricter reading each time): G1 counts the plain label FLAT-WITHIN-25% only; G2-G4 count the
direction in any label; G5-G6 count the interval lying inside +-0.19 in any label.
"""
import json, sys, time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as R  # noqa: E402

WORLDS = (0.0, 0.19, -0.19, 0.25)
GATES = (("G1", 0.0, "flat_label", ">=", 0.80), ("G2", 0.25, "larger", ">=", 0.80),
         ("G3", 0.0, "larger", "<=", 0.07), ("G4", 0.0, "smaller", "<=", 0.07),
         ("G5", 0.19, "within", "<=", 0.07), ("G6", -0.19, "within", "<=", 0.07))
SEED = 20261243


def main(nrun, name):
    f = R.OUT / name
    if f.exists():
        raise RuntimeError(f"{f.name} exists: refusing to overwrite")
    S = R.load()
    C = R.cell_counts(S)
    subs = R.eligible(C)
    if len(subs) < R.FLOOR:
        raise RuntimeError("fewer eligible subjects than the floor")
    t0, out = time.time(), dict(n_studies=nrun, seed=SEED, eligible=subs, cell_counts=C, worlds={})
    for wi, D in enumerate(WORLDS):
        rng = np.random.default_rng([SEED, wi])
        labels, est, ses, wsum = [], [], [], []
        fl = dict(larger=0, smaller=0, within=0, flat_label=0)
        for _ in range(nrun):
            prev = R.permuted_prev(S, rng)
            Z = {}
            for s in subs:
                x = S[s]
                loud = x["adj"] & np.isin(x["level"], R.TARGETS) & np.isin(prev[s], R.LOUD)
                Z[s] = dict(x, late=x["late"] + D * loud)
            st, per = R.contrast(Z, prev, subs)
            c, g = R.call(st), R.flags(st)
            labels.append(c); est.append(st["mean"]); ses.append(st["se"]); wsum.append(sum(per[s][1] for s in subs))
            for k in ("larger", "smaller", "within"):
                fl[k] += g[k]
            fl["flat_label"] += c == "FLAT-WITHIN-25%"
        labels = np.array(labels)
        key = f"{D:+.2f}"
        out["worlds"][key] = dict(
            D=D, mean_estimate=float(np.mean(est)), sd_estimate=float(np.std(est, ddof=1)), mean_se=float(np.mean(ses)),
            mean_weight_sum=float(np.mean(wsum)), rates={k: v / nrun for k, v in fl.items()},
            labels={c: float((labels == c).mean()) for c in sorted(set(labels.tolist()))})
        print(f"D {key}: estimate {np.mean(est):+.3f} (SD {np.std(est, ddof=1):.3f}, mean SE {np.mean(ses):.3f}) "
              f"{out['worlds'][key]['rates']} {out['worlds'][key]['labels']}  [{time.time() - t0:.0f} s]", flush=True)
    out["real_order_weight_sum"] = float(sum(C[s]["weight"] for s in subs))
    print(f"estimator weight, real order {out['real_order_weight_sum']:.0f} vs permuted {out['worlds']['+0.00']['mean_weight_sum']:.0f} "
          "(codes and blocks only)", flush=True)
    out["gates"] = {}
    for g, D, c, op, thr in GATES:
        v = out["worlds"][f"{D:+.2f}"]["rates"][c]
        ok = v >= thr if op == ">=" else v <= thr
        out["gates"][g] = dict(world=D, counted=c, rule=f"{op} {thr}", rate=v, PASS=bool(ok))
        print(f"{g}: {c} at D = {D:+.2f}: {v:.3f} ({op} {thr}) -> {'PASS' if ok else 'FAIL'}", flush=True)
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
