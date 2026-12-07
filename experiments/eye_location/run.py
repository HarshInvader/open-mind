"""Round 22 #1 (AUDIT): is a seen stimulus's late (300-550 ms) location code carried by the eyes? DRAFT, not sealed.

    python -I run.py lookcheck # label-free: the HEOG look detector's check on all Gabor and catch trials -> out/lookcheck.json
    python -I run.py check     # label-free: join check, look counts, all-trial AUCs, whole pipeline once on coin-flip
                               # pseudo-labels. Reads NO answer (124/125).
    python -I run.py manifest  # label-free, before sealing: writes inputs_manifest.txt (sha256 of every input file)
    python -I run.py run       # sealed only: reads the answers -> out/result.json (refuses to overwrite one)

Everything follows DESIGN.md. killtest.py imports the pipeline from this file, so the kill test and the real run
measure with the same code. Loading, the events join, binning, the posterior channel set and the shrinkage-LDA
direction are imported from ../late_location/run.py (sealed e5cdc5c), so the audited number (seen late AUC 0.623)
and this audit share one feature pipeline. Seeds fixed. Writes only to out/.
"""
import hashlib, importlib.util, json, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_sp = importlib.util.spec_from_file_location("ll_run", ROOT / "experiments" / "late_location" / "run.py")
LL = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(LL)          # bins, posterior, join, lw_dir, auc, pooled_auc
SRC, RAW, GAB, KFOLD = LL.SRC, LL.RAW, LL.GAB, LL.KFOLD

EARLY, LATE = LL.EARLY, LL.LATE                    # features: 2 bins 100-225 ms, 4 bins 300-550 ms (as round 21 #1)
LOOK_WIN, LOOK_STEP, STEP_N = (0.300, 0.790), 20.0, 3   # a look: HEOG split-half step > 20 uV (round 19 rule: 3 samples = 47 ms each side)
BASE_WIN, SHIFT_WIN = (0.200, 0.350), (0.400, 0.790)    # signed HEOG shift (lookcheck residual only)
MIN_TRIALS, MIN_CELL, MIN_FREE_SIDE, MIN_SUBJ = 100, 15, 10, 24
NREP = 2
NPERM, NBOOT, SEED = 10000, 10000, 20261212
R_NEURAL, R_GAZE = 0.5, 0.75                       # NEURAL: CI lower of R_late > 0.5; GAZE-BORNE: CI upper < 0.75 (DESIGN 5)
LC_RESID_MAX, LC_MIN_FREE = 1.0, 40                # lookcheck: residual bound (uV); look-free Gabor trials per subject
FILES_SEALED = ["experiments/eye_location/DESIGN.md", "experiments/eye_location/run.py",
                "experiments/eye_location/killtest.py", "experiments/late_location/run.py",
                "experiments/ds006171_van/killtest.py", "experiments/ds006171_r/killtest.py",
                "experiments/tg_jitter_audit/prep_tg.py", "experiments/ds006171_van/prep.py",
                "experiments/eye_location/out/lookcheck.json", "experiments/eye_location/out/killtest.json",
                "experiments/eye_location/inputs_manifest.txt"]
MANIFEST = HERE / "inputs_manifest.txt"
RESULT = HERE / "out" / "result.json"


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


# ------------------------------------------------------------------ look detector (label-free by construction)
def detect(heog, t):
    """heog: (n, time) uV. Returns look (bool), direction of the largest step (+1 = towards the right, in HEOG's
    own polarity; the polarity is not assumed, see lookcheck) and its size. A look is a split-half step
    (mean of the next STEP_N samples minus mean of the previous STEP_N) larger than LOOK_STEP anywhere in LOOK_WIN."""
    w = (t >= LOOK_WIN[0]) & (t < LOOK_WIN[1])
    x = heog[:, w].astype(float)
    c = np.cumsum(np.pad(x, ((0, 0), (1, 0))), axis=1)
    m = (c[:, STEP_N:] - c[:, :-STEP_N]) / STEP_N
    d = m[:, STEP_N:] - m[:, :-STEP_N]
    i = np.abs(d).argmax(1)
    big = d[np.arange(len(d)), i]
    return np.abs(big) > LOOK_STEP, np.sign(big).astype(int), np.abs(big)


def shift(heog, t):
    win = lambda a: heog[:, (t >= a[0]) & (t < a[1])].astype(float).mean(1)
    return win(SHIFT_WIN) - win(BASE_WIN)


