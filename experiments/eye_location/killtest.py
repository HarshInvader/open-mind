"""Round 22 #1 kill test (label-free; DRAFT, not sealed). Design: DESIGN.md section 6.

    python -I killtest.py smoke    # 6 runs, timing and effect sizes -> out/killtest_smoke.json
    python -I killtest.py          # full, once -> out/killtest.json (refuses to overwrite)

No trial is ever paired with an answer. Pseudo-seen labels are drawn at each subject's real hit rate (behaviour
totals from ../ds006171_r/killtest.py `counts`), then the whole measurement pipeline of run.py runs: stratified CV,
EOG regression, the equal-cell common decoder, the look split, group ratios, calls. The look flags are the REAL
detector output on the real HEOG in every world.

Worlds (F = look-free pseudo-seen trials, K = pseudo-seen trials with a look; "thin" = the window's features, EEG and
EOG together, of a random THIN share of F are permuted among themselves whatever their side, so F keeps 1 - THIN of
its side code with real noise; "give back" = +-(C/2) g T added to right/left K trials, T the leave-one-subject-out
group right-minus-left pattern, g = THIN |F| / |K| (capped at GCAP), C one constant per window found by bisection so
that the world's all-trial AUC equals the untouched data's):
  NEURAL   random labels, data untouched. Truth: R_late = 1.                                   gate NEURAL >= 0.80
  GAZE     random labels; late window thinned on F and given back to K. Truth: R_late about 1/3, early untouched.
                                                                                               gate GAZE-BORNE >= 0.80, NEURAL <= 0.05
  HIDDEN   the GAZE world, but HIDE of the looks are hidden from the measurement (flag cleared), so trials carrying
           the planted gaze-borne code sit in the look-free set.                               gate NEURAL <= 0.05
  WEAK     random labels; early AND late thinned on F and given back to K: look-free seen trials are just weaker
           trials (the label-linked amplitude confound). Truth: not gaze-specific.             gate GAZE-BORNE <= 0.05
  AMP      data untouched; labels follow contrast, late posterior amplitude and the look flag (never side): seen
           trials are larger, higher in contrast and richer in looks. Truth: R_late = 1.       gate GAZE-BORNE <= 0.05
  LAPSE    data untouched; labels come in runs along the session (smoothed noise) and follow the look flag, so
           look-free pseudo-seen trials gather in particular stretches. Truth: R_late = 1.     gate GAZE-BORNE <= 0.05
REVERSED (the opposite-sign call) must stay <= 0.05 in every world.
"""
import json, sys, time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as R

LL = R.LL
NRUN, SEED, NCAL = 1000, 20261213, 6
THIN, HIDE, GCAP = 2 / 3, 0.30, 6.0
W_CON, W_AMP, W_LOOK, LAPSE_K = 0.2, 0.3, 0.3, 11
WORLDS = ("NEURAL", "GAZE", "HIDDEN", "WEAK", "AMP", "LAPSE")
CALLS = ("NEURAL", "GAZE-BORNE", "WEAKER-TRIALS", "REVERSED", "INCONCLUSIVE")
OUT = HERE / "out"


def zs(x):
    return (x - x.mean()) / (x.std() + 1e-12)


def labels(d, hit, rng, drive=None):
    """Pseudo-seen at the subject's hit rate: random, or the top share of drive + noise (drive never uses side)."""
    n1 = int(round(d["n"] * hit))
    aw = np.zeros(d["n"], int)
    if drive is None:
        aw[rng.choice(d["n"], n1, replace=False)] = 1
    else:
        aw[np.argsort(-(drive + np.sqrt(max(1 - np.var(drive), 0.05)) * rng.standard_normal(d["n"])))[:n1]] = 1
    return aw


def lapse_drive(d, rng):
    w = np.convolve(rng.standard_normal(d["n"] + LAPSE_K - 1), np.ones(LAPSE_K) / np.sqrt(LAPSE_K), "valid")
    return 0.6 * zs(w) + W_LOOK * zs(d["look"].astype(float))


