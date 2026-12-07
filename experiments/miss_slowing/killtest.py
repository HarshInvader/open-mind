"""Round 21 #4 kill test, version 3 (label-free; DRAFT, not sealed). Design: DESIGN.md section 6.

    python -I killtest.py smoke    # 20 runs per dataset, timing and effect sizes -> out/killtest_smoke.json
    python -I killtest.py          # full, 2000 runs per dataset -> out/killtest.json

No trial is ever paired with its answer. Real response times are used; the miss / correct-rejection split is not.
Each run, per subject (run.py `pseudo`): the stimulus levels are permuted over the trials (the RT sequence stays in
place, so drift and autocorrelation are real), then at each level a random set of trials, of the size the subject's
real "not seen" rate gives (behaviour totals only), is called "not seen". The whole measurement of run.py then runs:
winsorised log RT, local baseline from neighbouring "no" trials, per-level miss - CR, the primary M (only the levels
the subject misses on >= 0.9 of trials), group tests, calls. The pooled M (all levels) is tallied beside it.

Null worlds (nothing planted; a SLOWING call is false; ALL GATING):
  NULL        random pseudo-answers.
  LAPSE k/w   the pseudo-answers are not random: a trial is more likely "not seen" when its neighbours (k trials each
              side, all answers, itself excluded) are slow. Score = w z(neighbour mean log RT) + sqrt(1 - w^2) noise;
              the top share at each level is "not seen". Misses then sit in slow moments with no slowing of their own.
              k/w = 10/0.3 (the baseline's own window), 1/0.3, 1/0.6, 2/0.3, 2/0.6 (short lapses the baseline cannot
              follow; added after the independent review, which found pooled-M false calls of 0.24-0.62 there).
Planted worlds (same permutation and pseudo-answers as NULL; slowing x m, m ~ N(1, 0.5) per subject):
  S1.5, S3    log(1.015), log(1.03) added to every pseudo-miss, the same at every strength.
  D1.5, D3    reported: slowing rises with strength, level i of n gets (2 i / (n + 1)) x 1.5% or 3%.
Gates (fixed before the full run; on the primary dataset, cohen, on the primary M; the rest is reported):
  every null world called SLOWING <= 0.05;  S3 called SLOWING >= 0.80;  S3 called BOUND <= 0.05.
Earlier versions, each run once: out/killtest_v1.json (calls with GRADED), out/killtest_v2.json (pooled M as primary).
"""
import json, sys, time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as R

NRUN, NSMOKE, SEED = 2000, 20, 20261213
HET = 0.5
LAPSES = {"LAPSE 10/0.3": (10, 0.3), "LAPSE 1/0.3": (1, 0.3), "LAPSE 1/0.6": (1, 0.6), "LAPSE 2/0.3": (2, 0.3), "LAPSE 2/0.6": (2, 0.6)}
NULLS = ("NULL",) + tuple(LAPSES)
DELTA = {"S1.5": 0.015, "S3": 0.03, "D1.5": 0.015, "D3": 0.03}


def state(lrt, k):
    """Mean log RT of the k usable trials on each side (all answers, itself excluded), z-scored; nan where unusable."""
    ok = np.isfinite(lrt)
    s = np.full(len(lrt), np.nan)
    x = lrt[ok]
    v = x - R.resid(x, k)
    s[ok] = (v - v.mean()) / (v.std() + 1e-12)
    return s


def lapse_labels(d, level, rates, k, w, rng):
    sc = w * d["state"][k] + np.sqrt(1 - w ** 2) * rng.standard_normal(len(level))
    no = np.zeros(len(level), bool)
    ok = np.isfinite(d["lrt"])
    for L, p in rates.items():
        i = np.where(ok & (level == L))[0]
        no[i[np.argsort(-sc[i])[:int(round(len(i) * p))]]] = True
    return no


def plant(ds, lrt, level, no, w, m):
    Ls = R.LEVELS[ds]
    x = lrt.copy()
    for i, L in enumerate(Ls, 1):
        f = 1.0 if w[0] == "S" else 2.0 * i / (len(Ls) + 1)
        x[no & (level == L)] += np.log(1 + DELTA[w] * f) * m
    return x