# ------------------------------------------------------------------ data
def load(sub, read_answers=False):
    """Kept Gabor trials with a contrast (the trial set of round 21 #1), in file order, with the look flag."""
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
    X = z["X"][k]; heog = z["heog"][k]; eog = np.stack([heog, z["veog"][k]], 1)
    post = LL.posterior(sub, list(z["ch"]))
    look, ldir, lsize = detect(heog, t)
    d.update(y=np.array([GAB[c] for c in code[k]]), con=con[k].astype(float), look=look, ldir=ldir, shift=shift(heog, t),
             FE=LL.bins(X[:, post], t, EARLY).reshape(n, -1), FL=LL.bins(X[:, post], t, LATE).reshape(n, -1),
             EE=LL.bins(eog, t, EARLY).reshape(n, -1), EL=LL.bins(eog, t, LATE).reshape(n, -1),
             ans=ans[k] if read_answers else None)
    kc = z["keep"] & np.isin(code, (31, 32))             # catch trials: nominal side only (31 left, 32 right)
    lc, dc, _ = detect(z["heog"][kc], t)
    d.update(catch_look=lc, catch_dir=dc, catch_y=(code[kc] == 32).astype(int))
    return d


# ------------------------------------------------------------------ measurement
def plan(y, aware, look, rng):
    """Folds (stratified by side x awareness, NREP repeats) and eligibility. Label-dependent, data-independent."""
    cell = 2 * y + aware
    cnt = np.bincount(cell, minlength=4)
    if cnt.min() < MIN_CELL:
        return dict(ok=False, why=f"smallest side x awareness cell {int(cnt.min())} < {MIN_CELL}")
    free = (aware == 1) & ~look
    fs = min(int((free & (y == 0)).sum()), int((free & (y == 1)).sum()))
    if fs < MIN_FREE_SIDE:
        return dict(ok=False, why=f"look-free seen trials on a side {fs} < {MIN_FREE_SIDE}")
    folds = np.zeros((NREP, len(y)), int)
    for r in range(NREP):
        for c in range(4):
            i = rng.permutation(np.where(cell == c)[0])
            folds[r, i] = np.arange(len(i)) % KFOLD
    return dict(ok=True, folds=folds)


def scores(F, E, y, aware, P):
    """Held-out side scores, one vector per repeat. The decoder is round 21 #1's common decoder: all four
    side x awareness cells with EQUAL weight, covariance pooled within cells, HEOG and VEOG bins of the same window
    regressed out of every feature within the training fold. The look flag is never used here."""
    cell = 2 * y + aware
    out = []
    for r in range(NREP):
        sc = np.zeros(len(y))
        for f in range(KFOLD):
            te = P["folds"][r] == f; tr = ~te
            Rtr = np.c_[np.ones(tr.sum()), E[tr]]; Rte = np.c_[np.ones(te.sum()), E[te]]
            B = np.linalg.lstsq(Rtr, F[tr], rcond=None)[0]
            Ftr, Fte = F[tr] - Rtr @ B, F[te] - Rte @ B
            m, sd = Ftr.mean(0), Ftr.std(0) + 1e-9
            Ftr, Fte = (Ftr - m) / sd, (Fte - m) / sd
            ctr = cell[tr]
            mu = np.stack([Ftr[ctr == c].mean(0) for c in range(4)])
            sc[te] = Fte @ LL.lw_dir(Ftr - mu[ctr], (mu[2] + mu[3]) / 2 - (mu[0] + mu[1]) / 2)
        out.append(sc)
    return out


def aucs(S, y, aware, look):
    """Right-vs-left AUC of the held-out scores on seen trials: all, look-free, with a look (nan if a side < 5)."""
    seen = aware == 1
    def a(sel):
        r, l = sel & (y == 1), sel & (y == 0)
        if min(r.sum(), l.sum()) < 5:
            return float("nan")
        return float(np.mean([LL.auc(sc[r], sc[l]) for sc in S]))
    return dict(all=a(seen), free=a(seen & ~look), look=a(seen & look), unseen=a(~seen))


# ------------------------------------------------------------------ group statistics and calls
def ratio(num, den, I):
    with np.errstate(divide="ignore", invalid="ignore"):
        return num[I].mean(1) / den[I].mean(1)


