"""Round 23 #2 kill test (label-free). Design: DESIGN.md section 6.

    python -I killtest.py calib      # label-free world calibration -> out/killtest_calib.json (not the gated run)
    python -I killtest.py smoke      # 6 studies, timing and plumbing only -> out/killtest_smoke.json
    python -I killtest.py part 0     # 500 studies -> out/killtest_part0.json   (parts 0 and 1 run side by side)
    python -I killtest.py part 1
    python -I killtest.py merge      # 1,000 studies -> out/killtest.json with the four gates (refuses to overwrite)

No trial is ever paired with an answer: the only behaviour read is each subject's hit and miss TOTALS
(../ds006171_r/killtest.py `counts`). The measurement, eligibility, interval and call are run.py's, unchanged.

Pseudo-answers (the same in every world): logistic model of ln contrast plus a planted slow latent state.
  state   Gaussian noise over the subject's stimulus-trial sequence, smoothed with a Gaussian kernel (SD 32 trials,
          about 78 s), cut at its median over kept trials: 1 = sensitive epoch, 0 = insensitive. Independent of EEG.
  answer  score = B_CON z(ln contrast) + B_STATE state + logistic noise; the top (real hit count) trials are
          pseudo-seen. So counts are the real ones, and the seen share is higher in sensitive epochs.
Worlds (same pseudo-answers, folds, matchings and thinning draws in all five):
  NULL            data untouched.
  TRIAL-SPECIFIC  the code is thinned on PSEUDO-UNSEEN trials (thinning follows the answer).
  SLOW-STATE      the code is thinned on INSENSITIVE-EPOCH trials, whatever the answer (thinning follows the latent
                  state only). The seen advantage at matched contrast then comes only from drift between epochs.
  BOUND-0.042, BOUND-0.085   as TRIAL-SPECIFIC, weaker, so that the mean D_w sits on a call bound.
Thinning: a trial of the thinned class is picked with probability q; picked left and right trials swap their early
segments (posterior EEG and EOG bins together), so a picked trial carries the other side's real segment. The code
removed is given back to the other class (pseudo-seen, or sensitive-epoch): +-(nswapped / n_other) T is added to
its right/left trials, T = leave-one-subject-out group mean right-minus-left early pattern. So the all-trial mean
right-minus-left pattern is kept in expectation (as ruled for round 21 #1's kill test).
q per world is set in `calib` by interpolation on a grid, with shared random draws:
  TRIAL-SPECIFIC and SLOW-STATE: mean contrast-matched difference (round 21 #1's estimator) = 0.127;
  BOUND worlds: mean D_w = 0.042 and 0.085.
"""
import json, sys, time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as A

R, OUT = A.R, A.OUT
NSTUDY, NPART, SEED = 1000, 2, 20261213
SIGMA, B_CON, B_STATE = 32.0, 0.5, 2.5
TARGET = 0.127
GRID = dict(answer=(0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.50),
            state=(0.0, 0.20, 0.40, 0.60, 0.80, 1.00))
NCAL, SEED_CAL = 40, 20261214
WORLDS = ("NULL", "TRIAL-SPECIFIC", "SLOW-STATE", "BOUND-0.042", "BOUND-0.085")
KIND = {"NULL": "answer", "TRIAL-SPECIFIC": "answer", "SLOW-STATE": "state", "BOUND-0.042": "answer", "BOUND-0.085": "answer"}
GATES = "TRIAL-SPECIFIC >= 0.80 in TRIAL-SPECIFIC; SLOW-STATE >= 0.80 in SLOW-STATE; TRIAL-SPECIFIC <= 0.07 in BOUND-0.042; SLOW-STATE <= 0.07 in BOUND-0.085"


