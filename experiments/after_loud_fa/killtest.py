"""Round 24 #4 kill test. The real after-loud vs after-other false-report contrast is never computed here.
Design: DESIGN.md section 6.

    python -I killtest.py            # 1,000 studies per world -> out/killtest.json (refuses to overwrite one)
    python -I killtest.py smoke      # 50 studies per world, another seed -> out/killtest_smoke.json (plumbing only)

run.load() is called without reports, so this file never holds a per-trial real report: it sees each subject's
reports as per-block totals. One simulated study: for every eligible subject, each block's total is placed on that
block's usable no-sound trials at random (a shuffle of reports within subject x block; run.pseudo). The real trial
order and the real previous-level labels are kept, so the order that most subjects share is in every study.
Plants change the share by D between after-loud and after-other trials inside every block (run.pseudo). The drift
world places reports with odds that rise 3-fold from block start to block end, the same for every subject, with no
effect of the previous level. The estimator and call rule of run.py (run.contrast, run.call, run.flags) are applied
unchanged.

Worlds: D = 0, +0.08, -0.08, +0.10, and drift (D = 0). The eight gates of the spec, and only these:
  G1 FLAT-WITHIN-8 >= 0.80 at 0             G2 MORE-AFTER-LOUD >= 0.80 at +0.10
  G3 MORE <= 0.07 at 0                      G4 FEWER <= 0.07 at 0
  G5 MORE <= 0.07 in the drift world        G6 FEWER <= 0.07 in the drift world
  G7 within-8 <= 0.07 at +0.08              G8 within-8 <= 0.07 at -0.08
Counting (the stricter reading each time): G1 counts the plain label FLAT-WITHIN-8 only; G2-G6 count the direction
in any label; G7-G8 count the interval lying inside +-0.08 in any label.
"""
import json, sys, time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as R  # noqa: E402

DRIFT = float(np.log(3.0))
WORLDS = (("+0.00", 0.0, 0.0), ("+0.08", 0.08, 0.0), ("-0.08", -0.08, 0.0), ("+0.10", 0.10, 0.0), ("drift", 0.0, DRIFT))
GATES = (("G1", "+0.00", "flat_label", ">=", 0.80), ("G2", "+0.10", "more", ">=", 0.80),
         ("G3", "+0.00", "more", "<=", 0.07), ("G4", "+0.00", "fewer", "<=", 0.07),
         ("G5", "drift", "more", "<=", 0.07), ("G6", "drift", "fewer", "<=", 0.07),
         ("G7", "+0.08", "within", "<=", 0.07), ("G8", "-0.08", "within", "<=", 0.07))
SEED = R.SEED


def main(nrun, name, seed):
    f = R.OUT / name
    if f.exists():
        raise RuntimeError(f"{f.name} exists: refusing to overwrite")
    S = R.load()
    if any("rep" in x for x in S.values()):
        raise RuntimeError("per-trial reports were loaded: the kill test must not hold them")
    C = R.totals(S)
    subs = R.eligible(C)
    if len(subs) < R.FLOOR:
        raise RuntimeError("fewer eligible subjects than the floor")
    G = R.order_groups(S)
    t0 = time.time()
    out = dict(n_studies=nrun, seed=seed, drift_log_odds=DRIFT, eligible=subs, totals=C, order_groups=G,
               sampling_se_arithmetic=R.sampling_se(S, subs), worlds={})
    print(f"{len(subs)} eligible subjects; {len(G['shared'])} share one order; arithmetic sampling SE {out['sampling_se_arithmetic']:.4f}", flush=True)
    for wi, (key, D, drift) in enumerate(WORLDS):
        rng = np.random.default_rng([seed, wi])
        labels, est, ses, raw = [], [], [], []
        fl = dict(more=0, fewer=0, within=0, flat_label=0)
        for _ in range(nrun):
            Y = {s: R.pseudo(S[s], rng, D, drift) for s in subs}
            st, _ = R.contrast(S, Y, subs)
            st_raw, _ = R.contrast(S, Y, subs, "a_raw")
            c, g = R.call(st), R.flags(st)
            labels.append(c); est.append(st["mean"]); ses.append(st["se"]); raw.append(st_raw["mean"])
            for k in ("more", "fewer", "within"):
                fl[k] += g[k]
            fl["flat_label"] += c == "FLAT-WITHIN-8"
        labels = np.array(labels)
        out["worlds"][key] = dict(
            D=D, drift=drift, mean_estimate=float(np.mean(est)), sd_estimate=float(np.std(est, ddof=1)),
            mean_se=float(np.mean(ses)), mean_plain_difference_no_terms=float(np.mean(raw)),
            rates={k: v / nrun for k, v in fl.items()},
            labels={c: float((labels == c).mean()) for c in sorted(set(labels.tolist()))})
        w = out["worlds"][key]
        print(f"world {key}: estimate {w['mean_estimate']:+.4f} (SD {w['sd_estimate']:.4f}, mean SE {w['mean_se']:.4f}; "
              f"no-terms estimate {w['mean_plain_difference_no_terms']:+.4f}) {w['rates']} {w['labels']}  [{time.time() - t0:.0f} s]", flush=True)
    out["gates"] = {}
    for g, key, c, op, thr in GATES:
        v = out["worlds"][key]["rates"][c]
        ok = v >= thr if op == ">=" else v <= thr
        out["gates"][g] = dict(world=key, counted=c, rule=f"{op} {thr}", rate=v, PASS=bool(ok))
        print(f"{g}: {c} in world {key}: {v:.3f} ({op} {thr}) -> {'PASS' if ok else 'FAIL'}", flush=True)
    out["PASS"] = bool(all(g["PASS"] for g in out["gates"].values())) and nrun >= 1000
    print("KILL TEST", "PASS" if out["PASS"] else ("FAIL" if nrun >= 1000 else "smoke run: no verdict"), flush=True)
    R.OUT.mkdir(exist_ok=True)
    f.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "smoke":
        main(50, "killtest_smoke.json", SEED + 1000)
    elif len(sys.argv) == 1:
        main(1000, "killtest.json", SEED)
    else:
        raise SystemExit(__doc__)
