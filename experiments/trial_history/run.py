"""Round 21 #2: does the late (320-600 ms) Pz positivity on seen trials depend on the previous trial? DRAFT, not sealed.

    python -I run.py check    # label-free: verifies the trial-to-events join (code + contrast), prints timing and
                              # counts, runs the whole pipeline once on coin-flip pseudo-reports. Reads NO answer.
    python -I run.py manifest # label-free, before sealing: writes inputs_manifest.txt (sha256 of every input file)
    python -I run.py run      # sealed only: reads the answers (124/125) -> out/result.json (refuses to overwrite)

Everything follows DESIGN.md. killtest.py imports the pipeline from this file, so the kill test and the real run
measure with the same code. Seeds fixed. Writes only to out/.

Blinding note: in this dataset the contrast is adaptive, so the SIGN of a contrast step encodes the previous answer.
No code here or in killtest.py uses contrast steps; contrast enters only as the current trial's covariate.
"""
import csv, hashlib, importlib.util, json, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SRC = ROOT / "experiments" / "tg_jitter_audit" / "out" / "prep_eog"
RAW = ROOT / "datasets" / "local" / "r19_ds006171" / "files"

GAB = {11: 0, 12: 0, 21: 1, 22: 1}                 # 0 = left, 1 = right
CATCH = (31, 32)
STIM = (11, 12, 21, 22, 31, 32)
CHAN, WIN = "Pz", (0.320, 0.600)
EARLY = (0.0, 0.100)                               # Pz level just after onset: a covariate (slow drift, carry-over)
MAX_IOI = 10.0                                     # s; a longer onset-to-onset gap is a break: no history cell
WINSOR = 3.0                                       # single-trial amplitudes clipped at median +- 3 robust SD (label-free)
KDRIFT = 2                                         # cosine drift terms over the session (periods >= 400 trials)
MIN_TRIALS, MIN_CELL, MIN_CR_CELL, MIN_SUBJ = 100, 12, 5, 24
BOUND = 0.25                                       # FIXED: 90% CI of modulation / positivity inside +-0.25
NPERM, NBOOT, NSHIFT, MIN_SHIFT, SEED = 10000, 10000, 2000, 50, 20261211
FILES_SEALED = ["experiments/trial_history/DESIGN.md", "experiments/trial_history/run.py",
                "experiments/trial_history/killtest.py", "experiments/ds006171_r/killtest.py",
                "experiments/tg_jitter_audit/prep_tg.py", "experiments/ds006171_van/prep.py",
                "experiments/trial_history/inputs_manifest.txt"]
MANIFEST = HERE / "inputs_manifest.txt"
COLS = ["one", "seen", "hist", "seen_x_hist", "side", "lnc", "seen_x_lnc", "ln_ioi", "ln_rsi", "heog", "veog", "early"]
I_POS, I_HIST, I_INT = 1, 2, 3


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def input_files():
    """Every input the run reads that is not in FILES_SEALED: epochs, events TSVs, evidence.py."""
    fs = [ROOT / "experiments" / "rules" / "evidence.py"]
    for f in sorted(SRC.glob("sub-*.npz")):
        fs += [f, RAW / f.stem / "eeg" / f"{f.stem}_task-nocue_events.tsv"]
    return fs


def manifest_text():
    return "".join(f"{sha(f)}  {f.relative_to(ROOT).as_posix()}\n" for f in input_files())


# ------------------------------------------------------------------ data
def join(sub, code, con, read_answers):
    """The npz holds every stimulus trial in file order, so trial i is the i-th stimulus row of events.tsv. Verified:
    same code sequence, and the same contrast wherever the npz has one. Returns (onset, rep). Only `trial_type`,
    `onset` and `gabor_contrast` are read (`subjective_r` / `objective_r` never). Without read_answers the response
    rows are skipped unparsed and rep is None. With it, rep is each stimulus trial's report (the next 124/125 before
    the next stimulus: 1 = "seen", 0 = "not seen", -1 = none), for Gabor AND catch trials."""
    rows = list(csv.DictReader(open(RAW / sub / "eeg" / f"{sub}_task-nocue_events.tsv"), delimiter="\t"))
    stim = [i for i, r in enumerate(rows) if r["trial_type"] in {str(k) for k in STIM}]
    assert len(stim) == len(code) and all(int(rows[i]["trial_type"]) == c for i, c in zip(stim, code)), (sub, "code sequence differs")
    for i, c in zip(stim, con):
        if np.isfinite(c):
            assert abs(float(rows[i]["gabor_contrast"]) - c) < 1e-6, (sub, i, "contrast differs")
    onset = np.array([float(rows[i]["onset"]) for i in stim])
    assert (np.diff(onset) > 0).all(), (sub, "onsets not increasing")
    if not read_answers:
        return onset, None
    rep = np.full(len(stim), -1)
    for n, i in enumerate(stim):
        for r in rows[i + 1:]:
            if r["trial_type"] in {str(k) for k in STIM}:
                break
            if r["trial_type"] in ("124", "125"):
                rep[n] = 1 if r["trial_type"] == "124" else 0
                break
    return onset, rep