def plant(d, aw, C, rng, both):
    """GAZE (both=False) or WEAK (both=True) features: returns FE, EE, FL, EL."""
    F = np.where((aw == 1) & ~d["look"])[0]; K = np.where((aw == 1) & d["look"])[0]
    src = rng.permutation(F)[:int(round(THIN * len(F)))]
    dst = rng.permutation(src)
    g = min(THIN * len(F) / max(len(K), 1), GCAP)
    out = {}
    for w, c in (("E", C["E"]), ("L", C["L"])):
        Fw, Ew = d["F" + w], d["E" + w]
        if w == "L" or both:
            Fw, Ew = Fw.copy(), Ew.copy()
            Fw[src], Ew[src] = d["F" + w][dst], d["E" + w][dst]
            Fw[K] += (d["y"][K, None] - 0.5) * c * g * d["T" + w][None, :]
        out["F" + w], out["E" + w] = Fw, Ew
    return out["FE"], out["EE"], out["FL"], out["EL"]


def alltrial(D, hit, C, w, seed):
    """Group-mean all-trial AUC of window w (pooled decoder, label-free) with the plant at constant C; C=None: untouched."""
    rng = np.random.default_rng(seed)
    a = []
    for s, d in D.items():
        for _ in range(NCAL):
            aw = labels(d, hit[s], rng)
            fold = rng.permutation(d["n"]) % R.KFOLD
            if C is None:
                Fw, Ew = d["F" + w], d["E" + w]
            else:
                FE, EE, FL, EL = plant(d, aw, {"E": C, "L": C}, rng, both=True)
                Fw, Ew = (FE, EE) if w == "E" else (FL, EL)
            a.append(LL.pooled_auc(Fw, Ew, d["y"], fold))
    return float(np.mean(a))


def calibrate(D, hit, w):
    target = alltrial(D, hit, None, w, SEED + 1)
    lo, hi = 0.0, 16.0
    if alltrial(D, hit, hi, w, SEED + 1) <= target:
        raise RuntimeError("calibration: the largest plant does not restore the all-trial AUC")
    for _ in range(10):
        C = (lo + hi) / 2
        lo, hi = (C, hi) if alltrial(D, hit, C, w, SEED + 1) < target else (lo, C)
    C = (lo + hi) / 2
    return C, target, alltrial(D, hit, C, w, SEED + 2)        # last value: fresh draws, not the calibration draws


