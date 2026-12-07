"""Round 21 #1: is the Gabor's location still coded late (300-600 ms) only when it is seen? DRAFT, not sealed.

    python -I run.py check    # label-free: verifies the trial-to-events join (code + contrast), prints counts and the
                              # all-trial side AUC per channel set, and runs the whole pipeline once on coin-flip
                              # pseudo-labels. Reads NO answer (124/125).
    python -I run.py manifest # label-free, before sealing: writes inputs_manifest.txt (sha256 of every input file)
    python -I run.py run      # sealed only: reads the answers -> out/result.json (refuses to overwrite one)

Everything follows DESIGN.md. killtest.py imports the pipeline from this file, so the kill test and the real run
measure with the same code. Seeds fixed. Writes only to out/.
"""
import csv, hashlib, importlib.util, json, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SRC = ROOT / "experiments" / "tg_jitter_audit" / "out" / "prep_eog"
RAW = ROOT / "datasets" / "local" / "r19_ds006171" / "files"
_sp = importlib.util.spec_from_file_location("van_kt", ROOT / "experiments" / "ds006171_van" / "killtest.py")
VK = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(VK)          # match(): 1:1, caliper 0.01 (log contrast)
_sp = importlib.util.spec_from_file_location("r_kt", ROOT / "experiments" / "ds006171_r" / "killtest.py")
RK = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(RK)          # counts(): behaviour totals (polarity check)

GAB = {11: 0, 12: 0, 21: 1, 22: 1}                 # 0 = left, 1 = right
STIM = (11, 12, 21, 22, 31, 32)
LATE, EARLY, BIN = (0.300, 0.600), (0.100, 0.250), 0.0625   # bins as in the ocular gate: 4 late (300-550), 2 early (100-225)
NPOST = 37
MIN_TRIALS, MIN_CELL, MIN_PAIRS_HEMI, MIN_SUBJ = 100, 15, 10, 24
KFOLD, NREP, NMATCH = 5, 2, 10
NPERM, NBOOT, SEED = 10000, 10000, 20261209
DELTA = 0.05                                       # equivalence bound on the late seen - unseen AUC difference (DESIGN §5)
FILES_SEALED = ["experiments/late_location/DESIGN.md", "experiments/late_location/run.py",
                "experiments/late_location/killtest.py", "experiments/late_location/ocular_gate.py",
                "experiments/ds006171_van/killtest.py", "experiments/ds006171_r/killtest.py",
                "experiments/tg_jitter_audit/prep_tg.py", "experiments/ds006171_van/prep.py",
                "experiments/late_location/inputs_manifest.txt"]
MANIFEST = HERE / "inputs_manifest.txt"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def input_files():
    """Every input the run reads that is not in FILES_SEALED: epochs, events and electrodes TSVs, evidence.py."""
    fs = [ROOT / "experiments" / "rules" / "evidence.py"]
    for f in sorted(SRC.glob("sub-*.npz")):
        fs += [f, RAW / f.stem / "eeg" / f"{f.stem}_task-nocue_events.tsv", RAW / f.stem / "eeg" / f"{f.stem}_electrodes.tsv"]
    return fs


def manifest_text():
    return "".join(f"{sha(f)}  {f.relative_to(ROOT).as_posix()}\n" for f in input_files())


# ------------------------------------------------------------------ data
def bins(x, t, win):
    edges = np.arange(win[0], win[1] + 1e-9, BIN)
    return np.stack([x[..., (t >= a) & (t < b)].mean(-1) for a, b in zip(edges[:-1], edges[1:])], -1)


def posterior(sub, ch):
    """The 37 channels furthest back (most negative x in electrodes.tsv); the set the ocular gate passed on."""
    xs = {r["name"]: float(r["x"]) for r in csv.DictReader(open(RAW / sub / "eeg" / f"{sub}_electrodes.tsv"), delimiter="\t")
          if r["x"] not in ("n/a", "")}
    return np.sort(np.argsort(np.array([xs.get(c, np.inf) for c in ch]))[:NPOST])