def load(sub, read_answers=False):
    """All stimulus trials in file order (history needs the unkept ones too). `y`: mean Pz voltage over 320-600 ms
    (stored baseline -200..0), winsorised label-free over the kept Gabor trials. `early`: Pz mean over 0-100 ms.
    `rep` only if read_answers."""
    z = np.load(SRC / f"{sub}.npz")
    code, con, t = z["code"], z["contrast"].astype(float), z["times"]
    onset, rep = join(sub, code, con, read_answers)
    gab = np.isin(code, list(GAB))
    use = z["keep"] & gab & np.isfinite(con)
    d = dict(sub=sub, N=len(code), n_kept_gabor=int((z["keep"] & gab).sum()), rep=rep)
    if read_answers:                                   # totals over ALL trials, for the polarity assert in run()
        d["totals"] = (int((rep[gab] == 1).sum()), int((rep[gab] == 0).sum()), int((rep[~gab] == 0).sum()), int((rep[~gab] == 1).sum()))
    if d["n_kept_gabor"] < MIN_TRIALS:
        return d
    w = (t >= WIN[0]) & (t <= WIN[1])
    pz = z["X"][:, list(z["ch"]).index(CHAN)].astype(float)
    y = pz[:, w].mean(1)
    med = np.median(y[use]); rsd = 1.4826 * np.median(np.abs(y[use] - med))
    d.update(code=code, gab=gab, use=use, side=np.array([GAB.get(c, 0) for c in code]) - 0.5, con=con, onset=onset,
             resp_t=z["resp_t"].astype(float), y_raw=y, y=np.clip(y, med - WINSOR * rsd, med + WINSOR * rsd),
             heog=z["heog"][:, w].mean(1).astype(float), veog=z["veog"][:, w].mean(1).astype(float),
             early=pz[:, (t >= EARLY[0]) & (t < EARLY[1])].mean(1))
    return d


def subjects():
    return sorted(f.stem for f in SRC.glob("sub-*.npz"))


# ------------------------------------------------------------------ measurement
def neighbours(d, rep, lag):
    """Valid history for each trial. The previous trial (file order, kept or not) must be within MAX_IOI s, have a
    response time, and a report that is not a false alarm. lag = -1: history is that trial's report (primary).
    lag = +1: the timing covariates still come from the previous trial, but `hist` is the NEXT trial's report
    (future control), which must be valid in the same way."""
    N = d["N"]; i = np.arange(N)
    prev_ok = np.zeros(N, bool); ioi = np.full(N, np.nan); rsi = np.full(N, np.nan)
    ioi[1:] = np.diff(d["onset"]); rsi[1:] = ioi[1:] - d["resp_t"][:-1]
    prev_ok[1:] = (ioi[1:] <= MAX_IOI) & np.isfinite(rsi[1:]) & (rsi[1:] > 0)
    j = np.clip(i + lag, 0, N - 1)
    fa = (~d["gab"]) & (rep == 1)
    nb_ok = (i + lag >= 0) & (i + lag < N) & (rep[j] >= 0) & ~fa[j]
    if lag > 0:
        nb_ok &= np.r_[prev_ok[1:], False]             # the next trial follows this one without a break
    return prev_ok & nb_ok, j, ioi, rsi