def main(smoke):
    dest = OUT / ("killtest_smoke.json" if smoke else "killtest.json")
    if dest.exists() and not smoke:
        raise RuntimeError("out/killtest.json exists: the full kill test runs once")
    if R.RESULT.exists():
        raise RuntimeError("result.json exists: the kill test belongs before the run")
    rng = np.random.default_rng(SEED)
    nrun = 6 if smoke else NRUN
    D, hit = {}, {}
    for s in R.subjects():
        d = R.load(s, read_answers=False)
        if d.get("ans") is not None:
            raise RuntimeError("kill test must not load answers")
        if "y" in d:
            h, m, _, _ = LL.RK.counts(s)
            D[s], hit[s] = d, h / (h + m)
            d["amp"] = W_CON * zs(np.log(d["con"])) + W_AMP * zs(d["FL"].mean(1)) + W_LOOK * zs(d["look"].astype(float))
    for w in "EL":
        dif = {s: d["F" + w][d["y"] == 1].mean(0) - d["F" + w][d["y"] == 0].mean(0) for s, d in D.items()}
        for s, d in D.items():
            d["T" + w] = np.mean([v for k, v in dif.items() if k != s], axis=0)
    print(f"{len(D)} subjects; mean hit rate {np.mean(list(hit.values())):.3f}; mean look rate {np.mean([d['look'].mean() for d in D.values()]):.3f}", flush=True)
    C, cal = {}, {}
    for w in "EL":
        C[w], tgt, got = calibrate(D, hit, w)
        cal[w] = dict(C=C[w], alltrial_target=tgt, alltrial_planted_fresh=got)
    print("calibration", cal, flush=True)
    calls = {w: [] for w in WORLDS}
    eff = {w: dict(R_late=[], R_early=[], interaction=[], free_n=[], look_rate_seen=[]) for w in WORLDS}
    nsub, t0 = {w: [] for w in WORLDS}, time.time()
    for it in range(nrun):
        E, L = {w: [] for w in WORLDS}, {w: [] for w in WORLDS}
        for s, d in D.items():
            y, look = d["y"], d["look"]
            aw = labels(d, hit[s], rng)
            P = R.plan(y, aw, look, rng)
            if P["ok"]:
                sE = R.scores(d["FE"], d["EE"], y, aw, P)
                aE = R.aucs(sE, y, aw, look)
                E["NEURAL"].append(aE); L["NEURAL"].append(R.aucs(R.scores(d["FL"], d["EL"], y, aw, P), y, aw, look))
                _, _, FL, EL = plant(d, aw, C, rng, both=False)
                sL = R.scores(FL, EL, y, aw, P)
                E["GAZE"].append(aE); L["GAZE"].append(R.aucs(sL, y, aw, look))
                hid = look & ~((rng.random(d["n"]) < HIDE) & look)       # the detector misses HIDE of the looks
                if R.plan(y, aw, hid, np.random.default_rng(0))["ok"]:
                    E["HIDDEN"].append(R.aucs(sE, y, aw, hid)); L["HIDDEN"].append(R.aucs(sL, y, aw, hid))
                FE, EE, FL, EL = plant(d, aw, C, rng, both=True)
                E["WEAK"].append(R.aucs(R.scores(FE, EE, y, aw, P), y, aw, look)); L["WEAK"].append(R.aucs(R.scores(FL, EL, y, aw, P), y, aw, look))
                eff["NEURAL"]["free_n"].append(int(((aw == 1) & ~look).sum())); eff["NEURAL"]["look_rate_seen"].append(float(look[aw == 1].mean()))
            for w, drive in (("AMP", d["amp"]), ("LAPSE", lapse_drive(d, rng))):
                aw = labels(d, hit[s], rng, drive)
                P = R.plan(y, aw, look, rng)
                if P["ok"]:
                    E[w].append(R.aucs(R.scores(d["FE"], d["EE"], y, aw, P), y, aw, look))
                    L[w].append(R.aucs(R.scores(d["FL"], d["EL"], y, aw, P), y, aw, look))
                    eff[w]["free_n"].append(int(((aw == 1) & ~look).sum())); eff[w]["look_rate_seen"].append(float(look[aw == 1].mean()))
        for w in WORLDS:
            c, st = R.decide(E[w], L[w], rng)
            calls[w].append(c); nsub[w].append(len(L[w]))
            for k in ("R_late", "R_early", "interaction"):
                eff[w][k].append(st[k]["est"] if k in st else np.nan)
        if smoke or (it + 1) % 10 == 0:
            print(it + 1, {w: (calls[w].count("NEURAL"), calls[w].count("GAZE-BORNE")) for w in WORLDS}, f"{time.time() - t0:.0f}s", flush=True)
    out = dict(nrun=nrun, thin=THIN, hide=HIDE, calibration=cal, seconds=time.time() - t0, worlds={})
    for w in WORLDS:
        out["worlds"][w] = dict(**{c: calls[w].count(c) / nrun for c in CALLS}, n_subjects_min=int(min(nsub[w])),
                                mean={k: float(np.nanmean(v)) for k, v in eff[w].items() if len(v)},
                                sd_over_runs={k: float(np.nanstd(eff[w][k], ddof=1)) for k in ("R_late", "R_early", "interaction")})
        print(w, out["worlds"][w], flush=True)
    W = out["worlds"]
    out["gates"] = dict(neural_detection=W["NEURAL"]["NEURAL"], neural_false_gaze=W["NEURAL"]["GAZE-BORNE"],
                        gaze_detection=W["GAZE"]["GAZE-BORNE"], gaze_false_neural=W["GAZE"]["NEURAL"],
                        hidden_false_neural=W["HIDDEN"]["NEURAL"], weak_false_gaze=W["WEAK"]["GAZE-BORNE"],
                        amp_false_gaze=W["AMP"]["GAZE-BORNE"], lapse_false_gaze=W["LAPSE"]["GAZE-BORNE"],
                        worst_reversed=max(W[w]["REVERSED"] for w in WORLDS))
    G = out["gates"]
    out["PASS"] = bool(G["neural_detection"] >= 0.80 and G["neural_false_gaze"] <= 0.05 and G["gaze_detection"] >= 0.80
                       and G["gaze_false_neural"] <= 0.05 and G["hidden_false_neural"] <= 0.05 and G["weak_false_gaze"] <= 0.05
                       and G["amp_false_gaze"] <= 0.05 and G["lapse_false_gaze"] <= 0.05 and G["worst_reversed"] <= 0.05)
    print("KILLTEST", "PASS" if out["PASS"] else "FAIL", G)
    OUT.mkdir(exist_ok=True)
    json.dump(out, open(dest, "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1:] == ["smoke"])