def join(sub, code, con, read_answers):
    """The npz holds every stimulus trial in file order, so trial i is the i-th stimulus row of events.tsv. Verified:
    same code sequence, and the same contrast wherever the npz has one. Only `trial_type`, `onset` and
    `gabor_contrast` are read (`subjective_r` / `objective_r` never). Answers (the next 124/125 before the next
    stimulus: 1 seen, 0 unseen, -1 none) only if read_answers."""
    rows = list(csv.DictReader(open(RAW / sub / "eeg" / f"{sub}_task-nocue_events.tsv"), delimiter="\t"))
    kinds = [int(r["trial_type"]) for r in rows]
    stim = [i for i, k in enumerate(kinds) if k in STIM]
    assert len(stim) == len(code) and all(kinds[i] == c for i, c in zip(stim, code)), (sub, "code sequence differs")
    for i, c in zip(stim, con):
        if np.isfinite(c):
            assert abs(float(rows[i]["gabor_contrast"]) - c) < 1e-6, (sub, i, "contrast differs")
    if not read_answers:
        return None
    ans = np.full(len(stim), -1)
    for n, i in enumerate(stim):
        for k in kinds[i + 1:]:
            if k in STIM:
                break
            if k in (124, 125):
                ans[n] = 1 if k == 124 else 0
                break
    return ans


def load(sub, read_answers=False, full=False):
    """Kept Gabor trials with a contrast. Features: per-bin means (62.5 ms) of the posterior channels (`FE`, `FL`),
    of HEOG and VEOG (`EE`, `EL`), and with full=True of all 128 channels (`AE`, `AL`)."""
    z = np.load(SRC / f"{sub}.npz")
    code, con = z["code"], z["contrast"]
    ans = join(sub, code, con, read_answers)
    k = z["keep"] & np.isin(code, list(GAB)) & np.isfinite(con)
    if read_answers:
        k &= ans >= 0
    n, t = int(k.sum()), z["times"]
    d = dict(sub=sub, n=n, n_kept_gabor=int((z["keep"] & np.isin(code, list(GAB))).sum()))
    if read_answers:                                  # totals over ALL Gabor trials, for the polarity assert in run()
        g = np.isin(code, list(GAB))
        d.update(n_seen_all=int((ans[g] == 1).sum()), n_unseen_all=int((ans[g] == 0).sum()))
    if d["n_kept_gabor"] < MIN_TRIALS:
        return d
    X = z["X"][k]; eog = np.stack([z["heog"][k], z["veog"][k]], 1)
    post = posterior(sub, list(z["ch"]))
    d.update(y=np.array([GAB[c] for c in code[k]]), con=con[k].astype(float),
             FE=bins(X[:, post], t, EARLY).reshape(n, -1), FL=bins(X[:, post], t, LATE).reshape(n, -1),
             EE=bins(eog, t, EARLY).reshape(n, -1), EL=bins(eog, t, LATE).reshape(n, -1),
             ans=ans[k] if read_answers else None)
    if full:
        d.update(AE=bins(X, t, EARLY).reshape(n, -1), AL=bins(X, t, LATE).reshape(n, -1))
    return d


def subjects():
    return sorted(f.stem for f in SRC.glob("sub-*.npz"))


# ------------------------------------------------------------------ measurement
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


def pooled_auc(F, E, y, fold):
    """Label-free all-trial side AUC: one decoder per fold from the two side classes, same EOG regression."""
    sc = np.zeros(len(y))
    for f in range(KFOLD):
        te = fold == f; tr = ~te
        Rtr = np.c_[np.ones(tr.sum()), E[tr]]; Rte = np.c_[np.ones(te.sum()), E[te]]
        B = np.linalg.lstsq(Rtr, F[tr], rcond=None)[0]
        Ftr, Fte = F[tr] - Rtr @ B, F[te] - Rte @ B
        m, sd = Ftr.mean(0), Ftr.std(0) + 1e-9
        Ftr, Fte = (Ftr - m) / sd, (Fte - m) / sd
        ytr = y[tr]; mu = np.stack([Ftr[ytr == c].mean(0) for c in (0, 1)])
        sc[te] = Fte @ lw_dir(Ftr - mu[ytr], mu[1] - mu[0])
    return auc(sc[y == 1], sc[y == 0])


