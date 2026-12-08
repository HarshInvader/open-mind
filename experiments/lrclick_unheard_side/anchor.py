"""Round 25 #4: the label-free anchor that decides whether the study exists. DESIGN.md section 5, fixed before this ran.

    nice -n 20 .venv/bin/python -I experiments/lrclick_unheard_side/anchor.py     # -> out/anchor.json, out/anchor.log

Reads: prep/sub-NN.npz (side codes only) and, per subject, ONE number about the ratings: the count of click trials
rated "not heard" (`unheard_count`). No rating is joined to an EEG trial; no heard/unheard contrast is computed.
One process. Refuses to overwrite out/anchor.json.
"""
import csv, json, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "datasets" / "local" / "r25_lrclick"
PREP = DATA / "prep"
OUT = HERE / "out"

AUTHORS_EXCLUDED = (5, 10)                         # analysis.py: cfg['fps'] = setdiff(1..28, [5, 10])
WIN, EARLY, LATE, BIN = (0.100, 0.600), (0.100, 0.225), (0.300, 0.550), 0.0625
KFOLD, NREP, SEED = 5, 2, 20261208
MIN_UNHEARD, MIN_SUBJ, NDRAW = 30, 24, 2000
AUC_MIN, SE_MAX = 0.575, 0.008


# ------------------------------------------------------------------ measurement (lw_dir, auc: late_location/run.py)
def bins(x, t, win):
    edges = np.arange(win[0], win[1] + 1e-9, BIN)
    return np.stack([x[..., (t >= a - 1e-9) & (t < b - 1e-9)].mean(-1) for a, b in zip(edges[:-1], edges[1:])], -1)


def lw_dir(Xc, dmu):
    """Shrinkage-LDA direction: Ledoit-Wolf covariance of the (already centred) rows of Xc, applied to dmu."""
    n, p = Xc.shape
    S = Xc.T @ Xc / n
    tr, ss = np.trace(S), (S ** 2).sum()
    mu = tr / p
    delta = (ss - 2 * mu * tr + p * mu * mu) / p
    beta = min(max((((Xc ** 2).sum(1) ** 2).sum() / n - ss) / (n * p), 0.0), delta)
    sh = beta / delta if delta > 0 else 1.0
    S *= 1 - sh
    S[np.diag_indices(p)] += sh * mu
    return np.linalg.solve(S, dmu)


def auc(pos, neg):
    """P(score of a right trial > score of a left trial), ties 0.5."""
    d = pos[:, None] - neg[None, :]
    return ((d > 0).sum() + 0.5 * (d == 0).sum()) / d.size


def side_folds(y, rng):
    """NREP x n fold labels, stratified by side."""
    folds = np.zeros((NREP, len(y)), int)
    for r in range(NREP):
        for c in (0, 1):
            i = rng.permutation(np.where(y == c)[0])
            folds[r, i] = np.arange(len(i)) % KFOLD
    return folds


def oof_scores(F, y, fold):
    """Out-of-fold decoder scores: per fold, z-score on the training trials, shrinkage LDA on the two sides."""
    sc = np.zeros(len(y))
    F = F.astype(float)
    for f in range(KFOLD):
        te = fold == f; tr = ~te
        m, sd = F[tr].mean(0), F[tr].std(0) + 1e-9
        Ftr, Fte = (F[tr] - m) / sd, (F[te] - m) / sd
        ytr = y[tr]; mu = np.stack([Ftr[ytr == c].mean(0) for c in (0, 1)])
        sc[te] = Fte @ lw_dir(Ftr - mu[ytr], mu[1] - mu[0])
    return sc


def cv_auc(F, y, folds):
    S = [oof_scores(F, y, folds[r]) for r in range(NREP)]
    return float(np.mean([auc(s[y == 1], s[y == 0]) for s in S])), S


