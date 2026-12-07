"""Round 23 #3 kill test (label-free). Design: DESIGN.md section 6.

    python -I killtest.py calib      # label-free world calibration -> out/killtest_calib.json (not the gated run)
    python -I killtest.py smoke      # 6 studies, timing and plumbing only -> out/killtest_smoke.json
    python -I killtest.py part 0     # 500 studies -> out/killtest_part0.json   (parts 0 and 1 run side by side)
    python -I killtest.py part 1
    python -I killtest.py merge      # 1,000 studies -> out/killtest.json with the four gates (refuses to overwrite)

No trial is ever paired with an answer: the only behaviour read is each subject's hit and miss TOTALS
(../ds006171_r/killtest.py `counts`). The measurement, eligibility, interval and call are run.py's, unchanged.

Pseudo-seen sets (the same in every world): score = B_CON z(ln contrast) + logistic noise; the top (real hit count)
trials are pseudo-seen. No slow state is planted (round 23 #2 returned TRIAL-SPECIFIC). Independent of the EEG.
Worlds (same pseudo-seen sets, folds, matchings and thinning draws in all five); (q1, q2) = thinning in the
100-162 ms and the 162-225 ms window:
  NULL (reported)   (0, 0)       data untouched.
  PROPORTIONAL      (qp, qp)     both windows thinned on pseudo-unseen trials, same trials, same q.
  LATER-ONLY        (0, qp)      only the second window thinned.
  BOUND-0.03        (qa, qp)     first window thinned so that mean D1 = 0.03; second window as PROPORTIONAL.
  BOUND-0.065       (qb, qp)     first window thinned so that mean D1 = 0.065; second window as PROPORTIONAL.
Thinning and give-back are round 23 #2's, applied to one window's columns: a pseudo-unseen trial is picked with
probability q; picked left and right trials swap that window's segment (posterior EEG and EOG bin together); the
code removed is given back to the pseudo-seen trials as +-(nswapped / n_seen) T, T = leave-one-subject-out group
mean right-minus-left pattern of that window. So the all-trial code is kept in expectation.
q per world is set in `calib` by interpolation on a grid, with shared random draws:
  qp: mean D1 = 0.098 (the spec's proportional prediction, 0.127 x 0.087 / 0.112); qa, qb: mean D1 = 0.03, 0.065.
"""
import json, sys, time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as F

A, R, OUT = F.A, F.R, F.OUT
NSTUDY, NPART, SEED = 1000, 2, 20261216
B_CON = 0.5
TARGET_D1 = 0.098
GRID = (0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.50, 0.60)
NCAL, SEED_CAL = 40, 20261217
WORLDS = ("NULL", "PROPORTIONAL", "LATER-ONLY", "BOUND-0.03", "BOUND-0.065")
QKEY = {"NULL": (None, None), "PROPORTIONAL": ("qp", "qp"), "LATER-ONLY": (None, "qp"),
        "BOUND-0.03": ("qa", "qp"), "BOUND-0.065": ("qb", "qp")}
COL = {"w1": 0, "w2": 1}                     # column offset of the window inside round 21 #1's FE / EE (bin index)
GATES = (f"{F.FIRST} >= 0.80 in PROPORTIONAL; {F.BOUNDED} >= 0.80 in LATER-ONLY; "
         f"{F.FIRST} <= 0.07 in BOUND-0.03; {F.BOUNDED} <= 0.07 in BOUND-0.065")


def setup():
    D, beh = {}, {}
    for s in R.subjects():
        h, m, _, _ = R.RK.counts(s)                          # behaviour totals only
        beh[s] = [int(h), int(m)]
        d = F.load(s, read_answers=False)
        if "y" in d:
            d["hit"] = h / (h + m)
            d["zc"] = (d["lnc"] - d["lnc"].mean()) / (d["lnc"].std() + 1e-12)
            D[s] = d
    for w in F.WINDOWS:
        dif = {s: d["F"][w][d["y"] == 1].mean(0) - d["F"][w][d["y"] == 0].mean(0) for s, d in D.items()}
        for s, d in D.items():
            d.setdefault("T", {})[w] = np.mean([v for k, v in dif.items() if k != s], axis=0)
    return D, beh


def draw(d, rng):
    """Pseudo-seen set and thinning uniforms for one subject in one study."""
    sc = B_CON * d["zc"] + rng.logistic(size=d["n"])
    aw = np.zeros(d["n"], int); aw[np.argsort(-sc)[:int(round(d["n"] * d["hit"]))]] = 1
    return aw, rng.random(d["n"]), int(rng.integers(1 << 31))