def setup():
    D, beh = {}, {}
    for s in R.subjects():
        h, m, _, _ = R.RK.counts(s)                          # behaviour totals only
        beh[s] = [int(h), int(m)]
        d = A.load(s, read_answers=False)
        if "y" in d:
            d["hit"] = h / (h + m)
            d["zc"] = (d["lnc"] - d["lnc"].mean()) / (d["lnc"].std() + 1e-12)
            D[s] = d
    dif = {s: d["FE"][d["y"] == 1].mean(0) - d["FE"][d["y"] == 0].mean(0) for s, d in D.items()}
    for s, d in D.items():
        d["T"] = np.mean([v for k, v in dif.items() if k != s], axis=0)
    return D, beh


def draw(d, rng):
    """Latent state, pseudo-answers and thinning uniforms for one subject in one study."""
    half = int(4 * SIGMA)
    ker = np.exp(-0.5 * (np.arange(-half, half + 1) / SIGMA) ** 2)
    L = np.convolve(rng.standard_normal(d["n_stim"] + 2 * half), ker, "valid")[d["idx"]]
    state = (L > np.median(L)).astype(int)
    sc = B_CON * d["zc"] + B_STATE * state + rng.logistic(size=d["n"])
    aw = np.zeros(d["n"], int); aw[np.argsort(-sc)[:int(round(d["n"] * d["hit"]))]] = 1
    return state, aw, rng.random(d["n"]), int(rng.integers(1 << 31))


def world(d, aw, state, u, pseed, kind, q):
    """Early EEG and EOG features of one subject with the code thinned where v = 0 (v = answer or state)."""
    if q <= 0:
        return d["FE"], d["EE"]
    v = aw if kind == "answer" else state
    rng = np.random.default_rng(pseed)
    pick = (v == 0) & (u < q)
    a, b = rng.permutation(np.where(pick & (d["y"] == 0))[0]), rng.permutation(np.where(pick & (d["y"] == 1))[0])
    m = min(len(a), len(b)); a, b = a[:m], b[:m]
    FE, EE = d["FE"].copy(), d["EE"].copy()
    FE[a], FE[b] = d["FE"][b], d["FE"][a]
    EE[a], EE[b] = d["EE"][b], d["EE"][a]
    on = v == 1
    FE[on] += (d["y"][on, None] - 0.5) * (2.0 * 2 * m / on.sum()) * d["T"][None, :]
    return FE, EE


def lag1(aw):
    a = aw - aw.mean()
    return float((a[1:] * a[:-1]).sum() / (a ** 2).sum())