def plan(y, aware, con, rng):
    """Everything random about one subject's measurement, drawn once and shared by all windows: CV folds stratified
    by side x awareness, and NMATCH contrast matchings (seen:unseen 1:1 within hemifield, caliper 0.01)."""
    cell = 2 * y + aware
    cnt = np.bincount(cell, minlength=4)
    if cnt.min() < MIN_CELL:
        return dict(ok=False, why=f"smallest side x awareness cell {int(cnt.min())} < {MIN_CELL}")
    folds = np.zeros((NREP, len(y)), int)
    for r in range(NREP):
        for c in range(4):
            i = rng.permutation(np.where(cell == c)[0])
            folds[r, i] = np.arange(len(i)) % KFOLD
    ms, npairs = [], []
    for _ in range(NMATCH):
        S, U, per = [], [], []
        for side in (0, 1):
            hh = np.where((aware == 1) & (y == side))[0]; mm = np.where((aware == 0) & (y == side))[0]
            pr = VK.match(con[hh], con[mm], rng)
            S.append(hh[[i for i, _ in pr]] if pr else hh[:0]); U.append(mm[[j for _, j in pr]] if pr else mm[:0])
            per.append(len(pr))
        ms.append((S, U)); npairs.append(per)
    med = np.median(np.array(npairs), axis=0)
    if med.min() < MIN_PAIRS_HEMI:
        return dict(ok=False, why=f"median matched pairs in a hemifield {med.min()} < {MIN_PAIRS_HEMI}")
    dln = float(np.mean([np.mean(np.log(con[np.r_[S[0], S[1]]]) - np.log(con[np.r_[U[0], U[1]]])) for S, U in ms]))
    return dict(ok=True, folds=folds, matches=ms, pairs=float(med.sum()), dlnc=dln,
                sub_seed=int(rng.integers(1 << 31)))


def window_auc(F, E, y, aware, P):
    """Left-vs-right AUC on contrast-matched seen and unseen test trials, for one window.
    common  one decoder per training fold from all four side x awareness cells with EQUAL weight: class means are
            the unweighted mean of the seen and unseen cell means, covariance is pooled within the four cells
            (so neither the hit rate nor the seen-unseen ERP difference shapes the decoder);
    within  one decoder per awareness class, trained on that class only, both classes cut to the same number of
            training trials per side; tested on held-out trials of its own class.
    E (HEOG, VEOG bins of the same window) is regressed out of every feature, fitted on the training fold; E=None skips."""
    rng = np.random.default_rng(P["sub_seed"])
    cell = 2 * y + aware
    out = dict(seen=[], unseen=[], w_seen=[], w_unseen=[])
    for r in range(NREP):
        sc, sw = np.zeros(len(y)), np.zeros(len(y))
        for f in range(KFOLD):
            te = P["folds"][r] == f; tr = ~te
            Ftr, Fte = F[tr], F[te]
            if E is not None:
                Rtr = np.c_[np.ones(tr.sum()), E[tr]]; Rte = np.c_[np.ones(te.sum()), E[te]]
                B = np.linalg.lstsq(Rtr, Ftr, rcond=None)[0]
                Ftr, Fte = Ftr - Rtr @ B, Fte - Rte @ B
            m, sd = Ftr.mean(0), Ftr.std(0) + 1e-9
            Ftr, Fte = (Ftr - m) / sd, (Fte - m) / sd
            ctr = cell[tr]
            mu = np.stack([Ftr[ctr == c].mean(0) for c in range(4)])
            sc[te] = Fte @ lw_dir(Ftr - mu[ctr], (mu[2] + mu[3]) / 2 - (mu[0] + mu[1]) / 2)
            nmin = int(np.bincount(ctr, minlength=4).min())
            for a in (0, 1):
                pick = np.r_[rng.permutation(np.where(ctr == a)[0])[:nmin], rng.permutation(np.where(ctr == 2 + a)[0])[:nmin]]
                Xa = Ftr[pick]; ml, mr = Xa[:nmin].mean(0), Xa[nmin:].mean(0)
                w = lw_dir(Xa - np.r_[np.tile(ml, (nmin, 1)), np.tile(mr, (nmin, 1))], mr - ml)
                k = aware[te] == a
                sw[np.where(te)[0][k]] = Fte[k] @ w
        for S, U in P["matches"]:
            out["seen"].append(auc(sc[S[1]], sc[S[0]])); out["unseen"].append(auc(sc[U[1]], sc[U[0]]))
            out["w_seen"].append(auc(sw[S[1]], sw[S[0]])); out["w_unseen"].append(auc(sw[U[1]], sw[U[0]]))
    return {k: float(np.mean(v)) for k, v in out.items()}


# ------------------------------------------------------------------ group statistics and calls
def group(x, rng):
    """Mean, one-sided sign-flip p (mean > 0), bootstrap 95% and 90% CI over subjects."""
    x = np.asarray(x, float)
    sf = rng.choice([-1, 1], (NPERM, len(x)))
    p = (1 + int(((sf * x).mean(1) >= x.mean()).sum())) / (1 + NPERM)
    q = np.percentile(x[rng.integers(0, len(x), (NBOOT, len(x)))].mean(1), [2.5, 5, 95, 97.5])
    return dict(mean=float(x.mean()), p=p, ci95=[float(q[0]), float(q[3])], ci90=[float(q[1]), float(q[2])], n=len(x))


