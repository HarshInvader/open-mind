"""Round 22 #2: which stage does an unreported Gabor reach (M 225-475 ms, L 475-790 ms, or both)? DRAFT, not sealed.

    python -I run.py check    # label-free: join check, counts, all-trial stage AUCs and stage-to-stage transfer, and the
                              # whole pipeline once on coin-flip pseudo-labels. Reads NO answer (124/125).
    python -I run.py manifest # label-free, before sealing: writes inputs_manifest.txt (sha256 of every input file)
    python -I run.py run      # sealed only: reads the answers -> out/result.json (refuses to overwrite one)

Everything follows DESIGN.md. killtest.py imports the pipeline from this file, so the kill test and the real run
measure with the same code. The events join, binning, the posterior channel set, the shrinkage-LDA direction and the
AUC come from ../late_location/run.py; the look detector (reported secondary only, never a gate) from
../eye_location/run.py. Seeds fixed. Writes only to out/.
"""
import hashlib, importlib.util, json, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_sp = importlib.util.spec_from_file_location("el_run", ROOT / "experiments" / "eye_location" / "run.py")
EL = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(EL)          # detect(): HEOG look flags
LL = EL.LL                                                                      # bins, posterior, join, lw_dir, auc, pooled_auc, RK
SRC, RAW, GAB, KFOLD = LL.SRC, LL.RAW, LL.GAB, LL.KFOLD

STAGES = dict(E=(0.100, 0.225), M=(0.225, 0.475), L=(0.475, 0.790))   # 62.5 ms bins: 2, 4 and 5 (the last ends at 787.5 ms)
NBINS = dict(E=2, M=4, L=5)
MIN_TRIALS, MIN_CELL, MIN_SUBJ = 100, 15, 24
NREP = 2
NPERM, NBOOT, SEED = 10000, 10000, 20261215
FILES_SEALED = ["experiments/unseen_stage/DESIGN.md", "experiments/unseen_stage/run.py",
                "experiments/unseen_stage/killtest.py", "experiments/late_location/run.py",
                "experiments/eye_location/run.py", "experiments/eye_location/out/lookcheck.json",
                "experiments/ds006171_van/killtest.py", "experiments/ds006171_r/killtest.py",
                "experiments/tg_jitter_audit/prep_tg.py", "experiments/ds006171_van/prep.py",
                "experiments/unseen_stage/out/killtest.json", "experiments/unseen_stage/inputs_manifest.txt"]
MANIFEST = HERE / "inputs_manifest.txt"
RESULT = HERE / "out" / "result.json"
CALLS = ("M-ONLY", "L-ONLY", "BOTH", "REVERSED", "INCONCLUSIVE")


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


def subjects():
    return sorted(f.stem for f in SRC.glob("sub-*.npz"))


# ------------------------------------------------------------------ data
def load(sub, read_answers=False):
    """Kept Gabor trials with a contrast (the trial set of round 21 #1), in file order. Per stage w: `B<w>` posterior
    bin means (n, 37, bins), `F<w>` the same flattened, `E<w>` HEOG then VEOG bin means (n, 2 * bins).
    Answers (124 seen = 1, 125 unseen = 0) only if read_answers; only run() may ask for them."""
    z = np.load(SRC / f"{sub}.npz")
    code, con, t = z["code"], z["contrast"], z["times"]
    ans = LL.join(sub, code, con, read_answers)          # asserts the trial-to-events join; answers only if read_answers
    if (ans is not None) != bool(read_answers):
        raise RuntimeError("answers loaded without read_answers")
    gab = np.isin(code, list(GAB))
    k = z["keep"] & gab & np.isfinite(con)
    if read_answers:
        k &= ans >= 0
    n = int(k.sum())
    d = dict(sub=sub, n=n, n_kept_gabor=int((z["keep"] & gab).sum()))
    if read_answers:                                     # totals over ALL Gabor trials, for the polarity guard in run()
        d.update(n_seen_all=int((ans[gab] == 1).sum()), n_unseen_all=int((ans[gab] == 0).sum()))
    if d["n_kept_gabor"] < MIN_TRIALS:
        return d
    post = LL.posterior(sub, list(z["ch"]))
    X = z["X"][k][:, post]; heog = z["heog"][k]; eog = np.stack([heog, z["veog"][k]], 1)
    d.update(y=np.array([GAB[c] for c in code[k]]), con=con[k].astype(float), look=EL.detect(heog, t)[0],
             ans=ans[k] if read_answers else None)
    for w, win in STAGES.items():
        B, Eb = LL.bins(X, t, win), LL.bins(eog, t, win)
        if B.shape[2] != NBINS[w]:
            raise RuntimeError(f"stage {w}: {B.shape[2]} bins, expected {NBINS[w]}")
        d["B" + w], d["F" + w], d["E" + w], d["G" + w] = B, B.reshape(n, -1), Eb.reshape(n, -1), Eb
    return d