def calib():
    if (OUT / "killtest_calib.json").exists():
        raise RuntimeError("out/killtest_calib.json exists: refusing to overwrite")
    D, _ = setup()
    t0 = time.time()
    curve = {k: {str(q): dict(D_w=[], D_match=[], alltrial=[]) for q in GRID[k]} for k in GRID}
    extra = dict(lag1=[], seen_share_gap=[], info=[])
    for it in range(NCAL):
        rng = np.random.default_rng([SEED_CAL, it])
        acc = {k: {str(q): dict(D_w=[], D_match=[], alltrial=[]) for q in GRID[k]} for k in GRID}
        for s, d in D.items():
            state, aw, u, pseed = draw(d, rng)
            P, why = A.eligible_plan(d, aw, rng)
            if P is None:
                continue
            fold = rng.permutation(d["n"]) % R.KFOLD
            extra["lag1"].append(lag1(aw)); extra["seen_share_gap"].append(float(aw[state == 1].mean() - aw[state == 0].mean()))
            for k in GRID:
                for q in GRID[k]:
                    F, E = world(d, aw, state, u, pseed, k, q)
                    m = A.measure(d, F, E, aw, P)
                    if k == "answer" and q == 0:
                        extra["info"].append(sum(m["info"]))
                    acc[k][str(q)]["D_w"].append(m["D_w"]); acc[k][str(q)]["D_match"].append(m["D_match"])
                    acc[k][str(q)]["alltrial"].append(R.pooled_auc(F, E, d["y"], fold))
        for k in GRID:
            for q in GRID[k]:
                for key in ("D_w", "D_match", "alltrial"):
                    curve[k][str(q)][key].append(float(np.mean(acc[k][str(q)][key])))
        print(it + 1, f"{time.time() - t0:.0f}s", flush=True)
    mean = {k: {q: {key: float(np.mean(v)) for key, v in c.items()} for q, c in curve[k].items()} for k in GRID}

    def solve(kind, key, target):
        qs = np.array(GRID[kind]); ys = np.array([mean[kind][str(q)][key] for q in qs])
        if not np.all(np.diff(ys) > 0):
            raise RuntimeError(f"{kind} {key} curve is not increasing: {ys}")
        if not ys[0] < target < ys[-1]:
            raise RuntimeError(f"world not buildable: {kind} {key} target {target} outside [{ys[0]:.4f}, {ys[-1]:.4f}]")
        return float(np.interp(target, ys, qs))

    q = {"NULL": 0.0, "TRIAL-SPECIFIC": solve("answer", "D_match", TARGET), "SLOW-STATE": solve("state", "D_match", TARGET),
         "BOUND-0.042": solve("answer", "D_w", A.LO_BOUND), "BOUND-0.085": solve("answer", "D_w", A.HI_BOUND)}
    out = dict(q=q, curve_mean=mean, ncal=NCAL, sigma=SIGMA, b_con=B_CON, b_state=B_STATE, target=TARGET,
               pseudo_answer_lag1=float(np.mean(extra["lag1"])), seen_share_gap=float(np.mean(extra["seen_share_gap"])),
               median_pair_information=float(np.median(extra["info"])), seconds=time.time() - t0)
    for k in GRID:
        for qq in GRID[k]:
            print(k, qq, {key: round(v, 4) for key, v in mean[k][str(qq)].items()})
    print("q per world:", {k: round(v, 4) for k, v in q.items()})
    print(f"pseudo-answer lag-1 autocorrelation {out['pseudo_answer_lag1']:+.3f} (real: +0.045); seen share, sensitive minus "
          f"insensitive epochs {out['seen_share_gap']:.3f}; median pair information {out['median_pair_information']:.1f}")
    OUT.mkdir(exist_ok=True)
    (OUT / "killtest_calib.json").write_text(json.dumps(out, indent=1) + "\n")


def studies(part, n, name):
    path = OUT / name
    if path.exists():
        raise RuntimeError(f"{path.name} exists: refusing to overwrite")
    C = json.loads((OUT / "killtest_calib.json").read_text())
    D, beh = setup()
    rec = {w: dict(call=[], mean=[], se=[], D_match=[], D_all=[], D_8=[]) for w in WORLDS}
    nsub, t0 = [], time.time()
    for it in range(n):
        rng = np.random.default_rng([SEED, part, it])
        per = {w: [] for w in WORLDS}
        for s, d in D.items():
            state, aw, u, pseed = draw(d, rng)
            P, why = A.eligible_plan(d, aw, rng)
            if P is None:
                continue
            for w in WORLDS:
                per[w].append(A.measure(d, *world(d, aw, state, u, pseed, KIND[w], C["q"][w]), aw, P))
        nsub.append(len(per["NULL"]))
        for w in WORLDS:
            st = A.group([m["D_w"] for m in per[w]])
            rec[w]["call"].append(A.call(st)); rec[w]["mean"].append(st["mean"]); rec[w]["se"].append(st["se"])
            for k in ("D_match", "D_all", "D_8"):
                rec[w][k].append(float(np.mean([m[k] for m in per[w]])))
        if (it + 1) % 10 == 0 or n <= 10:
            print(it + 1, {w: (rec[w]["call"].count("TRIAL-SPECIFIC"), rec[w]["call"].count("SLOW-STATE")) for w in WORLDS},
                  f"{time.time() - t0:.0f}s", flush=True)
    OUT.mkdir(exist_ok=True)
    path.write_text(json.dumps(dict(part=part, n=n, q=C["q"], nsub=nsub, rec=rec, behaviour_counts=beh,
                                    subjects=list(D), seconds=time.time() - t0)) + "\n")
    print("wrote", path.name, flush=True)