def group(x, rng):
    """Mean, one-sided sign-flip p (mean > 0), bootstrap 95% CI over subjects."""
    x = np.asarray(x, float)
    sf = rng.choice([-1, 1], (NPERM, len(x)))
    p = (1 + int(((sf * x).mean(1) >= x.mean()).sum())) / (1 + NPERM)
    q = np.percentile(x[rng.integers(0, len(x), (NBOOT, len(x)))].mean(1), [2.5, 97.5])
    return dict(mean=float(x.mean()), p=p, ci95=[float(q[0]), float(q[1])], n=len(x))


def decide(early, late, rng):
    """early, late: lists (one per subject) of aucs() outputs. R = (look-free seen AUC - 0.5) / (all seen AUC - 0.5),
    ratio of group means, one bootstrap over subjects shared by R_late, R_early and their difference. DESIGN 5."""
    g = lambda L, k: np.array([v[k] for v in L]) - 0.5
    fl, al, fe, ae = g(late, "free"), g(late, "all"), g(early, "free"), g(early, "all")
    st = dict(all_late=group(al, rng), free_late=group(fl, rng), all_early=group(ae, rng), free_early=group(fe, rng),
              free_late_neg=group(-fl, rng))
    n = len(late)
    if n == 0:
        return "INCONCLUSIVE", dict(st, reason="no eligible subject")
    I = rng.integers(0, n, (NBOOT, n))
    rl, re = ratio(fl, al, I), ratio(fe, ae, I)
    ci = lambda v: [float(c) for c in np.nanpercentile(v, [2.5, 97.5])]
    st.update(R_late=dict(est=float(fl.mean() / al.mean()), ci95=ci(rl)), R_early=dict(est=float(fe.mean() / ae.mean()), ci95=ci(re)),
              interaction=dict(est=float(fl.mean() / al.mean() - fe.mean() / ae.mean()), ci95=ci(rl - re)), tags=[])
    sig = lambda s: s["p"] < 0.05 and s["ci95"][0] > 0
    if n < MIN_SUBJ:
        return "INCONCLUSIVE", dict(st, reason=f"fewer than {MIN_SUBJ} eligible subjects")
    if not (sig(st["all_late"]) and sig(st["all_early"])):
        return "INCONCLUSIVE", dict(st, reason="no seen-trial side code to audit (all-seen AUC not above 0.5 in a window)")
    if sig(st["free_late_neg"]):                         # opposite sign: tested first, never folded into GAZE-BORNE
        return "REVERSED", st
    lo, hi = st["R_late"]["ci95"]
    if lo > R_NEURAL:
        if lo > 1:
            st["tags"].append("late code higher without looks")
        if hi < 1:
            st["tags"].append("partly reduced without looks (CI below 1)")
        if st["R_early"]["ci95"][0] > 1:
            st["tags"].append("cleaner-trial rival not excluded (early share also above 1)")
        return "NEURAL", st
    if hi < R_GAZE:
        if st["interaction"]["ci95"][1] < 0:
            return "GAZE-BORNE", st
        return "WEAKER-TRIALS", st                       # look-free seen trials decode worse early too: not gaze-specific
    return "INCONCLUSIVE", st


# ------------------------------------------------------------------ modes
def measure_all(D, labels, rng):
    res, excl = {}, {}
    for s, d in D.items():
        if "y" not in d:
            excl[s] = f"kept Gabor trials {d['n_kept_gabor']} < {MIN_TRIALS}"
            continue
        aw = labels[s]
        P = plan(d["y"], aw, d["look"], rng)
        if not P["ok"]:
            excl[s] = P["why"]
            continue
        seen = aw == 1
        nb = d["EL"].shape[1] // 2                       # EL columns: HEOG bins first, then VEOG bins
        res[s] = dict(early=aucs(scores(d["FE"], d["EE"], d["y"], aw, P), d["y"], aw, d["look"]),
                      late=aucs(scores(d["FL"], d["EL"], d["y"], aw, P), d["y"], aw, d["look"]),
                      heog_late=aucs(scores(d["EL"][:, :nb], np.zeros((d["n"], 0)), d["y"], aw, P), d["y"], aw, d["look"]),
                      veog_late=aucs(scores(d["EL"][:, nb:], np.zeros((d["n"], 0)), d["y"], aw, P), d["y"], aw, d["look"]),
                      n_seen=int(seen.sum()), n_seen_free=int((seen & ~d["look"]).sum()),
                      look_rate_seen=float(d["look"][seen].mean()), look_rate_unseen=float(d["look"][~seen].mean()),
                      toward_seen=float(np.mean((d["ldir"] * (2 * d["y"] - 1))[seen & d["look"]] > 0)) if (seen & d["look"]).any() else None)
        print(s, {w: {k: round(v, 3) for k, v in res[s][w].items()} for w in ("early", "late")}, "free", res[s]["n_seen_free"], flush=True)
    return res, excl