def design(d, rep, lag=-1, hist="binary", contrast=True, drift=True, early=True):
    """Rows: kept Gabor trials with a contrast, a report, and valid history. Columns: COLS (+ drift, + extras).
    seen = +-0.5; hist = +0.5 after a "not seen" report (unseen Gabor or catch correct rejection), -0.5 after "seen".
    The coefficient of seen x hist is the primary: (history effect on seen) - (history effect on unseen)."""
    ok, j, ioi, rsi = neighbours(d, rep, lag)
    rows = np.where(d["use"] & (rep >= 0) & ok)[0]
    s = rep[rows] - 0.5
    h = 0.5 - rep[j[rows]]
    cells = np.array([int((((s > 0) == a) & ((h > 0) == b)).sum()) for a in (True, False) for b in (True, False)])
    if cells.min() < MIN_CELL:
        return dict(ok=False, why=f"smallest seen x history cell {int(cells.min())} < {MIN_CELL}")
    side = d["side"][rows]
    lnc = np.log(d["con"][rows])
    for sd in (-0.5, 0.5):                              # contrast is taken within hemifield
        lnc[side == sd] -= lnc[side == sd].mean()
    c = lambda v: v - v.mean()
    X = [np.ones(len(rows)), s, h, s * h, side, lnc, s * lnc, c(np.log(ioi[rows])), c(np.log(rsi[rows])),
         c(d["heog"][rows]), c(d["veog"][rows]), c(d["early"][rows])]
    if not contrast:
        X[5], X[6] = None, None
    if not early:
        X[11] = None
    if drift:
        X += [np.cos(np.pi * k * (rows + 0.5) / d["N"]) for k in range(1, KDRIFT + 1)]
    col, extra = {}, {}
    if hist == "three":                                 # previous unseen Gabor and previous catch CR, each vs previous seen
        pc = (~d["gab"][j[rows]]).astype(float) * (h > 0)
        n_cr = (int(((pc > 0) & (s > 0)).sum()), int(((pc > 0) & (s < 0)).sum()))
        if min(n_cr) < MIN_CR_CELL:
            return dict(ok=False, why=f"trials after a catch correct rejection (seen, unseen) {n_cr} < {MIN_CR_CELL}")
        col, extra = dict(seen_x_prev_cr=len(X) + 1), dict(n_after_cr_seen=n_cr[0])
        X += [pc, s * pc]                               # with these in, seen x hist = previous unseen Gabor vs seen
    if hist == "run":                                   # run of consecutive "not seen" reports before this trial, capped at 3
        run = np.zeros(d["N"], int)
        ok1 = neighbours(d, rep, -1)[0]
        for i in range(1, d["N"]):
            if ok1[i] and rep[i - 1] == 0:
                run[i] = min(run[i - 1] + 1, 3)
        r = run[rows].astype(float)
        r[h > 0] -= r[h > 0].mean(); r[h < 0] = 0
        col = dict(seen_x_run=len(X) + 1)
        X += [r, s * r]
    keepc = [k for k, x in enumerate(X) if x is not None]
    X = np.stack([X[k] for k in keepc], 1)
    if np.linalg.matrix_rank(X) < X.shape[1]:
        return dict(ok=False, why="design not full rank")
    G = np.linalg.inv(X.T @ X)
    lc, seen_rows = np.log(d["con"][rows]), s > 0
    gap = float(np.mean([lc[seen_rows & (h > 0) & (side == sd)].mean() - lc[seen_rows & (h < 0) & (side == sd)].mean()
                         for sd in (-0.5, 0.5)]))
    return dict(ok=True, rows=rows, X=X, G=G, P=G @ X.T, s=s, h=h, cells=cells.tolist(), dlnc_seen=gap,
                col={k: keepc.index(v) for k, v in col.items()}, extra=extra)


def fit(D, y):
    """OLS on a design; returns coefficients and their standard errors."""
    b = D["P"] @ y
    r = y - D["X"] @ b
    s2 = float(r @ r) / (len(y) - D["X"].shape[1])
    return b, np.sqrt(s2 * np.diag(D["G"])), s2