def main(nrun, name):
    t0 = time.time()
    out = dict(runs=nrun, het=HET, bound=R.BOUND, primary_rate=R.PRIMARY_RATE, datasets={})
    for k, ds in enumerate(R.DATASETS):
        rng = np.random.default_rng(SEED + k)
        D = {s: R.prepare(ds, d) for s, d in R.LOAD[ds](read_answers=False).items()}
        if any(d["ans"] is not None for d in D.values()):
            raise RuntimeError("the kill test must not load answers")
        rates = R.no_rates(ds)
        plev = {s: R.primary_levels(ds, rates[s]) for s in D}
        for d in D.values():
            d["state"] = {kk: state(d["lrt"], kk) for kk in {v[0] for v in LAPSES.values()}}
        worlds = NULLS + tuple(w for w in DELTA if not (w[0] == "D" and len(R.LEVELS[ds]) < R.MIN_LEVELS_DOSE))
        T = {w: {key: dict(calls={}, m=[]) for key in ("M", "Mp")} for w in worlds}
        nprim = []
        for _ in range(nrun):
            lab = {s: R.pseudo(d, rates[s], rng) for s, d in D.items()}
            mult = {s: rng.normal(1.0, HET) for s in D}
            for w in worlds:
                res = {}
                for s, d in D.items():
                    level, no = lab[s]
                    if w in LAPSES:
                        no = lapse_labels(d, level, rates[s], *LAPSES[w], rng)
                    x = plant(ds, d["lrt"], level, no, w, mult[s]) if w in DELTA else d["lrt"]
                    m = R.measure(ds, x, level, no, plev[s])
                    if m is not None:
                        res[s] = m
                for key in ("M", "Mp"):
                    call, st = R.decide(ds, res, rng, key)
                    T[w][key]["calls"][call] = T[w][key]["calls"].get(call, 0) + 1
                    T[w][key]["m"].append(st["mean"] if st["mean"] is not None else np.nan)
                if w == "NULL":
                    nprim.append(sum("M" in v for v in res.values()))
        o = dict(subjects=len(D), median_with_primary_M=float(np.median(nprim)), worlds={})
        print(f"{ds}: {len(D)} subjects ({o['median_with_primary_M']:.0f} with a primary M), {nrun} runs, {time.time() - t0:.0f} s", flush=True)
        for w in worlds:
            o["worlds"][w] = {}
            for key in ("M", "Mp"):
                c = {k2: v / nrun for k2, v in T[w][key]["calls"].items()}
                mm = np.array(T[w][key]["m"], float)
                o["worlds"][w][key] = dict(calls=c, slowing=c.get("SLOWING", 0), faster=c.get("FASTER", 0), bound=c.get("BOUND", 0),
                                           mean=float(np.nanmean(mm)) if np.isfinite(mm).any() else None,
                                           sd=float(np.nanstd(mm)) if np.isfinite(mm).any() else None)
            a, b = o["worlds"][w]["M"], o["worlds"][w]["Mp"]
            f = lambda v: "   n/a" if v is None else f"{100 * v:+.2f}%"
            print(f"  {w:13s} primary M: SLOWING {a['slowing']:.3f} FASTER {a['faster']:.3f} BOUND {a['bound']:.3f} mean {f(a['mean'])} sd {f(a['sd'])}"
                  f" | pooled M: SLOWING {b['slowing']:.3f} FASTER {b['faster']:.3f} mean {f(b['mean'])}", flush=True)
        out["datasets"][ds] = o
    W = out["datasets"][R.PRIMARY]["worlds"]
    g = dict(null_false={w: W[w]["M"]["slowing"] for w in NULLS}, s3_detect=W["S3"]["M"]["slowing"], s3_bound=W["S3"]["M"]["bound"])
    out["gates"] = g
    out["PASS"] = bool(max(g["null_false"].values()) <= 0.05 and g["s3_detect"] >= 0.80 and g["s3_bound"] <= 0.05)
    out["seconds"] = time.time() - t0
    (HERE / "out").mkdir(exist_ok=True)
    json.dump(out, open(HERE / "out" / name, "w"), indent=1)
    print("gates (cohen, primary M):", g, "PASS" if out["PASS"] else "FAIL", f"{out['seconds']:.0f} s")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "smoke":
        main(NSMOKE, "killtest_smoke.json")
    else:
        if (HERE / "out" / "killtest.json").exists():
            raise RuntimeError("out/killtest.json exists: the full kill test runs once per version")
        main(NRUN, "killtest.json")
