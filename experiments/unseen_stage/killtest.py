"""Round 22 #2 kill test (label-free; DRAFT, not sealed). Design: DESIGN.md section 6.

    python -I killtest.py smoke    # 4 runs on a separate seed, timing only -> out/killtest_smoke.json
    python -I killtest.py          # full, once -> out/killtest.json (refuses to overwrite)

No trial is ever paired with an answer. Pseudo-unseen sets are drawn at each subject's real unseen COUNT share
(behaviour totals from ../ds006171_r/killtest.py `counts`), then the measurement of run.py runs unchanged: stratified
folds, fold-internal HEOG + VEOG regression, all-trial stage decoders, unseen-trial AUCs, group tests, calls.

Planting acts on pseudo-unseen trials only. "Thin to k" = the stage's segment (posterior features and both EOG pairs
together) of a random 1 - k share of the pseudo-unseen trials is permuted among those trials whatever their side, so
the pseudo-unseen set keeps k of that stage's side code with real noise. "Erase" = thin to 0.

  M_ONLY  random labels; L erased, M untouched.                      gate M-ONLY >= 0.80; L-ONLY <= 0.05; BOTH <= 0.05
  L_ONLY  random labels; M erased, L untouched.                      gate L-ONLY >= 0.80; M-ONLY <= 0.05; BOTH <= 0.05
  BOTH    random labels; M and L each thinned to KEEP = 0.59.        gate one-stage call <= 0.05 (BOTH rate reported)
  NULL    random labels; M and L erased.                             gate one-stage call <= 0.05; BOTH <= 0.05
  AMP     labels follow contrast and 290-600 ms posterior amplitude (pseudo-unseen = lower contrast, smaller
          amplitude; never side); M and L each thinned to 0.59.      gate one-stage call <= 0.05
  LAPSE   labels come in runs along the session (smoothed noise): pseudo-unseen trials gather in stretches;
          M and L each thinned to 0.59.                              gate one-stage call <= 0.05
A one-stage call = M-ONLY or L-ONLY. REVERSED must stay <= 0.05 in every world.
"""
import json, sys, time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as R

NRUN, SEED = 1000, 20261214
KEEP = 0.59
W_CON, W_AMP, W_LAPSE, LAPSE_K = 0.3, 0.4, 0.8, 11
WORLDS = ("M_ONLY", "L_ONLY", "BOTH", "NULL", "AMP", "LAPSE")
OUT = HERE / "out"


def zs(x):
    return (x - x.mean()) / (x.std() + 1e-12)


def labels(n, n0, rng, drive=None):
    """Awareness labels (1 pseudo-seen, 0 pseudo-unseen) with exactly n0 pseudo-unseen: random, or the n0 trials
    highest in drive + noise (drive never uses side)."""
    aw = np.ones(n, int)
    if drive is None:
        aw[rng.choice(n, n0, replace=False)] = 0
    else:
        aw[np.argsort(-(drive + np.sqrt(max(1 - np.var(drive), 0.05)) * rng.standard_normal(n)))[:n0]] = 0
    return aw


def lapse_drive(n, rng):
    return W_LAPSE * zs(np.convolve(rng.standard_normal(n + LAPSE_K - 1), np.ones(LAPSE_K) / np.sqrt(LAPSE_K), "valid"))


def thin(d, w, aw, keep, rng):
    """Stage w features with the pseudo-unseen set thinned to `keep` of its side code. Returns F, E (copies)."""
    U = np.where(aw == 0)[0]
    src = rng.permutation(U)[:int(round((1 - keep) * len(U)))]
    dst = rng.permutation(src)
    F, E = d["F" + w].copy(), d["E" + w].copy()
    F[src], E[src] = d["F" + w][dst], d["E" + w][dst]
    return F, E


