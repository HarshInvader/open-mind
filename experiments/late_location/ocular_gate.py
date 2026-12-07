"""Round 21 #1 (late location code only when seen?): label-free OCULAR GATE. DRAFT, not sealed.

    python -I ocular_gate.py      # -> out/ocular_gate.json

Uses Gabor side (11/12 left, 21/22 right): a stimulus property, never seen/unseen (124/125 are not read).
Data: ../tg_jitter_audit/out/prep_eog/sub-*.npz (label-blind re-epoching with VEOG/HEOG waveforms), kept Gabor trials.
Subjects with < 100 kept Gabor trials are skipped.
Per subject, left-vs-right AUC (shrinkage LDA, 5-fold stratified CV, features = per-bin means of 62.5 ms bins):
  heog_only     HEOG (and VEOG) waveform only, late window 300-600 ms
  post_raw      37 posterior channels (most negative x in electrodes.tsv), late window
  post_regr     same, after regressing HEOG and VEOG (per time point, fitted within each training fold) out of every channel
  post_early    posterior, 100-250 ms (reference)
Group: mean AUC, bootstrap 95% CI (10,000), one-sided sign-flip p vs 0.5.
GATE (fixed before running): PASS if post_regr late CI lower bound > 0.5. Reported, not gating: heog_only and the
drop post_raw - post_regr. If FAIL: round 21 #1 stops here and the next item is round 21 #2.
"""
import csv, json, sys
from pathlib import Path

import numpy as np
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis as LDA
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SRC = ROOT / "experiments" / "tg_jitter_audit" / "out" / "prep_eog"
RAW = ROOT / "datasets" / "local" / "r19_ds006171" / "files"
GAB = {11: 0, 12: 0, 21: 1, 22: 1}
LATE, EARLY, BIN = (0.300, 0.600), (0.100, 0.250), 0.0625
MIN_TRIALS, NBOOT, NPERM, SEED = 100, 10000, 10000, 20261208


def bins(x, t, win):
    edges = np.arange(win[0], win[1] + 1e-9, BIN)
    return np.stack([x[..., (t >= a) & (t < b)].mean(-1) for a, b in zip(edges[:-1], edges[1:])], -1)


def posterior(sub, ch):
    """The 37 channels furthest back (most negative x; electrodes.tsv x points to the nose), matching the size of
    Fable's posterior anchor set."""
    xs = {r["name"]: float(r["x"]) for r in (r for r in csv.DictReader(open(RAW / sub / "eeg" / f"{sub}_electrodes.tsv"), delimiter="\t")) if r["x"] not in ("n/a", "")}
    return np.sort(np.argsort(np.array([xs.get(c, np.inf) for c in ch]))[:37])


def cv_auc(F, y, regress=None):
    """F: (n, features); regress: (n, k) nuisance regressors removed within training folds (from both splits)."""
    sk = StratifiedKFold(5, shuffle=True, random_state=0)
    s = np.zeros(len(y))
    for tr, te in sk.split(F, y):
        Ftr, Fte = F[tr], F[te]
        if regress is not None:
            Rtr = np.c_[np.ones(len(tr)), regress[tr]]; Rte = np.c_[np.ones(len(te)), regress[te]]
            B = np.linalg.lstsq(Rtr, Ftr, rcond=None)[0]
            Ftr, Fte = Ftr - Rtr @ B, Fte - Rte @ B
        m, sd = Ftr.mean(0), Ftr.std(0) + 1e-9
        s[te] = LDA(solver="lsqr", shrinkage="auto").fit((Ftr - m) / sd, y[tr]).decision_function((Fte - m) / sd)
    return float(roc_auc_score(y, s))


def group(x, rng):
    x = np.asarray(x) - 0.5
    sf = rng.choice([-1, 1], (NPERM, len(x)))
    p = (1 + int(((sf * x).mean(1) >= x.mean()).sum())) / (1 + NPERM)
    ci = np.percentile(x[rng.integers(0, len(x), (NBOOT, len(x)))].mean(1), [2.5, 97.5]) + 0.5
    return dict(mean=float(x.mean() + 0.5), ci95=[float(ci[0]), float(ci[1])], p=p, n=len(x))


def main():
    rng = np.random.default_rng(SEED)
    per = {k: {} for k in ("heog_only", "post_raw", "post_regr", "post_early")}
    for f in sorted(SRC.glob("sub-*.npz")):
        z = np.load(f)
        k = z["keep"] & np.isin(z["code"], list(GAB))
        if k.sum() < MIN_TRIALS:
            continue
        y = np.array([GAB[c] for c in z["code"][k]]); t = z["times"]
        X = z["X"][k]; eog = np.stack([z["heog"][k], z["veog"][k]], 1)
        post = posterior(f.stem, list(z["ch"]))
        Xl = bins(X[:, post], t, LATE); El = bins(eog, t, LATE)
        per["heog_only"][f.stem] = cv_auc(El.reshape(len(y), -1), y)
        per["post_raw"][f.stem] = cv_auc(Xl.reshape(len(y), -1), y)
        per["post_regr"][f.stem] = cv_auc(Xl.reshape(len(y), -1), y, regress=El.reshape(len(y), -1))
        per["post_early"][f.stem] = cv_auc(bins(X[:, post], t, EARLY).reshape(len(y), -1), y)
        print(f.stem, {kk: round(v[f.stem], 3) for kk, v in per.items()}, flush=True)
    out = {k: group(list(v.values()), rng) for k, v in per.items()}
    out["drop_raw_minus_regr"] = group(np.array(list(per["post_raw"].values())) - np.array(list(per["post_regr"].values())) + 0.5, rng)
    out["GATE"] = "PASS" if out["post_regr"]["ci95"][0] > 0.5 else "FAIL"
    out["per_subject"] = per
    (HERE / "out").mkdir(exist_ok=True)
    json.dump(out, open(HERE / "out" / "ocular_gate.json", "w"), indent=1)
    print({k: v for k, v in out.items() if k != "per_subject"})


if __name__ == "__main__":
    main()