def summarise(res, excl, rng):
    S = list(res)
    verdict, st = decide([res[s]["early"] for s in S], [res[s]["late"] for s in S], rng)
    out = dict(n_eligible=len(S), excluded=excl, verdict=verdict, primary=st, r_neural=R_NEURAL, r_gaze=R_GAZE)
    if S:
        h = lambda k: group(np.array([res[s]["heog_late"][k] for s in S]) - 0.5, rng)
        out["heog_only_late"] = dict(all=h("all"), free=h("free"))          # look-free seen trials: HEOG must carry no side
        v = lambda k: group(np.array([res[s]["veog_late"][k] for s in S]) - 0.5, rng)
        out["veog_only_late"] = dict(all=v("all"), free=v("free"))          # reported: the VEOG pair carries a side signal with or without looks
        lk = [s for s in S if np.isfinite(res[s]["late"]["look"])]
        out["look_trials_late"] = group(np.array([res[s]["late"]["look"] for s in lk]) - 0.5, rng) if len(lk) > 1 else None
        out["unseen_late"] = group(np.array([res[s]["late"]["unseen"] for s in S]) - 0.5, rng)
        out["median_seen_free"] = float(np.median([res[s]["n_seen_free"] for s in S]))
        out["mean_look_rate"] = dict(seen=float(np.mean([res[s]["look_rate_seen"] for s in S])),
                                     unseen=float(np.mean([res[s]["look_rate_unseen"] for s in S])))
        sig = lambda s: s["p"] < 0.05 and s["ci95"][0] > 0
        if verdict == "NEURAL" and sig(out["heog_only_late"]["free"]):
            out["primary"]["tags"].append("ocular not excluded (HEOG still decodes side on look-free seen trials)")
    out["per_subject"] = res
    return out