def measure(d, rep, y=None, **kw):
    """One subject: di = seen x hist (primary, uV), pos = seen - unseen (the positivity, screen removed),
    d_seen / d_unseen = after-"not seen" minus after-"seen" within seen / within unseen trials."""
    D = design(d, rep, **kw)
    if not D["ok"]:
        return D
    b, se, s2 = fit(D, (d["y"] if y is None else y)[D["rows"]])
    G = D["G"]
    vs = s2 * (G[I_HIST, I_HIST] + G[I_INT, I_INT] / 4 + G[I_HIST, I_INT])
    vu = s2 * (G[I_HIST, I_HIST] + G[I_INT, I_INT] / 4 - G[I_HIST, I_INT])
    out = dict(ok=True, di=float(b[I_INT]), se=float(se[I_INT]), pos=float(b[I_POS]),
               d_seen=float(b[I_HIST] + b[I_INT] / 2), se_seen=float(np.sqrt(vs)),
               d_unseen=float(b[I_HIST] - b[I_INT] / 2), se_unseen=float(np.sqrt(vu)),
               cells=D["cells"], dlnc_seen=D["dlnc_seen"], **D["extra"])
    for k, c in D["col"].items():
        out[k], out["se_" + k] = float(b[c]), float(se[c])
    return out


# ------------------------------------------------------------------ group statistics and calls
def wgroup(x, se, rng, pos=None):
    """Precision-weighted group mean (weights 1/se^2), two-sided sign-flip p, bootstrap 95% and 90% CI over subjects.
    With pos: also the bootstrap 90% CI of (weighted mean x) / (weighted mean pos), same weights and resamples."""
    x, w = np.asarray(x, float), 1 / np.asarray(se, float) ** 2
    n = len(x)
    m = float((w * x).sum() / w.sum())
    sf = rng.choice([-1.0, 1.0], (NPERM, n))
    p = (1 + int((np.abs(sf @ (w * x)) >= abs((w * x).sum()) - 1e-12).sum())) / (1 + NPERM)
    I = rng.integers(0, n, (NBOOT, n))
    num, den = (w * x)[I].sum(1), w[I].sum(1)
    q = np.percentile(num / den, [2.5, 5, 95, 97.5])
    out = dict(mean=m, p=p, ci95=[float(q[0]), float(q[3])], ci90=[float(q[1]), float(q[2])], n=n,
               se=float(np.std(num / den, ddof=1)))
    if pos is not None:
        pw = (w * np.asarray(pos, float))
        r = np.percentile(num / pw[I].sum(1), [5, 95])
        out.update(ratio=float((w * x).sum() / pw.sum()), ratio_ci90=[float(r[0]), float(r[1])])
    return out


def sig(s):
    return s["p"] < 0.05 and (s["ci95"][0] > 0 or s["ci95"][1] < 0)


def decide(res, rng):
    """res: list of measure() outputs, one per eligible subject. Calls as in DESIGN section 5."""
    g = lambda k: np.array([r[k] for r in res])
    st = dict(di=wgroup(g("di"), g("se"), rng, pos=g("pos")), pos=wgroup(g("pos"), g("se"), rng))
    if len(res) < MIN_SUBJ:
        return "INCONCLUSIVE", st
    if sig(st["di"]):
        return ("MORE-AFTER-NO" if st["di"]["mean"] > 0 else "MORE-AFTER-SEEN"), st
    lo, hi = st["di"]["ratio_ci90"]
    if st["pos"]["ci95"][0] > 0 and -BOUND < lo and hi < BOUND:
        return "FIXED", st
    return "INCONCLUSIVE", st


# ------------------------------------------------------------------ modes
def measure_all(D, reps, **kw):
    res, excl = {}, {}
    for s, d in D.items():
        if "y" not in d:
            excl[s] = f"kept Gabor trials {d['n_kept_gabor']} < {MIN_TRIALS}"
            continue
        r = measure(d, reps[s], **kw)
        if r["ok"]:
            res[s] = r
        else:
            excl[s] = r["why"]
    return res, excl


def shift_reports(d, rep, k):
    """Circular shift of the report sequence against the EEG: Gabor reports move k Gabor trials on, catch reports
    the same fraction of the catch trials. Counts and streak structure are kept; trial alignment is broken."""
    out = rep.copy()
    g, c = np.where(d["gab"])[0], np.where(~d["gab"])[0]
    out[g] = np.roll(rep[g], k)
    out[c] = np.roll(rep[c], max(1, int(round(k * len(c) / len(g)))))
    return out