def decide(early, late, rng, key=("seen", "unseen")):
    """early, late: lists (one per subject) of window_auc outputs. Calls as in DESIGN §5."""
    a, b = key
    g = lambda L, k: np.array([v[k] for v in L])
    d_late, d_early = g(late, a) - g(late, b), g(early, a) - g(early, b)
    st = dict(interaction=group(d_late - d_early, rng), d_late=group(d_late, rng), d_early=group(d_early, rng),
              seen_late=group(g(late, a) - 0.5, rng), unseen_late=group(g(late, b) - 0.5, rng),
              seen_early=group(g(early, a) - 0.5, rng), unseen_early=group(g(early, b) - 0.5, rng))
    if len(late) < MIN_SUBJ:
        return "INCONCLUSIVE", st
    sig = lambda s: s["p"] < 0.05 and s["ci95"][0] > 0
    if sig(st["interaction"]) and sig(st["d_late"]):
        return "SEEN-ONLY", st
    if -DELTA < st["d_late"]["ci90"][0] and st["d_late"]["ci90"][1] < DELTA and sig(st["unseen_late"]):
        return "PERSISTS", st
    return "INCONCLUSIVE", st


# ------------------------------------------------------------------ modes
def measure_all(D, labels, rng, full):
    """D: loaded subjects; labels: sub -> 0/1 awareness per kept trial. Returns per-subject results and exclusions."""
    res, excl = {}, {}
    for s, d in D.items():
        if "y" not in d:
            excl[s] = f"kept Gabor trials {d['n_kept_gabor']} < {MIN_TRIALS}"
            continue
        aw = labels[s]
        P = plan(d["y"], aw, d["con"], rng)
        if not P["ok"]:
            excl[s] = P["why"]
            continue
        r = dict(early=window_auc(d["FE"], d["EE"], d["y"], aw, P), late=window_auc(d["FL"], d["EL"], d["y"], aw, P),
                 heog_late=window_auc(d["EL"], None, d["y"], aw, P), pairs=P["pairs"], dlnc=P["dlnc"],
                 n_seen=int(aw.sum()), n_unseen=int((1 - aw).sum()))
        if full:
            r.update(all_early=window_auc(d["AE"], d["EE"], d["y"], aw, P), all_late=window_auc(d["AL"], d["EL"], d["y"], aw, P))
        res[s] = r
        print(s, "pairs", r["pairs"], {w: {k: round(v, 3) for k, v in r[w].items() if not k.startswith("w_")} for w in ("early", "late")}, flush=True)
    return res, excl


def summarise(res, excl, rng, full):
    S = list(res)
    L = lambda w: [res[s][w] for s in S]
    verdict, st = decide(L("early"), L("late"), rng)
    out = dict(n_eligible=len(S), excluded=excl, verdict=verdict, primary=st, delta=DELTA,
               median_pairs=float(np.median([res[s]["pairs"] for s in S])) if S else None,
               mean_matched_dlnc=float(np.mean([res[s]["dlnc"] for s in S])) if S else None, tags=[])
    if len(S) < MIN_SUBJ:
        out["reason"] = f"fewer than {MIN_SUBJ} eligible subjects"
        return out
    out["within_class"] = dict(zip(("call", "stats"), decide(L("early"), L("late"), rng, key=("w_seen", "w_unseen"))))
    hs, hu = np.array([v["seen"] for v in L("heog_late")]), np.array([v["unseen"] for v in L("heog_late")])
    out["heog_only_late"] = dict(seen=group(hs - 0.5, rng), unseen=group(hu - 0.5, rng), diff=group(hs - hu, rng))
    if full:
        out["all128"] = dict(zip(("call", "stats"), decide(L("all_early"), L("all_late"), rng)))
    sig = lambda s: s["p"] < 0.05 and s["ci95"][0] > 0
    if verdict == "SEEN-ONLY":
        if sig(st["unseen_late"]):
            out["tags"].append("unseen late code present but weaker (graded, not absent)")
        if out["within_class"]["stats"]["d_late"]["mean"] <= 0:
            out["tags"].append("decoder bias not excluded (within-class decoders show no late seen advantage)")
        if sig(out["heog_only_late"]["diff"]):
            out["tags"].append("ocular not excluded (HEOG-only decoding is better on seen trials)")
    if verdict == "PERSISTS" and st["d_late"]["ci90"][0] > 0:
        out["tags"].append("seen significantly higher, within bound")
    if verdict == "PERSISTS" and sig(out["heog_only_late"]["unseen"]):
        out["tags"].append("ocular not excluded (HEOG-only decoding above chance on unseen trials)")
    out["per_subject"] = res
    return out


