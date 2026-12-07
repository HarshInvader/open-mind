"""Round 22 #4 kill test (label-free; DRAFT, not sealed). Design: DESIGN.md section 6.

    python -I killtest.py smoke    # 20 runs, timing only -> out/killtest_smoke.json
    python -I killtest.py          # full, 1000 runs -> out/killtest.json (runs once)

The answers are used ONLY as material to permute. run.py load(answers="shuffled") permutes them within subject x side x
contrast bin (and, inside each bin, the parity of the trial's order on its side; run.py bins_of) before returning, so the real order of answers never reaches this file. The real same-side vs other-side
difference is never computed or printed; only the planted difference is evaluated.

Each run, per subject: reshuffle the answers within subject x side x contrast bin; then three worlds from that shuffle
(0, +1.5, +3 points planted on same-side trials after an unseen Gabor); then run.py's measurement, group test and call.

Gates (the spec's two, fixed before any run; nothing else gates):
  +3 points called SAME-SIDE HELPS >= 0.80;   0 points called SAME-SIDE HELPS or HURTS <= 0.05.
"""
import json, sys, time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as R

NRUN, NSMOKE, SEED = 1000, 20, 20261215
PLANTS = (0.0, 0.015, 0.03)


def plant(d, ans, ok, same, delta, u, rate):
    """In trial order: a trial that follows an unseen Gabor on the same side (answers as already planted) and is itself
    unseen becomes seen with probability delta / (1 - seen rate of its cell). u: one uniform draw per trial, shared by
    the worlds. Returns the planted answers and the number of switches."""
    a = ans.copy()
    if delta == 0:
        return a, 0
    k = 0
    for t in np.where(ok & same)[0]:
        if a[t] == 0 and a[t - 1] == 0 and u[t] < delta / (1.0 - rate[d["cell"][t]]):
            a[t] = 1; k += 1
    return a, k


def main(nrun, name):
    t0 = time.time()
    rng = np.random.default_rng(SEED)
    D = {s: R.load(s, answers="shuffled", rng=rng) for s in R.subjects()}       # answers arrive already permuted
    P, rate = {}, {}
    for s, d in D.items():
        P[s] = R.pairs(d)
        rate[s] = np.array([np.mean(d["ans"][d["answered"] & (d["cell"] == c)] == 1) if (d["answered"] & (d["cell"] == c)).any() else 0.0
                            for c in range(R.NCELL)])                       # constant under the shuffle
    T = {p: dict(calls={}, mean=[], inside=0, pairs=[], switched=[]) for p in PLANTS}
    for i in range(nrun):
        res = {p: {} for p in PLANTS}
        sw = {p: 0 for p in PLANTS}
        for s, d in D.items():
            a0 = R.shuffle(d, d["ans"], rng)
            u = rng.random(len(a0))
            for p in PLANTS:
                a, k = plant(d, a0, *P[s], p, u, rate[s])
                sw[p] += k
                res[p][s] = R.measure(d, a, rng, classes=(0,))
        for p in PLANTS:
            call, st = R.decide(res[p], rng, control=False)
            T[p]["calls"][call] = T[p]["calls"].get(call, 0) + 1
            T[p]["mean"].append(st["unseen"]["mean"] if "unseen" in st else np.nan)
            T[p]["inside"] += int(st.get("inside_bound", False))
            T[p]["pairs"].append(float(np.median([v["pairs_unseen"] for v in res[p].values()])))
            T[p]["switched"].append(sw[p] / len(D))
        if (i + 1) % 50 == 0:
            print(f"run {i + 1}/{nrun}, {time.time() - t0:.0f} s", flush=True)
    out = dict(runs=nrun, subjects=len(D), plants={}, caliper=R.CALIPER, nbin=R.NBIN, bound=R.BOUND)
    for p in PLANTS:
        c = {k: v / nrun for k, v in T[p]["calls"].items()}
        m = np.array(T[p]["mean"], float)
        out["plants"][str(p)] = dict(helps=c.get("SAME-SIDE HELPS", 0.0), hurts=c.get("SAME-SIDE HURTS", 0.0), calls=c,
                                     mean_D=float(np.nanmean(m)), sd_D=float(np.nanstd(m)), ci90_inside_bound=T[p]["inside"] / nrun,
                                     median_pairs=float(np.median(T[p]["pairs"])), switched_per_subject=float(np.mean(T[p]["switched"])))
        o = out["plants"][str(p)]
        print(f"planted {100 * p:+.1f} points: HELPS {o['helps']:.3f} HURTS {o['hurts']:.3f} | mean D {100 * o['mean_D']:+.2f} sd {100 * o['sd_D']:.2f} points"
              f" | 90% CI inside +-3: {o['ci90_inside_bound']:.3f} | median pairs {o['median_pairs']:.1f}", flush=True)
    g = dict(detect_3=out["plants"]["0.03"]["helps"], false_0=out["plants"]["0.0"]["helps"] + out["plants"]["0.0"]["hurts"])
    out["gates"] = g
    out["PASS"] = bool(g["detect_3"] >= 0.80 and g["false_0"] <= 0.05)
    out["seconds"] = time.time() - t0
    (HERE / "out").mkdir(exist_ok=True)
    json.dump(out, open(HERE / "out" / name, "w"), indent=1)
    print("gates:", g, "detect_3", "PASS" if g["detect_3"] >= 0.80 else "FAIL", "| false_0", "PASS" if g["false_0"] <= 0.05 else "FAIL",
          "| KILLTEST", "PASS" if out["PASS"] else "FAIL", f"{out['seconds']:.0f} s")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "smoke":
        main(NSMOKE, "killtest_smoke.json")
    else:
        if (HERE / "out" / "killtest.json").exists():
            raise RuntimeError("out/killtest.json exists: the full kill test runs once")
        main(NRUN, "killtest.json")
