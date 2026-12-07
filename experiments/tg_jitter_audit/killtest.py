"""Round 20 #3 (TG square vs latency jitter, ds006171 no-cue): label-free kill test. DRAFT, not sealed.

    python -I killtest.py smoke              # 3 subjects, few runs, < 5 min -> out/killtest_smoke.json
    python -I killtest.py full [WORLD ...]   # NRUN runs per world -> out/kill_<world>.json (skips finished worlds)
    python -I killtest.py summary            # -> out/killtest.json, PASS / FAIL against DESIGN.md section 5

Reads out/prep/<sub>.npz (no seen/unseen identity in them) and each subject's behavioural COUNTS (hits, misses) from
ds006171_r/killtest.py `counts`. Kept Gabor trials are split at random into pseudo-seen and pseudo-unseen at those
counts; a known world is planted on the pseudo-seen trials; the pipeline of DESIGN.md section 3 (`subject()`, which
run.py is meant to import) is then run and the decision rule of section 4 applied.

Worlds (plant = AMP uV at Pz x a fixed Pz-centred scalp Gaussian x a time course; trial amplitude gamma, CV 0.5):
  S     plateau 320-600 ms, 40 ms ramps, onset SD 20 ms
  J     Gaussian FWHM 100 ms, latencies drawn so the trial average equals the S plateau
  SJ    the S plateau with onset SD 60 ms (must not be called JITTER)
  NULL  no plant
  S_cv0, S_cv100, S_abs30, J_cv0, J_cv100, J_abs30: truth with another amplitude law, read with the standard
        (CV 0.5) references only.
Not covered here: the ocular rival (M6). The npz files hold no EOG waveform, and pseudo-labels carry no ocular
difference by construction.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import csv, importlib.util, json, sys, time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from scipy.optimize import nnls  # noqa: E402
from scipy.signal import butter, filtfilt  # noqa: E402
from scipy.stats import rankdata, t as tdist  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREP = HERE / "out" / "prep"
RAW = ROOT / "datasets" / "local" / "r19_ds006171" / "files"
OUT = HERE / "out"

SEED = 20261208
GABOR = (11, 12, 21, 22)
AMP, DZ = 3.2, 1.67                 # uV at Pz, seen - unseen plateau (DESIGN section 5: label-free source); group dz
BLOCK = (0.300, 0.600)              # SQ block; also the window whose mean trains the M3 filter
AWIN = (0.250, 0.700)               # alignment and peak window
ANCHOR = 0.450                      # SPAN training time
SQ_MIN, SPAN_MIN = 0.80, 150.0
NPC, NPC_H = 20, 10                 # PCA components: all channels; one hemisphere (r_split)
FOLDS, HALVES = 5, 20
MAXLAG = 0.150                      # Woody lags (s)
LP_ALIGN, LP_PLANT = 8.0, 12.0      # Hz
W_MAIN, W_ALT = 0.100, (0.060, 0.150)
VARIANTS = {"cv50": (0.5, 0.0), "cv0": (0.0, 0.0), "cv100": (1.0, 0.0), "abs30": (0.5, 0.3)}   # (CV, share absent)
MIN_SEEN, MIN_UNSEEN, MIN_SUBJ = 60, 120, 24
NBOOT, D_J, D_S = 5000, 0.67, 0.33
MAIN = ["S", "J", "SJ", "NULL"]
TRUTH = [f"{k}_{v}" for k in ("S", "J") for v in ("cv0", "cv100", "abs30")]
NRUN, NTG = 100, 20                 # runs per world; the first NTG runs of a main world also do the TG measures

T = np.load(sorted(PREP.glob("sub-*.npz"))[0])["times"]
DT = float(T[1] - T[0])
BW = (T >= BLOCK[0] - 1e-9) & (T <= BLOCK[1] + 1e-9)
AWI = np.where((T >= AWIN[0] - 1e-9) & (T <= AWIN[1] + 1e-9))[0]
LAGS = np.arange(-int(MAXLAG / DT), int(MAXLAG / DT) + 1)
LIDX = AWI[None, :] + LAGS[:, None]
assert LIDX.min() >= 0 and LIDX.max() < len(T)
TGI = np.where((T >= -1e-9) & (T <= 0.8))[0][::2]            # TG grid, 31 ms steps
TT = T[TGI]
TGB = (TT >= BLOCK[0] - 1e-9) & (TT <= BLOCK[1] + 1e-9)
TAU = T[(T >= 0.10) & (T <= 0.90)]                           # latency grid of the reference deconvolution
FIT = T >= 0


def lp_op(fc):
    """Zero-phase low-pass as a matrix: filtered = y @ M.T for y (..., time)."""
    b, a = butter(2, fc / (0.5 / DT))
    return filtfilt(b, a, np.eye(len(T)), axis=0)


F_ALIGN, F_PLANT = lp_op(LP_ALIGN), lp_op(LP_PLANT)


def gauss(t, fwhm):
    return np.exp(-0.5 * (t / (fwhm / 2.3548)) ** 2)


def boxcar(t, on=0.320, off=0.600, ramp=0.040):
    return np.sin(np.pi / 2 * np.clip(np.minimum((t - on) / ramp, (off - t) / ramp), 0, 1)) ** 2


KMAT = {w: gauss(T[:, None] - TAU[None, :], w) for w in (W_MAIN,) + W_ALT}


def deconv(s, w):
    """Non-negative weights p over TAU with sum_k p_k g_w(t - TAU_k) ~ s(t), t >= 0."""
    return nnls(KMAT[w][FIT], s[FIT])[0]


def amps(rng, n, cv, absent):
    a = np.ones(n) if cv == 0 else rng.gamma(1 / cv ** 2, cv ** 2, n)
    if absent:
        a = a * (rng.random(n) >= absent) / (1 - absent)
    return a


# ---------------------------------------------------------------- pipeline (DESIGN section 3) -----------------------
def lw_lda(X1, X0):
    """Ledoit-Wolf shrinkage LDA; the filter is scaled to unit pooled within-class SD."""
    m1, m0 = X1.mean(0), X0.mean(0)
    Z = np.r_[X1 - m1, X0 - m0]
    n, p = Z.shape
    S = Z.T @ Z / n
    mu = np.trace(S) / p
    d2 = np.sum((S - mu * np.eye(p)) ** 2)
    b2 = min(d2, (np.sum(np.sum(Z ** 2, axis=1) ** 2) - n * np.sum(S ** 2)) / n ** 2)
    sh = b2 / d2 if d2 > 0 else 1.0
    w = np.linalg.solve(sh * mu * np.eye(p) + (1 - sh) * S, m1 - m0)
    w = w / np.sqrt(w @ S @ w)
    return w, -w @ (m1 + m0) / 2


def best_lag(y, tm):
    return LAGS[np.argmax(y[:, LIDX] @ tm, axis=1)]


def shift(y, lag):
    """y_i(t) -> y_i(t + lag_i) along the last axis (edge samples repeated)."""
    idx = np.clip(np.arange(y.shape[-1])[None, :] + lag[:, None], 0, y.shape[-1] - 1)
    return np.take_along_axis(y, idx if y.ndim == 2 else idx[:, None, :], axis=-1)


def woody(y1, y0):
    """Templates from training trials: single pass (matched filter) and after 3 Woody iterations. The template is the
    class-1 minus class-0 average, demeaned over AWIN; each update re-aligns both classes, so alignment to noise
    cancels in the difference."""
    tm = (y1.mean(0) - y0.mean(0))[AWI]
    tm0 = tm = tm - tm.mean()
    for _ in range(3):
        tm = (shift(y1, best_lag(y1, tm)).mean(0) - shift(y0, best_lag(y0, tm)).mean(0))[AWI]
        tm = tm - tm.mean()
    return tm0, tm


def tg_fold(X1, X0, tr1, tr0, dec1, dec0):
    Z1, Z0 = X1[:, :, TGI], X0[:, :, TGI]
    for i in range(len(TGI)):
        w, b = lw_lda(Z1[tr1, :, i], Z0[tr0, :, i])
        dec1[~tr1, i, :] = np.einsum("nkt,k->nt", Z1[~tr1], w) + b
        dec0[~tr0, i, :] = np.einsum("nkt,k->nt", Z0[~tr0], w) + b


def auc_of(d1, d0):
    r = rankdata(np.r_[d1, d0], axis=0)
    n1, n0 = len(d1), len(d0)
    return (r[:n1].sum(0) - n1 * (n1 + 1) / 2) / (n1 * n0)


def halving(Xs, Xu, seed, refs, tg=False):
    """One random halving. Xs, Xu: (trials, components, time) of the class-1 and class-0 trials.
    refs: names of the reference sets to build ("S_<variant>", "J_<variant>", "J_w60", "J_w150"); "obs" is always run.
    Returns G (Woody and single-pass) per set, tau-hat of the class-1 held-out trials for obs and S_cv50, and (tg) the
    TG AUC matrices before and after alignment for obs, S_cv50, J_cv50.
    Every random number that does not depend on the data is drawn first, so the same seed gives the same halves,
    folds and amplitudes in another channel space (r_split)."""
    rng = np.random.default_rng(seed)
    nh = len(Xu) // 2
    pu = rng.permutation(len(Xu))
    A, B = Xu[pu[:nh]], Xu[pu[nh:2 * nh]]
    ns = min(nh, len(Xs))
    S, A = Xs[rng.permutation(len(Xs))[:ns]], A[:ns]
    f1, f0 = rng.permutation(np.arange(ns) % FOLDS), rng.permutation(np.arange(nh) % FOLDS)
    a = {v: amps(rng, ns, *VARIANTS[v]) for v in VARIANTS}
    u = {r: rng.random((2, ns)) for r in ("J_cv50", "J_cv0", "J_cv100", "J_abs30", "J_w60", "J_w150")}
    names = ["obs"] + list(refs)
    acc = {k: np.zeros((2, 3, len(T))) for k in names}        # [class, (unaligned, Woody, single pass), time] sums
    tau = {k: np.zeros(ns) for k in names if k in ("obs", "S_cv50")}
    tgs = [k for k in ("obs", "S_cv50", "J_cv50") if k in names] if tg else []
    dec = {(k, j): (np.zeros((ns, len(TGI), len(TGI))), np.zeros((nh, len(TGI), len(TGI)))) for k in tgs for j in (0, 1)}
    for f in range(FOLDS):
        tr1, tr0 = f1 != f, f0 != f
        D = (S[tr1].mean(0) - B[tr0].mean(0)) @ F_PLANT.T      # training-fold difference ERP, 12 Hz low-pass
        if any(k.startswith("J") for k in names):
            P0 = D[:, BW].mean(1)
            s0 = P0 @ D / max(P0 @ P0, 1e-12)
            P = D[:, AWI[np.argmax(s0[AWI])]]                  # difference topography at the projected peak
            s = P @ D / max(P @ P, 1e-12)
            pw = {w: deconv(s, w) for w in ((W_MAIN,) + W_ALT if "J_w60" in names else (W_MAIN,))}
        for k in names:
            if k == "obs":
                X1 = S
            elif k.startswith("S_"):
                X1 = A + a[k[2:]][:, None, None] * D[None]
            else:
                w = {"J_w60": W_ALT[0], "J_w150": W_ALT[1]}.get(k, W_MAIN)
                p = pw[w]
                c = p.sum()
                if c > 0:
                    lat = TAU[np.minimum(np.searchsorted(np.cumsum(p) / c, u[k][0]), len(TAU) - 1)] + (u[k][1] - 0.5) * DT
                    av = a[k[2:]] if k[2:] in a else a["cv50"]
                    X1 = A + (av * c)[:, None, None] * P[None, :, None] * gauss(T[None, :] - lat[:, None], w)[:, None, :]
                else:
                    X1 = A
            wv, _ = lw_lda(X1[tr1][:, :, BW].mean(2), B[tr0][:, :, BW].mean(2))
            y1, y0 = (X1 @ F_ALIGN.T).transpose(0, 2, 1) @ wv, (B @ F_ALIGN.T).transpose(0, 2, 1) @ wv
            tm0, tm = woody(y1[tr1], y0[tr0])
            l1, l0 = best_lag(y1, tm), best_lag(y0, tm)        # label-blind; held-out trials are used below
            for c_, y, te, l in ((0, y1, ~tr1, l1), (1, y0, ~tr0, l0)):
                acc[k][c_, 0] += y[te].sum(0)
                acc[k][c_, 1] += shift(y[te], l[te]).sum(0)
                acc[k][c_, 2] += shift(y[te], best_lag(y[te], tm0)).sum(0)
            if k in tau:
                tau[k][~tr1] = l1[~tr1]
            if k in tgs:
                tg_fold(X1, B, tr1, tr0, *dec[k, 0])
                tg_fold(shift(X1, l1), shift(B, l0), tr1, tr0, *dec[k, 1])   # training trials aligned in-sample
    G = {}
    for k in names:
        d = acc[k][0] / ns - acc[k][1] / nh
        pk = d[:, AWI].max(axis=1)
        G[k] = (pk[1] / pk[0], pk[2] / pk[0]) if pk[0] > 1e-9 else (np.nan, np.nan)
    return dict(G=G, tau=tau, auc={kj: auc_of(*dec[kj]) for kj in dec})


ALLREFS = [f"{k}_{v}" for k in ("S", "J") for v in VARIANTS] + ["J_w60", "J_w150"]


def subject(Xs, Xu, XsL, XuL, XsR, XuR, rng, refs=ALLREFS, tg=False, halves=HALVES):
    """The per-subject pipeline: `halves` random halvings, averaged. Xs/Xu in the all-channel PCA space, the L and R
    pairs in the hemisphere PCA spaces (same trial order)."""
    G, rs, auc = [], [], []
    for seed in rng.integers(0, 2 ** 62, halves):
        h = halving(Xs, Xu, seed, refs, tg)
        hl, hr = halving(XsL, XuL, seed, ["S_cv50"]), halving(XsR, XuR, seed, ["S_cv50"])
        r = {k: (np.corrcoef(hl["tau"][k], hr["tau"][k])[0, 1] if hl["tau"][k].std() > 0 and hr["tau"][k].std() > 0
                 else 0.0) for k in ("obs", "S_cv50")}
        G.append(h["G"]); rs.append(r["obs"] - r["S_cv50"]); auc.append(h["auc"])
    with np.errstate(invalid="ignore"), __import__("warnings").catch_warnings():
        __import__("warnings").simplefilter("ignore")
        out = dict(G={k: np.nanmean([g[k] for g in G], axis=0) for k in G[0]}, r_split=float(np.mean(rs)))
    out["auc"] = {kj: np.mean([x[kj] for x in auc], axis=0) for kj in auc[0]} if tg else {}
    return out


# ---------------------------------------------------------------- group measures and the call (section 4) -----------
def sq_span(aucs):
    """aucs: (subjects, train, test). Group SQ over the block and SPAN (ms) around the ANCHOR training time."""
    m = aucs.mean(0) - 0.5
    dg = np.diag(m)[TGB].mean()
    sq = float(m[np.ix_(TGB, TGB)].mean() / dg) if dg > 0 else float("nan")
    n = len(aucs)
    ti = int(np.argmin(np.abs(TT - ANCHOR)))
    with np.errstate(divide="ignore", invalid="ignore"):
        tv = (aucs[:, ti, :] - 0.5).mean(0) / (aucs[:, ti, :].std(0, ddof=1) / np.sqrt(n))
    tc = tdist.ppf(0.95, n - 1)
    lo = hi = ti
    if not tv[ti] > tc:
        return sq, 0.0
    while lo > 0 and tv[lo - 1] > tc:
        lo -= 1
    while hi < len(TT) - 1 and tv[hi + 1] > tc:
        hi += 1
    return sq, float((TT[hi] - TT[lo]) * 1000 + 2000 * DT)


def boot_ratio(num, den, rng):
    ok = np.isfinite(num) & np.isfinite(den)
    num, den = num[ok], den[ok]
    I = rng.integers(0, len(num), (NBOOT, len(num)))
    dn = den[I].mean(1)
    with np.errstate(divide="ignore", invalid="ignore"):
        r = num[I].mean(1) / dn
        lo, hi = np.nanpercentile(r, [2.5, 97.5])
        est = num.mean() / den.mean()
    return dict(d=float(est), lo=float(lo), hi=float(hi), den_lo=float(np.percentile(dn, 2.5)))


def group(res, rng, variants):
    """res: list of subject() outputs. Returns the measures and the call. `call_d` skips the TG gates (square, J
    reference square, delta-SQ agreement); `call` (TG runs only) applies them."""
    g = lambda k, j=0: np.array([r["G"][k][j] for r in res])
    m = dict(n=len(res), G_obs=float(np.nanmean(g("obs"))), G_S=float(np.nanmean(g("S_cv50"))),
             G_J=float(np.nanmean(g("J_cv50"))), D={})
    for v in variants:
        m["D"][v] = boot_ratio(g("obs") - g(f"S_{v}"), g(f"J_{v}") - g(f"S_{v}"), rng)
    m["D_single_pass"] = boot_ratio(g("obs", 1) - g("S_cv50", 1), g("J_cv50", 1) - g("S_cv50", 1), rng)
    for k in ("J_w60", "J_w150"):
        if k in res[0]["G"]:
            m["D_" + k[2:]] = boot_ratio(g("obs") - g("S_cv50"), g(k) - g("S_cv50"), rng)
    rs = np.array([r["r_split"] for r in res])
    b = rs[rng.integers(0, len(rs), (NBOOT, len(rs)))].mean(1)
    m["r_split"] = dict(mean=float(rs.mean()), lo=float(np.percentile(b, 2.5)), hi=float(np.percentile(b, 97.5)))
    D = m["D"].values()
    if not all(x["den_lo"] > 0 for x in D):
        cd = "INCONCLUSIVE (method blind)"
    elif all(x["lo"] >= D_J for x in D):
        cd = "JITTER" if m["r_split"]["lo"] > 0 else "INCONCLUSIVE"
    elif all(x["hi"] <= D_S for x in D):
        cd = "SURVIVES"
    else:
        cd = "INCONCLUSIVE"
    m["call_d"] = cd
    if res[0]["auc"]:
        q = {(k, j): sq_span(np.array([r["auc"][k, j] for r in res])) for (k, j) in res[0]["auc"]}
        m["SQ"] = {f"{k}{'_aligned' if j else ''}": q[k, j][0] for k, j in q}
        m["SPAN"] = {f"{k}{'_aligned' if j else ''}": q[k, j][1] for k, j in q}
        dsq = {k: q[k, 0][0] - q[k, 1][0] for k in ("obs", "S_cv50", "J_cv50")}
        den = dsq["J_cv50"] - dsq["S_cv50"]
        m["D_SQ"] = float((dsq["obs"] - dsq["S_cv50"]) / den) if den > 0 else float("nan")   # nan: no agreement
        square = lambda k: q[k, 0][0] >= SQ_MIN and q[k, 0][1] >= SPAN_MIN
        if not square("obs"):
            c = "NO SQUARE"
        elif cd == "JITTER":
            c = "JITTER" if square("J_cv50") and m["D_SQ"] > 0.5 else "INCONCLUSIVE"
        elif cd == "SURVIVES":
            c = "SURVIVES" if m["D_SQ"] < 0.5 else "INCONCLUSIVE"
        else:
            c = cd
        m["call"] = c
    return m


# ---------------------------------------------------------------- data and planted worlds ---------------------------
def counts_fn():
    sp = importlib.util.spec_from_file_location("ds006171_r_killtest", ROOT / "experiments" / "ds006171_r" / "killtest.py")
    mod = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(mod)
    return mod.counts


def pca(X, k):
    Z = X.transpose(0, 2, 1).reshape(-1, X.shape[1])
    Z = Z - Z.mean(0)
    return np.linalg.eigh(Z.T @ Z)[1][:, ::-1][:, :k]


def load(sub, counts):
    """Kept Gabor trials in three label-blind PCA spaces (fit on every kept trial of the subject, before any plant),
    the Pz-centred topography in each space, and the pseudo-label counts."""
    z = np.load(PREP / f"{sub}.npz")
    ch = [str(c) for c in z["ch"]]
    pos = {r["name"]: (float(r["x"]), float(r["y"]), float(r["z"])) for r in
           csv.DictReader(open(RAW / sub / "eeg" / f"{sub}_electrodes.tsv"), delimiter="\t") if r["name"] in ch}
    xyz = np.array([pos[c] for c in ch])                       # mm; x anterior, y left
    topo = np.exp(-0.5 * (np.linalg.norm(xyz - xyz[ch.index("Pz")], axis=1) / 40.0) ** 2)
    topo -= topo.mean()                                        # the data are average-referenced
    topo /= topo[ch.index("Pz")]
    keep = z["keep"]
    g = keep & np.isin(z["code"], GABOR)
    h, m, _, _ = counts(sub)
    n = int(g.sum())
    nseen = int(round(n * h / (h + m)))
    d = dict(sub=sub, n=n, nseen=nseen, nunseen=n - nseen)
    if nseen < MIN_SEEN or n - nseen < MIN_UNSEEN:
        return d
    Xk = z["X"][keep].astype(np.float64)
    gi = g[keep]
    d["pz_var"] = float(np.var(Xk[gi][:, ch.index("Pz")][:, (T >= 0.32) & (T <= 0.6)].mean(1), ddof=1))
    sel = {"A": np.arange(len(ch)), "L": np.where(xyz[:, 1] > 5)[0], "R": np.where(xyz[:, 1] < -5)[0]}
    for key, idx in sel.items():
        V = pca(Xk[:, idx], NPC if key == "A" else NPC_H)
        d["X" + key] = np.einsum("nct,ck->nkt", Xk[gi][:, idx], V)
        d["P" + key] = V.T @ topo[idx]
    d["retained"] = float(np.linalg.norm(d["PA"]) / np.linalg.norm(topo))
    return d


def world_tc(world, n, rng):
    """Time courses (n, time) of the plant on pseudo-seen trials, trial amplitude included."""
    kind, _, var = world.partition("_")
    a = amps(rng, n, *VARIANTS[var or "cv50"])
    if kind == "NULL":
        return np.zeros((n, len(T)))
    if kind in ("S", "SJ"):
        tc = boxcar(T[None, :] - rng.normal(0, 0.020 if kind == "S" else 0.060, n)[:, None])
    else:
        c = WORLD_J.sum()
        lat = TAU[rng.choice(len(TAU), n, p=WORLD_J / c)] + (rng.random(n) - 0.5) * DT
        tc = c * gauss(T[None, :] - lat[:, None], W_MAIN)
    return a[:, None] * tc


WORLD_J = deconv(boxcar(T[None, :] - np.random.default_rng(1).normal(0, 0.020, 20000)[:, None]).mean(0), W_MAIN)


def run(world, i, subs, sd_true, tg, halves):
    rng = np.random.default_rng([SEED, (MAIN + TRUTH).index(world), i])
    main = world in MAIN
    refs = ALLREFS if main else ["S_cv50", "J_cv50"]
    res = []
    for d in subs:
        p = rng.permutation(d["n"])
        si, ui = p[:d["nseen"]], p[d["nseen"]:]
        tc = rng.normal(AMP, sd_true) * world_tc(world, len(si), rng)
        X = {k: (d["X" + k][si] + d["P" + k][None, :, None] * tc[:, None, :], d["X" + k][ui]) for k in "ALR"}
        res.append(subject(*X["A"], *X["L"], *X["R"], rng, refs, tg, halves))
    m = group(res, rng, list(VARIANTS) if main else ["cv50"])
    m.update(world=world, run=i)
    return m


def setup(nsub=None):
    counts = counts_fn()
    subs = []
    for f in sorted(PREP.glob("sub-*.npz")):
        d = load(f.stem, counts)
        if "XA" in d:
            subs.append(d)
        if nsub and len(subs) == nsub:
            break
    # between-subject SD of the true amplitude so that true + sampling variance gives the group dz
    v = np.mean([d["pz_var"] * (1 / d["nseen"] + 1 / d["nunseen"]) for d in subs])
    sd_true = float(np.sqrt(max(0.0, (AMP / DZ) ** 2 - v)))
    return subs, sd_true, float(np.sqrt(v))


def shares(runs, key):
    c = [r[key] for r in runs if key in r]
    return {k: round(c.count(k) / len(c), 3) for k in sorted(set(c))} if c else {}


def smoke():
    t0 = time.time()
    subs, sd_true, samp = setup(3)
    print(f"smoke: {len(subs)} subjects {[d['sub'] for d in subs]}, pseudo-seen/unseen "
          f"{[(d['nseen'], d['nunseen']) for d in subs]}, plant retained by {NPC} PCs "
          f"{[round(d['retained'], 2) for d in subs]}", flush=True)
    print(f"AMP {AMP} uV, sd_true {sd_true:.2f}, sampling sd {samp:.2f}; load {time.time() - t0:.0f} s", flush=True)
    out, HV = {}, 4
    for world in MAIN + ["J_abs30"]:
        runs = []
        for i in range(2):
            t = time.time()
            m = run(world, i, subs, sd_true, tg=(i == 0 and world in MAIN), halves=HV)
            m["seconds"] = round(time.time() - t, 1)
            runs.append(m)
            D = m["D"]["cv50"]
            print(f"{world:8s} run {i} {m['seconds']:5.1f} s  G obs/S/J {m['G_obs']:.2f}/{m['G_S']:.2f}/{m['G_J']:.2f}  "
                  f"D {D['d']:+.2f} [{D['lo']:+.2f}, {D['hi']:+.2f}]  r_split {m['r_split']['mean']:+.3f}  "
                  f"call_d {m['call_d']}" + (f"  SQ {m['SQ']['obs']:.2f} SPAN {m['SPAN']['obs']:.0f}  "
                                             f"SQ_J {m['SQ']['J_cv50']:.2f}  D_SQ {m['D_SQ']:.2f}  call {m['call']}"
                                             if "call" in m else ""), flush=True)
        out[world] = runs
    per = lambda w, i: out[w][i]["seconds"] / (len(subs) * HV)          # s per subject-halving
    est = (len(MAIN) * (NTG * per("S", 0) + (NRUN - NTG) * per("S", 1)) + len(TRUTH) * NRUN * per("J_abs30", 1))
    print(f"total {time.time() - t0:.0f} s. Per subject-halving: TG run {per('S', 0):.2f} s, main run {per('S', 1):.2f} s, "
          f"truth-variant run {per('J_abs30', 1):.2f} s. Full kill test at {MIN_SUBJ} subjects x {HALVES} halvings: "
          f"about {est * MIN_SUBJ * HALVES / 3600:.1f} h on one process.", flush=True)
    OUT.mkdir(exist_ok=True)
    json.dump(out, open(OUT / "killtest_smoke.json", "w"), indent=1)


def full(worlds):
    subs, sd_true, samp = setup()
    print(f"{len(subs)} subjects qualify; sd_true {sd_true:.2f}, sampling sd {samp:.2f}", flush=True)
    if len(subs) < MIN_SUBJ:
        sys.exit(f"fewer than {MIN_SUBJ} subjects: not run")
    for world in worlds or MAIN + TRUTH:
        f = OUT / f"kill_{world}.json"
        if f.exists():
            continue
        t, runs = time.time(), []
        for i in range(NRUN):
            runs.append(run(world, i, subs, sd_true, tg=(world in MAIN and i < NTG), halves=HALVES))
            print(world, i, runs[-1]["call_d"], runs[-1].get("call", ""), round(time.time() - t), "s", flush=True)
        f.with_suffix(".tmp").write_text(json.dumps(dict(world=world, n_sub=len(subs), amp=AMP, sd_true=sd_true, runs=runs)))
        f.with_suffix(".tmp").rename(f)


def summary():
    R = {w: json.loads((OUT / f"kill_{w}.json").read_text())["runs"] for w in MAIN + TRUTH}
    s = {w: dict(call_d=shares(R[w], "call_d"), call_tg_runs=shares(R[w], "call")) for w in R}
    d = lambda w, k: s[w]["call_d"].get(k, 0.0)
    f = lambda w, k: s[w]["call_tg_runs"].get(k, 0.0)
    req = {
        "S called SURVIVES >= 0.80 (all runs, and the TG runs)": d("S", "SURVIVES") >= 0.80 and f("S", "SURVIVES") >= 0.80,
        "J called JITTER >= 0.80 (all runs, and the TG runs)": d("J", "JITTER") >= 0.80 and f("J", "JITTER") >= 0.80,
        "S called JITTER <= 0.05": max(d("S", "JITTER"), f("S", "JITTER")) <= 0.05,
        "J called SURVIVES <= 0.05": max(d("J", "SURVIVES"), f("J", "SURVIVES")) <= 0.05,
        "SJ called JITTER <= 0.05": max(d("SJ", "JITTER"), f("SJ", "JITTER")) <= 0.05,
        "NULL called anything but NO SQUARE <= 0.05 (TG runs)": 1 - f("NULL", "NO SQUARE") <= 0.05,
        "truth variants: wrong calls <= 0.05": all(d(w, "JITTER" if w[0] == "S" else "SURVIVES") <= 0.05 for w in TRUTH),
    }
    out = dict(shares=s, requirements=req, PASS=bool(all(req.values())))
    (OUT / "killtest.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    print("KILLTEST", "PASS" if out["PASS"] else "FAIL")


if __name__ == "__main__":
    a = sys.argv[1:]
    {"smoke": smoke, "summary": summary, "full": lambda: full(a[1:])}[a[0]]()