# ------------------------------------------------------------------ measurement
def plan(y, aware, rng):
    """Folds (stratified by side x awareness, NREP repeats) and eligibility. Label-dependent, data-independent."""
    cell = 2 * y + aware
    cnt = np.bincount(cell, minlength=4)
    if cnt.min() < MIN_CELL:
        return dict(ok=False, why=f"smallest side x awareness cell {int(cnt.min())} < {MIN_CELL}")
    folds = np.zeros((NREP, len(y)), int)
    for r in range(NREP):
        for c in range(4):
            i = rng.permutation(np.where(cell == c)[0])
            folds[r, i] = np.arange(len(i)) % KFOLD
    return dict(ok=True, folds=folds)


def scores(F, E, y, folds, train=None):
    """Held-out side scores for every trial, one vector per repeat. One shrinkage-LDA decoder per training fold from
    ALL its Gabor trials (class = side; awareness is not used), or from the trials in `train` only (the unseen-only
    secondary). E (HEOG and VEOG bins of the same stage) is regressed out of every feature, fitted on the same
    training trials; E with no columns skips that."""
    out = []
    for r in range(len(folds)):
        sc = np.zeros(len(y))
        for f in range(KFOLD):
            te = folds[r] == f
            fit = ~te if train is None else ~te & train
            Rf = np.c_[np.ones(fit.sum()), E[fit]]; Rte = np.c_[np.ones(te.sum()), E[te]]
            B = np.linalg.lstsq(Rf, F[fit], rcond=None)[0]
            Ff, Fte = F[fit] - Rf @ B, F[te] - Rte @ B
            m, sd = Ff.mean(0), Ff.std(0) + 1e-9
            Ff, Fte = (Ff - m) / sd, (Fte - m) / sd
            yf = y[fit]
            mu = np.stack([Ff[yf == c].mean(0) for c in (0, 1)])
            sc[te] = Fte @ LL.lw_dir(Ff - mu[yf], mu[1] - mu[0])
        out.append(sc)
    return out


def side_auc(S, y, sel):
    """Right-vs-left AUC of held-out scores on the trials in sel, mean over repeats (nan if a side has < 5)."""
    r, l = sel & (y == 1), sel & (y == 0)
    if min(r.sum(), l.sum()) < 5:
        return float("nan")
    return float(np.mean([LL.auc(sc[r], sc[l]) for sc in S]))


def transfer(d, fold, sel):
    """Stage-to-stage transfer (descriptive): one decoder per 62.5 ms bin from all training trials, scored on every
    bin of the held-out trials in sel; AUCs averaged over the bin pairs of each train-stage x test-stage block."""
    X = np.concatenate([d["B" + w] for w in "EML"], 2); G = np.concatenate([d["G" + w] for w in "EML"], 2)
    y, nb = d["y"], X.shape[2]
    S = np.zeros((nb, nb, len(y)))
    for f in range(KFOLD):
        te = fold == f; tr = ~te
        W, Z = [], []
        for b in range(nb):
            Rtr = np.c_[np.ones(tr.sum()), G[tr, :, b]]; Rte = np.c_[np.ones(te.sum()), G[te, :, b]]
            B = np.linalg.lstsq(Rtr, X[tr, :, b], rcond=None)[0]
            Ftr, Fte = X[tr, :, b] - Rtr @ B, X[te, :, b] - Rte @ B
            m, sd = Ftr.mean(0), Ftr.std(0) + 1e-9
            Ftr, Fte = (Ftr - m) / sd, (Fte - m) / sd
            mu = np.stack([Ftr[y[tr] == c].mean(0) for c in (0, 1)])
            W.append(LL.lw_dir(Ftr - mu[y[tr]], mu[1] - mu[0])); Z.append(Fte)
        S[:, :, te] = np.einsum("ac,bnc->abn", np.stack(W), np.stack(Z))     # a = train bin, b = test bin
    r, l = sel & (y == 1), sel & (y == 0)
    A = np.array([[LL.auc(S[a, b, r], S[a, b, l]) for b in range(nb)] for a in range(nb)])
    cut = np.cumsum([0] + [NBINS[w] for w in "EML"])
    return {f"{a}->{b}": float(A[cut[i]:cut[i + 1], cut[j]:cut[j + 1]].mean()) for i, a in enumerate("EML") for j, b in enumerate("EML")}