# ------------------------------------------------------------------ data
def load(s):
    z = np.load(PREP / f"sub-{s:02d}.npz")
    d = dict(sub=s, ok=bool(z["ok"]), why=str(z["why"]))
    k = z["keep"] & (z["side"] < 2)
    d["n"] = int(k.sum())
    if not d["ok"]:
        return d
    X, t, ch = z["X"][k], z["times"], list(z["ch"])
    n = len(X)
    h = (X[:, ch.index("F7")] - X[:, ch.index("F8")])[:, None]
    d.update(y=z["side"][k].astype(int), F=bins(X, t, WIN).reshape(n, -1), FE=bins(X, t, EARLY).reshape(n, -1),
             FL=bins(X, t, LATE).reshape(n, -1), H=bins(h, t, WIN).reshape(n, -1))
    return d


def unheard_count(s):
    """The ONE number read about the ratings: how many click trials were rated "not heard" (event values 3, 4, 7, 8).
    Returns the count only; no trial index, no side, no accuracy."""
    f = DATA / "bids" / f"sub-{s:02d}" / "eeg" / f"sub-{s:02d}_task-LRClick_events.tsv"
    with open(f, encoding="utf-8-sig", newline="") as fh:
        return sum(int(r["value"]) in (3, 4, 7, 8) for r in csv.DictReader(fh, delimiter="\t"))


# ------------------------------------------------------------------ projected SE
def thin_q(target, abar):
    return 0.5 * (1 - (target - 0.5) / (abar - 0.5))


def pseudo_auc(sc, y, n_u, q, rng):
    """AUC on a pseudo-unheard set: n_u trials at random, each side flipped with probability q."""
    while True:
        i = rng.choice(len(y), n_u, replace=False)
        yy = y[i] ^ (rng.random(n_u) < q)
        if 0 < yy.sum() < n_u:
            return auc(sc[i][yy == 1], sc[i][yy == 0])


def projected_se(scores, ys, n_us, q, rng, ndraw=NDRAW):
    se = np.zeros(ndraw)
    means = np.zeros(ndraw)
    for d in range(ndraw):
        a = np.array([pseudo_auc(sc, y, n, q, rng) for sc, y, n in zip(scores, ys, n_us)])
        se[d], means[d] = a.std(ddof=1) / np.sqrt(len(a)), a.mean()
    return float(se.mean()), float(means.mean()), float(means.std(ddof=1))