def merge():
    if (OUT / "killtest.json").exists():
        raise RuntimeError("out/killtest.json exists: refusing to overwrite")
    parts = [json.loads((OUT / f"killtest_part{p}.json").read_text()) for p in range(NPART)]
    C = json.loads((OUT / "killtest_calib.json").read_text())
    if any(p["q"] != C["q"] or p["behaviour_counts"] != parts[0]["behaviour_counts"] for p in parts) or sum(p["n"] for p in parts) != NSTUDY:
        raise RuntimeError("parts do not match the calibration, each other, or the study count")
    out = dict(nstudy=NSTUDY, q=C["q"], calibration=C, bounds=[A.LO_BOUND, A.HI_BOUND], gates_text=GATES,
               n_subjects_min=int(min(min(p["nsub"]) for p in parts)), n_subjects_median=float(np.median(sum((p["nsub"] for p in parts), []))),
               behaviour_counts=parts[0]["behaviour_counts"], subjects=parts[0]["subjects"], worlds={})
    for w in WORLDS:
        g = lambda k: sum((p["rec"][w][k] for p in parts), [])
        calls = g("call")
        out["worlds"][w] = dict(**{c: calls.count(c) / len(calls) for c in ("TRIAL-SPECIFIC", "SLOW-STATE", "INCONCLUSIVE")},
                                mean_D_w=float(np.mean(g("mean"))), sd_D_w_over_studies=float(np.std(g("mean"), ddof=1)),
                                mean_interval_se=float(np.mean(g("se"))), mean_D_match=float(np.mean(g("D_match"))),
                                mean_D_all=float(np.mean(g("D_all"))), mean_D_8=float(np.mean(g("D_8"))))
        print(w, {k: round(v, 4) for k, v in out["worlds"][w].items()})
    W = out["worlds"]
    out["gates"] = {"1 TRIAL-SPECIFIC world called TRIAL-SPECIFIC >= 0.80": [W["TRIAL-SPECIFIC"]["TRIAL-SPECIFIC"], bool(W["TRIAL-SPECIFIC"]["TRIAL-SPECIFIC"] >= 0.80)],
                    "2 SLOW-STATE world called SLOW-STATE >= 0.80": [W["SLOW-STATE"]["SLOW-STATE"], bool(W["SLOW-STATE"]["SLOW-STATE"] >= 0.80)],
                    "3 BOUND-0.042 world called TRIAL-SPECIFIC <= 0.07": [W["BOUND-0.042"]["TRIAL-SPECIFIC"], bool(W["BOUND-0.042"]["TRIAL-SPECIFIC"] <= 0.07)],
                    "4 BOUND-0.085 world called SLOW-STATE <= 0.07": [W["BOUND-0.085"]["SLOW-STATE"], bool(W["BOUND-0.085"]["SLOW-STATE"] <= 0.07)]}
    out["PASS"] = bool(all(v[1] for v in out["gates"].values()))
    for k, v in out["gates"].items():
        print("GATE", k, "->", v[0], "PASS" if v[1] else "FAIL")
    print("KILLTEST", "PASS" if out["PASS"] else "FAIL")
    (OUT / "killtest.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["calib"]:
        calib()
    elif a == ["smoke"]:
        (OUT / "killtest_smoke.json").unlink(missing_ok=True); studies(9, 6, "killtest_smoke.json")
    elif len(a) == 2 and a[0] == "part" and a[1] in [str(p) for p in range(NPART)]:
        studies(int(a[1]), NSTUDY // NPART, f"killtest_part{a[1]}.json")
    elif a == ["merge"]:
        merge()
    else:
        raise SystemExit(__doc__)