def main(smoke):
    dest = OUT / ("killtest_smoke.json" if smoke else "killtest.json")
    if dest.exists() and not smoke:
        raise RuntimeError("out/killtest.json exists: the full kill test runs once")
    if R.RESULT.exists():
        raise RuntimeError("result.json exists: the kill test belongs before the run")
    rng = np.random.default_rng(SEED + (7 if smoke else 0))
    nrun = 4 if smoke else NRUN
    D, n0 = {}, {}
    for s in R.subjects():
        d = R.load(s, read_answers=False)
        if d.get("ans") is not None:
            raise RuntimeError("kill test must not load answers")
        if "y" in d:
            h, m, _, _ = R.LL.RK.counts(s)               # behaviour totals only
            D[s], n0[s] = d, int(round(d["n"] * m / (h + m)))
            amp = np.concatenate([d["BM"][:, :, 1:], d["BL"][:, :, :2]], 2).mean((1, 2))      # 287.5-600 ms posterior mean
            d["amp_drive"] = -(W_CON * zs(np.log(d["con"])) + W_AMP * zs(amp))
    print(f"{len(D)} subjects; median pseudo-unseen {np.median(list(n0.values()))}; "
          f"mean unseen share {np.mean([n0[s] / D[s]['n'] for s in D]):.3f}", flush=True)
    calls = {w: [] for w in WORLDS}
    eff = {w: dict(M=[], L=[]) for w in WORLDS}
    nsub, t0 = {w: [] for w in WORLDS}, time.time()
    for it in range(nrun):
        A = {w: dict(M=[], L=[]) for w in WORLDS}
        for s, d in D.items():
            y = d["y"]
            aw = labels(d["n"], n0[s], rng)
            P = R.plan(y, aw, rng)
            if P["ok"]:
                un = aw == 0
                a = {}
                for w in "ML":
                    a[w, "full"] = R.side_auc(R.scores(d["F" + w], d["E" + w], y, P["folds"]), y, un)
                    for nm, keep in (("thin", KEEP), ("erase", 0.0)):
                        F, E = thin(d, w, aw, keep, rng)
                        a[w, nm] = R.side_auc(R.scores(F, E, y, P["folds"]), y, un)
                for world, km, kl in (("M_ONLY", "full", "erase"), ("L_ONLY", "erase", "full"), ("BOTH", "thin", "thin"), ("NULL", "erase", "erase")):
                    A[world]["M"].append(a["M", km]); A[world]["L"].append(a["L", kl])
            for world, drive in (("AMP", d["amp_drive"]), ("LAPSE", lapse_drive(d["n"], rng))):
                aw = labels(d["n"], n0[s], rng, drive)
                P = R.plan(y, aw, rng)
                if P["ok"]:
                    for w in "ML":
                        F, E = thin(d, w, aw, KEEP, rng)
                        A[world][w].append(R.side_auc(R.scores(F, E, y, P["folds"]), y, aw == 0))
        for w in WORLDS:
            c, _ = R.decide(A[w]["M"], A[w]["L"], rng)
            calls[w].append(c); nsub[w].append(len(A[w]["M"]))
            for k in "ML":
                eff[w][k].append(float(np.mean(A[w][k])))
        if smoke or (it + 1) % 10 == 0:
            print(it + 1, {w: tuple(calls[w].count(c) for c in ("M-ONLY", "L-ONLY", "BOTH")) for w in WORLDS}, f"{time.time() - t0:.0f}s", flush=True)
    out = dict(nrun=nrun, keep=KEEP, seconds=time.time() - t0, worlds={})
    for w in WORLDS:
        out["worlds"][w] = dict(**{c: calls[w].count(c) / nrun for c in R.CALLS}, n_subjects_min=int(min(nsub[w])),
                                mean_auc={k: float(np.mean(v)) for k, v in eff[w].items()},
                                sd_over_runs={k: float(np.std(v, ddof=1)) for k, v in eff[w].items()},
                                sd_over_runs_M_minus_L=float(np.std(np.array(eff[w]["M"]) - np.array(eff[w]["L"]), ddof=1)))
        print(w, out["worlds"][w], flush=True)
    W = out["worlds"]
    one = lambda w: W[w]["M-ONLY"] + W[w]["L-ONLY"]
    out["gates"] = dict(m_only_detection=W["M_ONLY"]["M-ONLY"], l_only_detection=W["L_ONLY"]["L-ONLY"],
                        m_only_world_wrong_stage=W["M_ONLY"]["L-ONLY"], l_only_world_wrong_stage=W["L_ONLY"]["M-ONLY"],
                        both_false_one_stage=one("BOTH"), null_false_one_stage=one("NULL"),
                        amp_false_one_stage=one("AMP"), lapse_false_one_stage=one("LAPSE"),
                        worst_false_both=max(W[w]["BOTH"] for w in ("M_ONLY", "L_ONLY", "NULL")),
                        worst_reversed=max(W[w]["REVERSED"] for w in WORLDS))
    G = out["gates"]
    out["reported_not_gated"] = dict(both_detection=W["BOTH"]["BOTH"], amp_both=W["AMP"]["BOTH"], lapse_both=W["LAPSE"]["BOTH"])
    out["PASS"] = bool(G["m_only_detection"] >= 0.80 and G["l_only_detection"] >= 0.80
                       and all(G[k] <= 0.05 for k in G if k not in ("m_only_detection", "l_only_detection")))
    print("KILLTEST", "PASS" if out["PASS"] else "FAIL", G, out["reported_not_gated"])
    OUT.mkdir(exist_ok=True)
    json.dump(out, open(dest, "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1:] == ["smoke"])