def check():
    rng = np.random.default_rng(SEED + 1)
    D, labels = {}, {}
    for s in subjects():
        d = load(s, read_answers=False, full=True)       # join asserted inside
        D[s] = d
        if "y" in d:
            labels[s] = rng.integers(0, 2, d["n"])         # coin flip: NOT an answer
            fold = rng.permutation(d["n"]) % KFOLD
            a = {nm: pooled_auc(F, E, d["y"], fold) for nm, F, E in (("post_early", d["FE"], d["EE"]), ("post_late", d["FL"], d["EL"]),
                                                                     ("all_early", d["AE"], d["EE"]), ("all_late", d["AL"], d["EL"]))}
            d["alltrial"] = a
        print(f"{s}: join ok; kept Gabor {d['n_kept_gabor']}, with contrast {d['n']}", flush=True)
    A = {k: float(np.mean([d["alltrial"][k] for d in D.values() if "alltrial" in d])) for k in ("post_early", "post_late", "all_early", "all_late")}
    print("all-trial side AUC after EOG regression (label-free):", {k: round(v, 3) for k, v in A.items()})
    res, excl = measure_all(D, labels, rng, full=True)
    out = summarise(res, excl, rng, full=True)
    print("COIN-FLIP LABELS (pipeline check only):", out["verdict"], "n", out["n_eligible"], "excluded", excl)
    print({k: (round(v["mean"], 4), [round(c, 4) for c in v["ci95"]]) for k, v in out["primary"].items()})
    print("within-class:", out["within_class"]["call"], "all128:", out["all128"]["call"], "median pairs", out["median_pairs"])
    assert not (HERE / "out" / "result.json").exists(), "result.json already exists"
    print("inputs manifest:", "matches" if MANIFEST.exists() and MANIFEST.read_text() == manifest_text() else "MISSING OR STALE (python -I run.py manifest)")
    print("check OK: no answer was read")


def run():
    sys.path.insert(0, str(ROOT / "experiments" / "rules"))
    from evidence import require_sealed
    for f in FILES_SEALED:
        require_sealed(str(ROOT / f))
    assert not (HERE / "out" / "result.json").exists(), "out/result.json exists: refusing to overwrite"
    assert manifest_text() == MANIFEST.read_text(), "an input file differs from the sealed inputs_manifest.txt"
    rng = np.random.default_rng(SEED)
    D = {s: load(s, read_answers=True, full=True) for s in subjects()}
    for s, d in D.items():                            # answer polarity: 124 = seen = hit, 125 = unseen = miss. Assert only.
        h, m, _, _ = RK.counts(s)
        assert (d["n_seen_all"], d["n_unseen_all"]) == (h, m), (s, "seen/unseen totals differ from counts()")
    labels = {s: d["ans"] for s, d in D.items() if "y" in d}
    res, excl = measure_all(D, labels, rng, full=True)
    out = summarise(res, excl, rng, full=True)
    out["sha"] = {f: sha(ROOT / f) for f in FILES_SEALED}
    out["inputs_manifest_sha"] = sha(MANIFEST)
    out["reading"] = ("The report screen is the same for both sides and its answer positions are independent of Gabor side. "
                      "SEEN-ONLY cannot separate conscious broadcast from attention moving to a detected location. "
                      "PERSISTS is equivalence within +-DELTA AUC, not identity. See DESIGN.md section 8.")
    (HERE / "out").mkdir(exist_ok=True)
    json.dump(out, open(HERE / "out" / "result.json", "w"), indent=1)
    print(out["verdict"], out["tags"], {k: (round(v["mean"], 4), [round(c, 4) for c in v["ci95"]], v["p"]) for k, v in out["primary"].items()})


if __name__ == "__main__":
    {"check": check, "run": run, "manifest": lambda: (MANIFEST.write_text(manifest_text()), print("wrote", MANIFEST, sha(MANIFEST)))}[sys.argv[1]]()