# ------------------------------------------------------------------ group statistics and calls
def group(x, rng):
    """Mean, one-sided sign-flip p (mean > 0), bootstrap 95% CI over subjects."""
    x = np.asarray(x, float)
    sf = rng.choice([-1, 1], (NPERM, len(x)))
    p = (1 + int(((sf * x).mean(1) >= x.mean()).sum())) / (1 + NPERM)
    q = np.percentile(x[rng.integers(0, len(x), (NBOOT, len(x)))].mean(1), [2.5, 97.5])
    return dict(mean=float(x.mean()), p=p, ci95=[float(q[0]), float(q[1])], n=len(x))


def sig(s):
    """Above zero: one-sided sign-flip p < 0.05 AND the bootstrap 95% CI lies above zero."""
    return bool(s["p"] < 0.05 and s["ci95"][0] > 0)


def sig2(s):
    """Above zero at two-sided level 0.05: sign-flip p < 0.025 AND the bootstrap 95% CI lies above zero."""
    return bool(s["p"] < 0.025 and s["ci95"][0] > 0)


def decide(aM, aL, rng):
    """aM, aL: one unseen-trial AUC per subject for stage M and stage L. Calls as in DESIGN section 5."""
    m, l = np.asarray(aM, float) - 0.5, np.asarray(aL, float) - 0.5
    st = dict(n=len(m))
    if len(m) < MIN_SUBJ:
        return "INCONCLUSIVE", dict(st, reason=f"fewer than {MIN_SUBJ} eligible subjects")
    if not (np.isfinite(m).all() and np.isfinite(l).all()):
        raise RuntimeError("an eligible subject has no unseen AUC")
    st.update(M=group(m, rng), L=group(l, rng), M_below=group(-m, rng), L_below=group(-l, rng),
              M_minus_L=group(m - l, rng), L_minus_M=group(l - m, rng))
    st["present"] = dict(M=sig(st["M"]), L=sig(st["L"]))
    if sig(st["M_below"]) or sig(st["L_below"]):         # opposite sign: tested first, never folded into another call
        return "REVERSED", st
    pm, pl = st["present"]["M"], st["present"]["L"]
    if pm and pl:
        return "BOTH", st
    if pm and sig2(st["M_minus_L"]):
        return "M-ONLY", st
    if pl and sig2(st["L_minus_M"]):
        return "L-ONLY", st
    st["reason"] = ("neither stage above chance on unseen trials" if not (pm or pl) else
                    f"stage {'M' if pm else 'L'} above chance; the other stage neither shown nor shown to be weaker")
    return "INCONCLUSIVE", st


# ------------------------------------------------------------------ modes
def measure_all(D, labels, rng):
    """D: loaded subjects; labels: sub -> 0/1 awareness per kept trial (1 seen, 0 unseen)."""
    res, excl = {}, {}
    none = lambda d: np.zeros((d["n"], 0))
    for s, d in D.items():
        if "y" not in d:
            excl[s] = f"kept Gabor trials {d['n_kept_gabor']} < {MIN_TRIALS}"
            continue
        aw, y, look = labels[s], d["y"], d["look"]
        P = plan(y, aw, rng)
        if not P["ok"]:
            excl[s] = P["why"]
            continue
        un = aw == 0
        r = dict(n_unseen=int(un.sum()), n_seen=int((~un).sum()), n_unseen_look_free=int((un & ~look).sum()),
                 look_rate_unseen=float(look[un].mean()), unseen={}, seen={}, unseen_only_decoder={}, unseen_look_free={},
                 heog_only_unseen={}, veog_only_unseen={})
        for w in "EML":
            S = scores(d["F" + w], d["E" + w], y, P["folds"])
            nb = NBINS[w]                                # E<w> columns: HEOG bins first, then VEOG bins
            r["unseen"][w], r["seen"][w], r["unseen_look_free"][w] = side_auc(S, y, un), side_auc(S, y, ~un), side_auc(S, y, un & ~look)
            r["unseen_only_decoder"][w] = side_auc(scores(d["F" + w], d["E" + w], y, P["folds"], train=un), y, un)
            r["heog_only_unseen"][w] = side_auc(scores(d["E" + w][:, :nb], none(d), y, P["folds"]), y, un)
            r["veog_only_unseen"][w] = side_auc(scores(d["E" + w][:, nb:], none(d), y, P["folds"]), y, un)
        r["transfer_unseen"] = transfer(d, P["folds"][0], un)
        res[s] = r
        print(s, "unseen", r["n_unseen"], {w: round(v, 3) for w, v in r["unseen"].items()}, flush=True)
    return res, excl


