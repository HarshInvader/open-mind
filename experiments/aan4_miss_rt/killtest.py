"""Round 25 #1 kill test (label-free; DRAFT, not sealed). Design: DESIGN.md section 6.

    .venv/bin/python -I experiments/aan4_miss_rt/killtest.py smoke   # 20 studies: timing only -> out/killtest_smoke.json
    .venv/bin/python -I experiments/aan4_miss_rt/killtest.py         # full, 1000 studies, ONCE -> out/killtest.json

No response time is ever paired with its real trial type: run.load(read_types=False) never indexes the cond column.
Real press times are used, in their real order. Each study, per subject: inside each "press if not heard" block the
real numbers of timed misses, correct rejections (CR) and audible-tone presses (behaviour counts) are dealt over that
block's timed presses. The whole of run.py's measurement then runs: winsorised log time, M with block terms, the 95%
t-interval over subjects, the call. The secondary Ms (same set of 10) is tallied beside it and gates nothing.

Worlds (1000 studies each; the same random deal is used for NULL and the plants):
  NULL        labels dealt at random within block. Truth 0.
  P+4, P-4    NULL labels; +-0.04 log units (M = +-4, on the EQUAL bound) x m added to every pseudo-miss, m ~ N(1, 0.5)
              per subject (as in round 21 #4).
  LAPSE k/w   truth 0, labels not random (round 21 #4 v3, its five settings): a press is more likely called a miss when
              its neighbours (k timed presses each side in the block, itself excluded) are slow. Score = w z(neighbour
              mean log time) + sqrt(1 - w^2) noise; the top n_miss scores in the block are the misses. Misses then sit
              in slow moments with no slowing of their own. k/w = 10/0.3, 1/0.3, 1/0.6, 2/0.3, 2/0.6.
  SETS        reported, gates nothing: truth 0, labels dealt at random inside each set of 10 trials at the set's real
              counts. Keeps the real link between how many tones a stretch misses and how slow that stretch is.
Gates (the spec's, experiments/rules/round25_draft.md study 1; fixed before the full run; on M):
  G1  NULL called EQUAL-WITHIN-4 >= 0.80
  G2  P+4 called SLOWER >= 0.80
  G3  NULL called SLOWER <= 0.07 and called FASTER <= 0.07
  G4  every LAPSE world called SLOWER <= 0.07 and called FASTER <= 0.07
  G5  P+4 called EQUAL-WITHIN-4 <= 0.07 and P-4 called EQUAL-WITHIN-4 <= 0.07
"""
import json, sys, time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as R

NRUN, NSMOKE, SEED = 1000, 20, 20261226
HET, DELTA = 0.5, {"P+4": 0.04, "P-4": -0.04}
LAPSES = {"LAPSE 10/0.3": (10, 0.3), "LAPSE 1/0.3": (1, 0.3), "LAPSE 1/0.6": (1, 0.6), "LAPSE 2/0.3": (2, 0.3), "LAPSE 2/0.6": (2, 0.6)}
WORLDS = ("NULL", "P+4", "P-4") + tuple(LAPSES) + ("SETS",)
CALLS = ("SLOWER", "FASTER", "EQUAL-WITHIN-4", "INCONCLUSIVE")


def state(d, k):
    """z-scored (within block) mean log time of the k usable timed presses on each side; 0 where the press is unusable."""
    s = np.zeros(len(d["lrt"]))
    for b in range(3):
        i = np.where((d["blk"] == b) & np.isfinite(d["lrt"]))[0]
        if len(i) > 2:
            v = R.neighbour_mean(d["lrt"][i], k)
            s[i] = (v - v.mean()) / (v.std() + 1e-12)
    return s


def lapse_labels(d, n, k, w, rng):
    sc = w * d["state"][k] + np.sqrt(1 - w ** 2) * rng.standard_normal(len(d["rt"]))
    lab = np.empty(len(sc), int)
    for b in np.unique(d["bno"]):
        i = rng.permutation(np.where(d["bno"] == b)[0])
        nm, nctl = n[int(b)][R.MISS], n[int(b)][R.CTRL]
        lab[i[:nctl]] = R.CTRL
        j = i[nctl:]
        j = j[np.argsort(-sc[j])]
        lab[j[:nm]] = R.MISS
        lab[j[nm:]] = R.CR
    return lab


def set_labels(d, sets, rng):
    lab = np.empty(len(d["rt"]), int)
    for b in np.unique(d["bno"]):
        for k, (nm, nctl, ncr) in sets[int(b)].items():
            i = np.where((d["bno"] == b) & (d["st"] == k))[0]
            if nm + nctl + ncr != len(i):
                raise RuntimeError("set counts and timed presses disagree")
            lab[i] = rng.permutation(np.r_[np.full(nm, R.MISS), np.full(nctl, R.CTRL), np.full(ncr, R.CR)])
    return lab