def summarise(D, reps, rng):
    res, excl = measure_all(D, reps)
    S = list(res); L = [res[s] for s in S]
    verdict, st = decide(L, rng) if L else ("INCONCLUSIVE", {})
    out = dict(n_eligible=len(S), excluded=excl, verdict=verdict, primary=st, bound=BOUND, tags=[])
    if len(S) < MIN_SUBJ:
        out["reason"] = f"fewer than {MIN_SUBJ} eligible subjects"
        return out
    g = lambda k, LL=L: np.array([r[k] for r in LL])
    sec = dict(d_seen=wgroup(g("d_seen"), g("se_seen"), rng), d_unseen=wgroup(g("d_unseen"), g("se_unseen"), rng),
               unweighted=wgroup(g("di"), np.ones(len(L)), rng, pos=g("pos")),
               mean_dlnc_seen_after_no_minus_after_seen=float(g("dlnc_seen").mean()),
               median_cells_seenNo_seenSeen_unseenNo_unseenSeen=np.median(np.array([r["cells"] for r in L]), 0).tolist())
    for name, kw in (("future_control", dict(lag=1)), ("no_contrast_terms", dict(contrast=False)), ("no_drift_terms", dict(drift=False)),
                     ("no_early_covariate", dict(early=False))):
        r2, _ = measure_all(D, reps, **kw)
        L2 = [r2[s] for s in r2]
        sec[name] = dict(n=len(L2), di=wgroup(g("di", L2), g("se", L2), rng, pos=g("pos", L2))) if len(L2) >= MIN_SUBJ else dict(n=len(L2))
    r3, _ = measure_all(D, reps, hist="three"); L3 = [r3[s] for s in r3]
    if len(L3) >= MIN_SUBJ:
        sec["three_cell"] = dict(n=len(L3), after_unseen_vs_seen=wgroup(g("di", L3), g("se", L3), rng),
                                 after_catch_cr_minus_after_unseen=wgroup(g("seen_x_prev_cr", L3), g("se_seen_x_prev_cr", L3), rng),
                                 median_seen_trials_after_cr=float(np.median(g("n_after_cr_seen", L3))))
    r4, _ = measure_all(D, reps, hist="run"); L4 = [r4[s] for s in r4]
    if len(L4) >= MIN_SUBJ:
        sec["run_length_slope_uV_per_extra_no"] = wgroup(g("seen_x_run", L4), g("se_seen_x_run", L4), rng)
    # circular-shift placebo: the same weighted statistic with the report sequence shifted >= MIN_SHIFT Gabor trials
    obs, null = st["di"]["mean"], []
    for _ in range(NSHIFT):
        sh = {}
        for s in S:
            ng = int(D[s]["gab"].sum())
            sh[s] = shift_reports(D[s], reps[s], int(rng.integers(MIN_SHIFT, ng - MIN_SHIFT + 1)))
        rs, _ = measure_all({s: D[s] for s in S}, sh)
        if len(rs) >= MIN_SUBJ:
            x = np.array([r["di"] for r in rs.values()]); w = 1 / np.array([r["se"] for r in rs.values()]) ** 2
            null.append(float((w * x).sum() / w.sum()))
    null = np.array(null)
    sec["shift_placebo"] = dict(n_shifts=len(null), p=float((1 + (np.abs(null) >= abs(obs)).sum()) / (1 + len(null))),
                                null_sd=float(null.std(ddof=1)), null_mean=float(null.mean()), signflip_se=st["di"]["se"])
    out["secondary"] = sec
    if verdict in ("MORE-AFTER-NO", "MORE-AFTER-SEEN"):
        same = lambda s2: sig(s2) and np.sign(s2["mean"]) == np.sign(obs)
        if sec["shift_placebo"]["p"] >= 0.05:
            out["tags"].append("circular-shift placebo not passed (autocorrelation not excluded)")
        if "di" in sec["future_control"] and same(sec["future_control"]["di"]):
            out["tags"].append("symmetric in time: the NEXT trial's report predicts it too (slow state, not the previous trial)")
        if not same(sec["d_seen"]):
            out["tags"].append("history effect on seen trials alone not significant (the difference leans on unseen trials)")
        if abs(st["di"]["ratio_ci90"][0]) < BOUND and abs(st["di"]["ratio_ci90"][1]) < BOUND:
            out["tags"].append("significant but within +-25% of the positivity")
    if sig(sec["d_unseen"]):
        out["tags"].append("general carry-over present: unseen trials also differ by history (not the positivity)")
    out["per_subject"] = res
    return out