def lookcheck(write=True):
    """Label-free check of the detector (Gabor side and nominal catch side only). Criteria fixed in DESIGN 4."""
    rng = np.random.default_rng(SEED + 2)
    tow, cat, resid, lookm, rate, nfree, subs = [], [], [], [], [], [], []
    for s in subjects():
        d = load(s)
        if "y" not in d:
            continue
        sgn = 2 * d["y"] - 1
        L = d["look"]
        subs.append(s); rate.append(float(L.mean())); nfree.append(int((~L).sum()))
        tow.append(float(np.mean((d["ldir"] * sgn)[L] > 0)) if L.sum() >= 5 else np.nan)
        cl = d["catch_look"]
        cat.append(float(np.mean((d["catch_dir"] * (2 * d["catch_y"] - 1))[cl] > 0)) if cl.sum() >= 5 else np.nan)
        resid.append(float((d["shift"] * sgn)[~L].mean()) if (~L).sum() >= 5 else np.nan)
        lookm.append(float((d["shift"] * sgn)[L].mean()) if L.sum() >= 5 else np.nan)
    A = lambda v: np.array(v)[np.isfinite(v)]
    pol = float(np.sign(np.mean(A(lookm))))              # HEOG polarity: the sign in which looks follow the Gabor
    g_tow = group(pol * (A(tow) - 0.5), rng); g_cat = group(pol * (A(cat) - 0.5), rng)
    g_res = group(pol * A(resid), rng); g_look = group(pol * A(lookm), rng)
    n_ok = int(sum(n >= LC_MIN_FREE for n in nfree))
    crit = dict(C1_looks_follow_gabor_side=bool(g_tow["p"] < 0.05 and g_tow["mean"] > 0),
                C2_catch_looks_do_not_follow_nominal_side=bool(g_cat["p"] >= 0.05),
                C3_no_signed_heog_on_look_free=bool(g_res["ci95"][0] < 0 < g_res["ci95"][1] and g_res["ci95"][1] < LC_RESID_MAX),
                C4_subjects_with_enough_look_free=bool(n_ok >= MIN_SUBJ))
    out = dict(n_subjects=len(subs), look_step_uV=LOOK_STEP, look_win=LOOK_WIN, heog_polarity=pol,
               look_rate=dict(mean=float(np.mean(rate)), min=float(np.min(rate)), max=float(np.max(rate))),
               frac_looks_toward_gabor_minus_half=g_tow, catch_frac_toward_nominal_minus_half=g_cat,
               signed_heog_uV_look_free=g_res, signed_heog_uV_look=g_look,
               n_subjects_ge_free=n_ok, median_look_free=float(np.median(nfree)), criteria=crit, PASS=bool(all(crit.values())),
               per_subject=dict(zip(subs, [dict(rate=a, toward=b, catch=c, resid=e, n_free=f) for a, b, c, e, f in zip(rate, tow, cat, resid, nfree)])))
    print({k: v for k, v in out.items() if k != "per_subject"})
    print("LOOKCHECK", "PASS" if out["PASS"] else "FAIL", crit)
    if write:
        p = HERE / "out" / "lookcheck.json"
        if p.exists():
            raise RuntimeError("out/lookcheck.json exists: refusing to overwrite")
        p.parent.mkdir(exist_ok=True)
        json.dump(out, open(p, "w"), indent=1)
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
            d["alltrial"] = dict(early=LL.pooled_auc(d["FE"], d["EE"], d["y"], fold), late=LL.pooled_auc(d["FL"], d["EL"], d["y"], fold))
        print(f"{s}: join ok; kept Gabor {d['n_kept_gabor']}, with contrast {d['n']}" + (f", looks {int(d['look'].sum())}" if "y" in d else ""), flush=True)
    A = {k: float(np.mean([d["alltrial"][k] for d in D.values() if "alltrial" in d])) for k in ("early", "late")}
    print("all-trial side AUC after EOG regression (label-free):", {k: round(v, 3) for k, v in A.items()})
    lc = lookcheck(write=False)
    res, excl = measure_all(D, labels, rng)
    out = summarise(res, excl, rng)
    print("COIN-FLIP LABELS (pipeline check only):", out["verdict"], "n", out["n_eligible"], "excluded", excl)
    P = out["primary"]
    print({k: (round(P[k]["est"], 3), [round(c, 3) for c in P[k]["ci95"]]) for k in ("R_late", "R_early", "interaction")},
          "median look-free pseudo-seen", out["median_seen_free"], "HEOG-only late, look-free:", round(out["heog_only_late"]["free"]["mean"] + 0.5, 3),
          "VEOG-only late, look-free:", round(out["veog_only_late"]["free"]["mean"] + 0.5, 3))
    if RESULT.exists():
        raise RuntimeError("result.json already exists")
    print("look detector check:", "PASS" if lc["PASS"] else "FAIL")
    print("inputs manifest:", "matches" if MANIFEST.exists() and MANIFEST.read_text() == manifest_text() else "MISSING OR STALE (python -I run.py manifest)")
    print("check OK: no answer was read")


def run():
    sys.path.insert(0, str(ROOT / "experiments" / "rules"))
    from evidence import require_sealed
    for f in FILES_SEALED:
        require_sealed(str(ROOT / f))
    if not json.load(open(HERE / "out" / "lookcheck.json"))["PASS"]:
        raise RuntimeError("look detector check did not pass: no run")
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
    out["sha"] = {f: sha(ROOT / f) for f in FILES_SEALED}
    out["inputs_manifest_sha"] = sha(MANIFEST)
    out["reading"] = ("R_late = share of the seen-trial late side code kept on seen trials with no HEOG step > 20 uV in 300-790 ms. "
                      "NEURAL: most of the code does not need a detectable look; a gaze drift below the detector is not excluded. "
                      "GAZE-BORNE: the code sits on look trials, more than the early code does; it does not say the eye signal itself "
                      "is decoded (attention moving with the look fits too). WEAKER-TRIALS: look-free seen trials decode worse in "
                      "both windows, so the loss is not gaze-specific. No seen - unseen contrast is made. See DESIGN.md 8.")
    RESULT.parent.mkdir(exist_ok=True)
    json.dump(out, open(RESULT, "w"), indent=1)
    print(out["verdict"], out["primary"].get("tags"), {k: out["primary"][k] for k in ("R_late", "R_early", "interaction") if k in out["primary"]})


if __name__ == "__main__":
    {"check": check, "run": run, "lookcheck": lookcheck,
     "manifest": lambda: (MANIFEST.write_text(manifest_text()), print("wrote", MANIFEST, sha(MANIFEST)))}[sys.argv[1]]()