def main():
    OUT.mkdir(exist_ok=True)
    if (OUT / "anchor.json").exists():
        raise SystemExit("out/anchor.json exists: the anchor is run once")
    log = open(OUT / "anchor.log", "w")

    def say(*a):
        line = " ".join(str(x) for x in a)
        print(line, flush=True); log.write(line + "\n"); log.flush()

    rng = np.random.default_rng(SEED)
    per, excl = {}, {}
    for s in range(1, 29):
        d = load(s)
        if not d["ok"]:
            excl[s] = d["why"]
            say(f"sub-{s:02d}: excluded by prep: {d['why']}")
            continue
        folds = side_folds(d["y"], rng)
        a, S = cv_auc(d["F"], d["y"], folds)
        r = dict(n_click_kept=d["n"], auc=a, auc_early=cv_auc(d["FE"], d["y"], folds)[0],
                 auc_late=cv_auc(d["FL"], d["y"], folds)[0], auc_f7f8=cv_auc(d["H"], d["y"], folds)[0],
                 authors_sample=s not in AUTHORS_EXCLUDED)
        per[s] = (r, S[0], d["y"])
        say(f"sub-{s:02d}: click trials {d['n']}; side AUC 100-600 ms {a:.4f}; early {r['auc_early']:.4f}; late {r['auc_late']:.4f}; "
            f"F7-F8 only {r['auc_f7f8']:.4f}" + ("" if r["authors_sample"] else "  [not in the authors' 26]"))

    A = [s for s in per if per[s][0]["authors_sample"]]
    mean = lambda k, S: float(np.mean([per[s][0][k] for s in S]))
    sem = lambda k, S: float(np.std([per[s][0][k] for s in S], ddof=1) / np.sqrt(len(S)))
    auc_all = mean("auc", A)
    say(f"\nANCHOR 1  all-trial side AUC, 100-600 ms, {len(A)} subjects (authors' sample): {auc_all:.4f} "
        f"(SE over subjects {sem('auc', A):.4f}); threshold >= {AUC_MIN}")
    say(f"descriptions: early 100-225 ms {mean('auc_early', A):.4f}; late 300-550 ms {mean('auc_late', A):.4f}; "
        f"F7-F8 only {mean('auc_f7f8', A):.4f}; all {len(per)} prepared subjects {mean('auc', list(per)):.4f}")

    # ---- projected SE: the per-subject count of unheard click trials is read here and nowhere else
    counts = {s: unheard_count(s) for s in A}
    n_u = {s: int(round(counts[s] * per[s][0]["n_click_kept"] / 720)) for s in A}
    U = [s for s in A if n_u[s] >= MIN_UNHEARD]
    say(f"\nunheard click-trial counts (of 720), authors' sample: {[counts[s] for s in A]}")
    say(f"subjects entering the unheard measure (projected kept unheard >= {MIN_UNHEARD}): {len(U)} of {len(A)}; "
        f"dropped {[s for s in A if s not in U]}")
    out = dict(design="DESIGN.md section 5", seed=SEED, thresholds=dict(auc_min=AUC_MIN, se_max=SE_MAX),
               n_subjects=len(A), excluded_by_prep=excl, all_trial_auc=auc_all, all_trial_auc_se=sem("auc", A),
               descriptions=dict(early=mean("auc_early", A), late=mean("auc_late", A), f7f8_only=mean("auc_f7f8", A),
                                 all_prepared=mean("auc", list(per)), n_all_prepared=len(per)),
               unheard_counts={f"sub-{s:02d}": counts[s] for s in A}, n_unheard_subjects=len(U),
               per_subject={f"sub-{s:02d}": per[s][0] for s in per})
    se = None
    if len(U) < MIN_SUBJ:
        say(f"fewer than {MIN_SUBJ} subjects enter: SE not estimable")
    else:
        abar = float(np.mean([per[s][0]["auc"] for s in U]))
        sc, ys, ns = [per[s][1] for s in U], [per[s][2] for s in U], [n_u[s] for s in U]
        worlds = {}
        for name, target in (("0.50", 0.50), ("0.53", 0.53)):
            if abar <= target:
                say(f"world {name}: cannot be made (mean all-trial AUC of entering subjects {abar:.4f} <= {target})")
                continue
            q = thin_q(target, abar)
            w = projected_se(sc, ys, ns, q, rng)
            worlds[name] = dict(q=q, se=w[0], mean_auc=w[1], sd_of_group_mean=w[2])
            say(f"world {name}: flip probability {q:.4f}; mean pseudo-unheard AUC {w[1]:.4f}; projected SE {w[0]:.5f} "
                f"(SD of the group mean over draws {w[2]:.5f})")
        hm = float(np.sqrt(sum((n + 1) / (12 * (n / 2) ** 2) for n in ns)) / len(ns))
        out.update(worlds=worlds, hanley_mcneil_se_at_0_5=hm, mean_auc_entering=abar,
                   n_unheard_kept_projected={f"sub-{s:02d}": n_u[s] for s in U})
        say(f"description: Hanley-McNeil SE at 0.5 from the same counts {hm:.5f}")
        if len(worlds) == 2:
            se = max(w["se"] for w in worlds.values())
            say(f"\nANCHOR 2  projected SE of the unheard-only AUC (larger world): {se:.5f}; threshold <= {SE_MAX}")
    ok1, ok2 = auc_all >= AUC_MIN, se is not None and se <= SE_MAX
    out.update(projected_se=se, auc_pass=bool(ok1), se_pass=bool(ok2), anchor="PASS" if ok1 and ok2 else "FAIL")
    say(f"\nall-trial AUC {'PASS' if ok1 else 'FAIL'}; SE {'PASS' if ok2 else 'FAIL'}; ANCHOR: {out['anchor']}")
    (OUT / "anchor.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    if sys.argv[1:]:
        raise SystemExit(__doc__)
    main()