def main(nrun, name):
    t0 = time.time()
    rng = np.random.default_rng(SEED)
    C, nh, heard, D = R.setup()
    for d in D.values():
        d["state"] = {k: state(d, k) for k in {v[0] for v in LAPSES.values()}}
    T = {w: dict(calls=dict.fromkeys(CALLS, 0), M=[], half=[], n=[], Ms=[], Ms_up=0, Ms_down=0) for w in WORLDS}
    for _ in range(nrun):
        lab = {s: R.pseudo(d, C[s]["n"], rng) for s, d in D.items()}
        mult = {s: rng.normal(1.0, HET) for s in D}
        for w in WORLDS:
            M, Ms = [], []
            for s, d in D.items():
                x, L = d["lrt"], lab[s]
                if w in LAPSES:
                    L = lapse_labels(d, C[s]["n"], *LAPSES[w], rng)
                elif w == "SETS":
                    L = set_labels(d, C[s]["sets"], rng)
                elif w in DELTA:
                    x = x + DELTA[w] * mult[s] * (L == R.MISS)
                m = R.measure(x, d["blk"], d["setid"], L)
                if m is not None:
                    M.append(m["M"])
                    if "Ms" in m:
                        Ms.append(m["Ms"])
            call, st = R.decide(M)
            t = T[w]
            t["calls"][call] += 1; t["M"].append(st["mean"]); t["half"].append((st["hi"] - st["lo"]) / 2); t["n"].append(st["n"])
            s2 = R.tint(Ms)
            t["Ms"].append(s2["mean"]); t["Ms_up"] += s2["lo"] > 0; t["Ms_down"] += s2["hi"] < 0
    out = dict(studies=nrun, seed=SEED, het=HET, bound=R.BOUND, subjects=len(D), worlds={})
    for w in WORLDS:
        t = T[w]
        o = {c: t["calls"][c] / nrun for c in CALLS}
        o.update(mean_M=float(np.mean(t["M"])), sd_M=float(np.std(t["M"])), median_half_width=float(np.median(t["half"])),
                 min_subjects=int(min(t["n"])), Ms_mean=float(np.mean(t["Ms"])), Ms_sd=float(np.std(t["Ms"])),
                 Ms_interval_above_0=t["Ms_up"] / nrun, Ms_interval_below_0=t["Ms_down"] / nrun)
        out["worlds"][w] = o
        print(f"{w:13s} SLOWER {o['SLOWER']:.3f} FASTER {o['FASTER']:.3f} EQUAL {o['EQUAL-WITHIN-4']:.3f} INCONCL {o['INCONCLUSIVE']:.3f} | "
              f"M mean {o['mean_M']:+.2f} sd {o['sd_M']:.2f} half-width {o['median_half_width']:.2f} n>={o['min_subjects']} | "
              f"Ms mean {o['Ms_mean']:+.2f} sd {o['Ms_sd']:.2f} above 0 {o['Ms_interval_above_0']:.3f} below 0 {o['Ms_interval_below_0']:.3f}", flush=True)
    W = out["worlds"]
    g = {"G1 NULL EQUAL >= 0.80": W["NULL"]["EQUAL-WITHIN-4"] >= 0.80,
         "G2 P+4 SLOWER >= 0.80": W["P+4"]["SLOWER"] >= 0.80,
         "G3 NULL SLOWER <= 0.07, FASTER <= 0.07": W["NULL"]["SLOWER"] <= 0.07 and W["NULL"]["FASTER"] <= 0.07,
         "G4 LAPSE worlds SLOWER <= 0.07, FASTER <= 0.07": all(W[w]["SLOWER"] <= 0.07 and W[w]["FASTER"] <= 0.07 for w in LAPSES),
         "G5 P+4 and P-4 EQUAL <= 0.07": W["P+4"]["EQUAL-WITHIN-4"] <= 0.07 and W["P-4"]["EQUAL-WITHIN-4"] <= 0.07}
    out["gates"] = {k: bool(v) for k, v in g.items()}
    out["G4_by_world"] = {w: bool(W[w]["SLOWER"] <= 0.07 and W[w]["FASTER"] <= 0.07) for w in LAPSES}
    out["PASS"] = bool(all(g.values())) if nrun == NRUN else None
    out["seconds"] = time.time() - t0
    (HERE / "out").mkdir(exist_ok=True)
    json.dump(out, open(HERE / "out" / name, "x" if nrun == NRUN else "w"), indent=1)
    print("gates:", out["gates"], "| G4 by world:", out["G4_by_world"])
    print("KILL TEST:", {True: "PASS", False: "FAIL", None: "smoke (no verdict)"}[out["PASS"]], f"{out['seconds']:.0f} s")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "smoke":
        main(NSMOKE, "killtest_smoke.json")
    elif len(sys.argv) > 1:
        raise SystemExit("usage: killtest.py [smoke]")
    else:
        if (HERE / "out" / "killtest.json").exists():
            raise RuntimeError("out/killtest.json exists: the full kill test runs once")
        main(NRUN, "killtest.json")