def world(d, w, aw, u, pseed, q):
    """One window's EEG and EOG features with the code thinned on pseudo-unseen trials (probability q)."""
    if q <= 0:
        return d["F"][w], d["E"][w]
    rng = np.random.default_rng(pseed)
    pick = (aw == 0) & (u < q)
    a, b = rng.permutation(np.where(pick & (d["y"] == 0))[0]), rng.permutation(np.where(pick & (d["y"] == 1))[0])
    m = min(len(a), len(b)); a, b = a[:m], b[:m]
    FE, EE = d["F"][w].copy(), d["E"][w].copy()
    FE[a], FE[b] = d["F"][w][b], d["F"][w][a]
    EE[a], EE[b] = d["E"][w][b], d["E"][w][a]
    on = aw == 1
    FE[on] += (d["y"][on, None] - 0.5) * (2.0 * 2 * m / on.sum()) * d["T"][w][None, :]
    return FE, EE


def one(d, w, aw, u, pseed, q, P):
    return A.measure(d, *world(d, w, aw, u, pseed, q), aw, P)


def lag1(aw):
    a = aw - aw.mean()
    return float((a[1:] * a[:-1]).sum() / (a ** 2).sum())


def calib():
    if (OUT / "killtest_calib.json").exists():
        raise RuntimeError("out/killtest_calib.json exists: refusing to overwrite")
    D, _ = setup()
    t0 = time.time()
    keys = ("D_w", "D_match", "alltrial", "se")
    curve = {w: {str(q): {k: [] for k in keys} for q in GRID} for w in F.WINDOWS}
    extra = dict(lag1=[], info=[], dlnc=[], nsub=[])
    for it in range(NCAL):
        rng = np.random.default_rng([SEED_CAL, it])
        acc = {w: {str(q): dict(D_w=[], D_match=[], alltrial=[]) for q in GRID} for w in F.WINDOWS}
        for s, d in D.items():
            aw, u, pseed = draw(d, rng)
            P, why = A.eligible_plan(d, aw, rng)
            if P is None:
                continue
            fold = rng.permutation(d["n"]) % R.KFOLD
            extra["lag1"].append(lag1(aw)); extra["dlnc"].append(float(d["lnc"][aw == 1].mean() - d["lnc"][aw == 0].mean()))
            for w in F.WINDOWS:
                for q in GRID:
                    FE, EE = world(d, w, aw, u, pseed, q)
                    m = A.measure(d, FE, EE, aw, P)
                    if w == "w1" and q == 0:
                        extra["info"].append(sum(m["info"]))
                    acc[w][str(q)]["D_w"].append(m["D_w"]); acc[w][str(q)]["D_match"].append(m["D_match"])
                    acc[w][str(q)]["alltrial"].append(R.pooled_auc(FE, EE, d["y"], fold))
        extra["nsub"].append(len(acc["w1"]["0.0"]["D_w"]))
        for w in F.WINDOWS:
            for q in GRID:
                c = acc[w][str(q)]
                for key in ("D_w", "D_match", "alltrial"):
                    curve[w][str(q)][key].append(float(np.mean(c[key])))
                curve[w][str(q)]["se"].append(A.group(c["D_w"])["se"])
        print(it + 1, f"{time.time() - t0:.0f}s", flush=True)
    mean = {w: {q: {key: float(np.mean(v)) for key, v in c.items()} for q, c in curve[w].items()} for w in F.WINDOWS}
    spread = {w: {q: float(np.std(c["D_w"], ddof=1)) for q, c in curve[w].items()} for w in F.WINDOWS}

    def solve(target):
        qs = np.array(GRID); ys = np.array([mean["w1"][str(q)]["D_w"] for q in qs])
        if not np.all(np.diff(ys) > 0):
            raise RuntimeError(f"D1 curve is not increasing: {ys}")
        if not ys[0] < target < ys[-1]:
            raise RuntimeError(f"world not buildable: D1 target {target} outside [{ys[0]:.4f}, {ys[-1]:.4f}]")
        return float(np.interp(target, ys, qs))

    q = dict(qp=solve(TARGET_D1), qa=solve(F.B_LO), qb=solve(F.B_HI))
    d2 = float(np.interp(q["qp"], GRID, [mean["w2"][str(x)]["D_w"] for x in GRID]))
    out = dict(q=q, predicted_D2_at_qp=d2, curve_mean=mean, sd_D_w_over_draws=spread, ncal=NCAL, b_con=B_CON, target_D1=TARGET_D1,
               pseudo_answer_lag1=float(np.mean(extra["lag1"])), pseudo_seen_minus_unseen_ln_contrast=float(np.mean(extra["dlnc"])),
               median_pair_information=float(np.median(extra["info"])), n_subjects_min=int(min(extra["nsub"])),
               n_subjects_median=float(np.median(extra["nsub"])), seconds=time.time() - t0)
    for w in F.WINDOWS:
        for qq in GRID:
            print(w, qq, {key: round(v, 4) for key, v in mean[w][str(qq)].items()}, "sd over draws", round(spread[w][str(qq)], 4))
    print("q:", {k: round(v, 4) for k, v in q.items()}, "; D2 at qp:", round(d2, 4))
    print(f"pseudo-answer lag-1 {out['pseudo_answer_lag1']:+.3f}; pseudo-seen minus pseudo-unseen ln contrast "
          f"{out['pseudo_seen_minus_unseen_ln_contrast']:+.3f}; median pair information {out['median_pair_information']:.1f}; "
          f"eligible subjects min {out['n_subjects_min']}, median {out['n_subjects_median']:.0f}")
    OUT.mkdir(exist_ok=True)
    (OUT / "killtest_calib.json").write_text(json.dumps(out, indent=1) + "\n")