def summarise(res, excl, rng):
    S = list(res)
    g = lambda key, w: [res[s][key][w] for s in S]
    verdict, st = decide(g("unseen", "M"), g("unseen", "L"), rng)
    out = dict(n_eligible=len(S), excluded=excl, verdict=verdict, primary=st,
               tags=["contamination by seen-but-unreported trials (rival d) NOT tested: round 22 #3 was dropped"])
    if len(S) >= MIN_SUBJ:
        fin = lambda v: np.array(v)[np.isfinite(v)]
        desc = lambda key: {w: group(fin(g(key, w)) - 0.5, rng) for w in "EML"}
        out["unseen_only_decoder"] = dict(zip(("call", "stats"), decide(g("unseen_only_decoder", "M"), g("unseen_only_decoder", "L"), rng)))
        out["descriptive"] = dict(unseen=desc("unseen"), seen_no_contrast_made=desc("seen"), unseen_look_free=desc("unseen_look_free"),
                                  heog_only_unseen=desc("heog_only_unseen"), veog_only_unseen=desc("veog_only_unseen"),
                                  transfer_unseen={k: group(np.array([res[s]["transfer_unseen"][k] for s in S]) - 0.5, rng)
                                                   for k in res[S[0]]["transfer_unseen"]},
                                  median_unseen=float(np.median([res[s]["n_unseen"] for s in S])),
                                  median_unseen_look_free=float(np.median([res[s]["n_unseen_look_free"] for s in S])),
                                  mean_look_rate_unseen=float(np.mean([res[s]["look_rate_unseen"] for s in S])))
        wp = out["unseen_only_decoder"]["stats"].get("present", {})
        if verdict in ("M-ONLY", "L-ONLY") and wp.get("L" if verdict == "M-ONLY" else "M"):
            out["tags"].append("decoder-fit rival (e) not excluded: the unseen-only decoder finds the other stage above chance")
        if verdict == "BOTH" and (sig2(st["M_minus_L"]) or sig2(st["L_minus_M"])):
            out["tags"].append("both stages present but unequal")
        for w in "ML":
            for nm in ("heog_only_unseen", "veog_only_unseen"):
                if st.get("present", {}).get(w) and sig(out["descriptive"][nm][w]):
                    out["tags"].append(f"ocular not excluded in stage {w}: {nm.split('_')[0].upper()} alone decodes side on unseen trials")
            if st.get("present", {}).get(w) and not sig(out["descriptive"]["unseen_look_free"][w]):
                out["tags"].append(f"stage {w} not separately above chance on look-free unseen trials (fewer trials; descriptive)")
    out["per_subject"] = res
    return out