def check():
    rng = np.random.default_rng(SEED + 1)
    D, reps = {}, {}
    for s in subjects():
        d = load(s, read_answers=False)                 # join asserted inside; rep is None
        assert d["rep"] is None
        D[s] = d
        if "y" in d:
            reps[s] = np.where(np.isfinite(d["resp_t"]), rng.integers(0, 2, d["N"]), -1)   # coin flip: NOT an answer
            reps[s][(~d["gab"]) & (reps[s] == 1) & (rng.random(d["N"]) < 0.9)] = 0         # catch: mostly "no"
            ok, _, ioi, rsi = neighbours(d, reps[s], -1)
            print(f"{s}: join ok; kept Gabor {d['n_kept_gabor']}; breaks (IOI > {MAX_IOI:.0f} s) {int((ioi > MAX_IOI).sum())}; "
                  f"median IOI {np.nanmedian(ioi):.2f} s; min response-to-stimulus {np.nanmin(rsi[ok]):.2f} s; "
                  f"winsorised {int((d['y'] != d['y_raw'])[d['use']].sum())}", flush=True)
        else:
            print(f"{s}: join ok; kept Gabor {d['n_kept_gabor']} (< {MIN_TRIALS}, excluded)", flush=True)
    global NSHIFT
    NSHIFT = 50                                          # the placebo loop is exercised, not estimated
    out = summarise(D, reps, rng)
    print("COIN-FLIP REPORTS (pipeline check only):", out["verdict"], "n", out["n_eligible"], "excluded", out["excluded"])
    for k in ("di", "pos"):
        v = out["primary"][k]; print(" ", k, round(v["mean"], 3), [round(c, 3) for c in v["ci95"]], "p", round(v["p"], 4), "group SE", round(v["se"], 3))
    sec = out["secondary"]
    print("  modulation ratio 90% CI", [round(c, 3) for c in out["primary"]["di"]["ratio_ci90"]], "(meaningless here: no positivity in coin-flip labels)")
    print("  median cells", sec["median_cells_seenNo_seenSeen_unseenNo_unseenSeen"], "| future control n", sec["future_control"]["n"],
          "| three-cell", "ok" if "three_cell" in sec else "absent", "| run slope", "ok" if "run_length_slope_uV_per_extra_no" in sec else "absent",
          "| shift placebo", {k: round(v, 3) for k, v in sec["shift_placebo"].items()}, "| tags", out["tags"])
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
    _sp = importlib.util.spec_from_file_location("r_kt", ROOT / "experiments" / "ds006171_r" / "killtest.py")
    RK = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(RK)
    rng = np.random.default_rng(SEED)
    D = {s: load(s, read_answers=True) for s in subjects()}
    for s, d in D.items():                            # answer polarity: 124 = "seen", 125 = "not seen". Assert only.
        assert d["totals"] == tuple(int(v) for v in RK.counts(s)), (s, "hit/miss/CR/FA totals differ from counts()")
    reps = {s: d["rep"] for s, d in D.items() if "y" in d}
    out = summarise(D, reps, rng)
    out["sha"] = {f: sha(ROOT / f) for f in FILES_SEALED}
    out["inputs_manifest_sha"] = sha(MANIFEST)
    out["reading"] = ("Primary = (after-no minus after-seen on seen trials) minus (the same on unseen trials) at Pz, 320-600 ms. "
                      "The report screen and any general carry-over from the previous trial are common to seen and unseen "
                      "trials and cancel. FIXED is a bound (within +-25% of the positivity), not identity. A latency shift "
                      "of the positivity is not separable from an amplitude change. See DESIGN.md section 8.")
    (HERE / "out").mkdir(exist_ok=True)
    json.dump(out, open(HERE / "out" / "result.json", "w"), indent=1)
    print(out["verdict"], out["tags"], {k: (round(v["mean"], 4), [round(c, 4) for c in v["ci95"]], v["p"]) for k, v in out["primary"].items()})


if __name__ == "__main__":
    {"check": check, "run": run, "manifest": lambda: (MANIFEST.write_text(manifest_text()), print("wrote", MANIFEST, sha(MANIFEST)))}[sys.argv[1]]()