def studies(part, n, name):
    path = OUT / name
    if path.exists():
        raise RuntimeError(f"{path.name} exists: refusing to overwrite")
    C = json.loads((OUT / "killtest_calib.json").read_text())
    qof = lambda k: 0.0 if k is None else C["q"][k]
    D, beh = setup()
    rec = {w: dict(call=[], D1=[], se1=[], D2=[], se2=[], D2_minus_D1=[], D1_match=[], D2_match=[]) for w in WORLDS}
    nsub, t0 = [], time.time()
    for it in range(n):
        rng = np.random.default_rng([SEED, part, it])
        per = {w: [] for w in WORLDS}
        for s, d in D.items():
            aw, u, pseed = draw(d, rng)
            P, why = A.eligible_plan(d, aw, rng)
            if P is None:
                continue
            cache = {}
            for w in WORLDS:
                pair = []
                for win, k in zip(F.WINDOWS, QKEY[w]):
                    if (win, k) not in cache:
                        cache[(win, k)] = one(d, win, aw, u, pseed, qof(k), P)
                    pair.append(cache[(win, k)])
                per[w].append(pair)
        nsub.append(len(per["NULL"]))
        for w in WORLDS:
            s1, s2 = A.group([p[0]["D_w"] for p in per[w]]), A.group([p[1]["D_w"] for p in per[w]])
            r = rec[w]
            r["call"].append(F.call(s1, s2)); r["D1"].append(s1["mean"]); r["se1"].append(s1["se"])
            r["D2"].append(s2["mean"]); r["se2"].append(s2["se"]); r["D2_minus_D1"].append(s2["mean"] - s1["mean"])
            r["D1_match"].append(float(np.mean([p[0]["D_match"] for p in per[w]])))
            r["D2_match"].append(float(np.mean([p[1]["D_match"] for p in per[w]])))
        if (it + 1) % 10 == 0 or n <= 10:
            print(it + 1, {w: (rec[w]["call"].count(F.FIRST), rec[w]["call"].count(F.BOUNDED)) for w in WORLDS},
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
    out = dict(nstudy=NSTUDY, q=C["q"], calibration=C, bounds=[F.B_LO, F.B_HI], gates_text=GATES,
               n_subjects_min=int(min(min(p["nsub"]) for p in parts)), n_subjects_median=float(np.median(sum((p["nsub"] for p in parts), []))),
               behaviour_counts=parts[0]["behaviour_counts"], subjects=parts[0]["subjects"], worlds={})
    for w in WORLDS:
        g = lambda k: sum((p["rec"][w][k] for p in parts), [])
        calls = g("call")
        out["worlds"][w] = dict(**{c: calls.count(c) / len(calls) for c in (F.FIRST, F.BOUNDED, F.NOCALL)},
                                mean_D1=float(np.mean(g("D1"))), sd_D1_over_studies=float(np.std(g("D1"), ddof=1)), mean_interval_se_D1=float(np.mean(g("se1"))),
                                mean_D2=float(np.mean(g("D2"))), sd_D2_over_studies=float(np.std(g("D2"), ddof=1)), mean_interval_se_D2=float(np.mean(g("se2"))),
                                mean_D2_minus_D1=float(np.mean(g("D2_minus_D1"))), sd_D2_minus_D1_over_studies=float(np.std(g("D2_minus_D1"), ddof=1)),
                                mean_D1_match=float(np.mean(g("D1_match"))), mean_D2_match=float(np.mean(g("D2_match"))))
        print(w, {k: round(v, 4) for k, v in out["worlds"][w].items()})
    W = out["worlds"]
    gate = lambda world, label, ge: [W[world][label], bool(W[world][label] >= 0.80 if ge else W[world][label] <= 0.07)]
    out["gates"] = {f"1 PROPORTIONAL world called {F.FIRST} >= 0.80": gate("PROPORTIONAL", F.FIRST, True),
                    f"2 LATER-ONLY world called {F.BOUNDED} >= 0.80": gate("LATER-ONLY", F.BOUNDED, True),
                    f"3 BOUND-0.03 world called {F.FIRST} <= 0.07": gate("BOUND-0.03", F.FIRST, False),
                    f"4 BOUND-0.065 world called {F.BOUNDED} <= 0.07": gate("BOUND-0.065", F.BOUNDED, False)}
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