def check():
    rng = np.random.default_rng(SEED + 1)
    D, labels = {}, {}
    for s in subjects():
        d = load(s, read_answers=False)                  # join asserted inside
        if d.get("ans") is not None:
            raise RuntimeError("check must not load answers")
        D[s] = d
        if "y" in d:
            labels[s] = rng.integers(0, 2, d["n"])       # coin flip: NOT an answer
            fold = rng.permutation(d["n"]) % KFOLD
            d["alltrial"] = {w: LL.pooled_auc(d["F" + w], d["E" + w], d["y"], fold) for w in "EML"}
            d["alltransfer"] = transfer(d, fold, np.ones(d["n"], bool))
        print(f"{s}: join ok; kept Gabor {d['n_kept_gabor']}, with contrast {d['n']}" + (f", looks {int(d['look'].sum())}" if "y" in d else ""), flush=True)
    ok = [d for d in D.values() if "y" in d]
    ms = lambda v: (round(float(np.mean(v)), 3), round(float(np.std(v, ddof=1) / np.sqrt(len(v))), 3))
    print("all-trial stage AUC after EOG regression (label-free; mean, SE):", {w: ms([d["alltrial"][w] for d in ok]) for w in "EML"})
    print("all-trial stage-to-stage transfer (label-free; train->test: mean, SE):", {k: ms([d["alltransfer"][k] for d in ok]) for k in ok[0]["alltransfer"]})
    res, excl = measure_all(D, labels, rng)
    out = summarise(res, excl, rng)
    print("COIN-FLIP LABELS (pipeline check only):", out["verdict"], "n", out["n_eligible"], "excluded", excl)
    P = out["primary"]
    print({k: (round(P[k]["mean"], 4), [round(c, 4) for c in P[k]["ci95"]], round(P[k]["p"], 4)) for k in ("M", "L", "M_minus_L")})
    print("unseen-only decoder:", out["unseen_only_decoder"]["call"], "tags:", out["tags"])
    print("pseudo-unseen look-free (mean AUC - 0.5):", {w: round(v["mean"], 4) for w, v in out["descriptive"]["unseen_look_free"].items()},
          "median pseudo-unseen", out["descriptive"]["median_unseen"])
    if RESULT.exists():
        raise RuntimeError("result.json already exists")
    print("inputs manifest:", "matches" if MANIFEST.exists() and MANIFEST.read_text() == manifest_text() else "MISSING OR STALE (python -I run.py manifest)")
    print("check OK: no answer was read")


def run():
    sys.path.insert(0, str(ROOT / "experiments" / "rules"))
    from evidence import require_sealed
    for f in FILES_SEALED:
        require_sealed(str(ROOT / f))
    if not json.load(open(HERE / "out" / "killtest.json"))["PASS"]:
        raise RuntimeError("kill test did not pass: no run")
    if RESULT.exists():
        raise RuntimeError("out/result.json exists: refusing to overwrite")
    if manifest_text() != MANIFEST.read_text():
        raise RuntimeError("an input file differs from the sealed inputs_manifest.txt")
    rng = np.random.default_rng(SEED)
    D = {s: load(s, read_answers=True) for s in subjects()}
    for s, d in D.items():                               # answer polarity: 124 = seen = hit, 125 = unseen = miss
        h, m, _, _ = LL.RK.counts(s)
        if (d["n_seen_all"], d["n_unseen_all"]) != (h, m):
            raise RuntimeError(f"{s}: seen/unseen totals differ from counts()")
    labels = {s: d["ans"] for s, d in D.items() if "y" in d}
    res, excl = measure_all(D, labels, rng)
    out = summarise(res, excl, rng)
    if RESULT.exists():
        raise RuntimeError("out/result.json exists: refusing to overwrite")
    out["sha"] = {f: sha(ROOT / f) for f in FILES_SEALED}
    out["inputs_manifest_sha"] = sha(MANIFEST)
    out["reading"] = ("Stage decoders (M 225-475 ms, L 475-790 ms) are trained on all Gabor trials and scored on held-out unseen "
                      "trials. M-ONLY / L-ONLY: that stage is above chance and stronger than the other, which is not itself above "
                      "chance; it does not show the other stage is absent. BOTH: each stage is above chance. No seen - unseen "
                      "contrast is made. 'Unseen' means answered no: a share of seen-but-unreported trials (rival d) is NOT tested "
                      "and could produce any of these calls. M overlaps the report screen (onset about 300-330 ms), which is the "
                      "same for both sides and both answers. See DESIGN.md section 8.")
    RESULT.parent.mkdir(exist_ok=True)
    with open(RESULT, "x") as fh:                        # "x": fails if the file appeared meanwhile
        json.dump(out, fh, indent=1)
    print(out["verdict"], out["tags"], {k: out["primary"][k] for k in ("M", "L", "M_minus_L") if k in out["primary"]})


if __name__ == "__main__":
    {"check": check, "run": run,
     "manifest": lambda: (MANIFEST.write_text(manifest_text()), print("wrote", MANIFEST, sha(MANIFEST)))}[sys.argv[1]]()
