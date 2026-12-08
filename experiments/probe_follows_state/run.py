"""Round 26 #3: does the early response to an always-heard probe sound follow the local heard rate of threshold sounds?
DRAFT, not sealed. Design: DESIGN.md. Spec: experiments/rules/round26_draft.md, study 3, and coordinator ruling 5.

    nice -n 20 .venv/bin/python -I experiments/probe_follows_state/run.py check     # label-free: structure, anchors by stimulus code, null-world arithmetic, one permuted pass
    nice -n 20 .venv/bin/python -I experiments/probe_follows_state/run.py manifest  # label-free, before sealing: writes inputs_manifest.txt
    nice -n 20 .venv/bin/python -I experiments/probe_follows_state/run.py run       # sealed only: pairs the real local heard rate with the real probe response -> out/result.json

Data (both on disk, both CC BY 4.0, nothing redistributed):
  AAN4     Eklund, Gerdfeldter & Wiens 2019, figshare 10.17045/sthlmuni.8281406. Label-blind prep of the raw EEG:
           experiments/aan4_state_audit/prep.py (imported, unchanged; its saved 15-channel wave is read here).
  Sergent  Sergent et al. 2021 decoder outputs, datasets/local/sergent2021_decoded. File list, window mean and the
           no-sound SD unit: experiments/false_alarm_late/run.py (imported, unchanged).
The data files are untrusted: text logs are split and int()-ed, .npz files are read with numpy (no pickle), nothing in a
data directory is executed or imported.

Where an answer may meet EEG:
  aan4_probe(), serg_probe()   EEG and stimulus codes only. No answer column is indexed.
  aan4_rates(), serg_state()   answers only (behaviour with behaviour). No EEG is loaded.
  permuted()                   the local-rate vector with its set (AAN4) or block (Sergent) order drawn uniformly at
                               random: the only form in which real rates reach real EEG in `check` and in killtest.py.
  run()                        the only place the real local rate is paired with the real probe response. The real S
                               and every real secondary are computed nowhere else.
"""
import hashlib, importlib.util, json, sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "out"
MANIFEST = HERE / "inputs_manifest.txt"
REUSED = [ROOT / "experiments" / "aan4_state_audit" / "prep.py", ROOT / "experiments" / "false_report_drift" / "run.py",
          ROOT / "experiments" / "false_alarm_late" / "run.py"]


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


P = _load(REUSED[0], "aan4_state_audit_prep")      # AAN4 paths, subject list; loads the behaviour-log text reader as P.B
B = P.B
F = _load(REUSED[2], "false_alarm_late_run")       # Sergent file list, window mean, no-sound SD unit

FILES_SEALED = ["experiments/probe_follows_state/DESIGN.md", "experiments/probe_follows_state/run.py",
                "experiments/probe_follows_state/killtest.py", "experiments/probe_follows_state/out/killtest.json",
                "experiments/probe_follows_state/inputs_manifest.txt", "experiments/aan4_state_audit/prep.py",
                "experiments/aan4_state_audit/DATA.md", "experiments/false_report_drift/run.py",
                "experiments/false_alarm_late/run.py"]
CODE = ["experiments/probe_follows_state/run.py", "experiments/probe_follows_state/killtest.py"] + [
    f.relative_to(ROOT).as_posix() for f in REUSED]            # hashed into killtest.json; run() needs them unchanged

# ---- fixed by the spec
A_WIN, A_LATE, A_N1 = (0.08, 0.26), (0.35, 0.55), (0.08, 0.14)   # s; strict inequalities, as in prep.py
A_GAIN = -2.4          # uV per unit of local heard rate: 1 gain-world unit in AAN4. The audible-tone response at 80-260 ms
                       # is NEGATIVE (-4.43 uV against no tone), so "larger response when more is heard" is a negative slope.
S_GAIN = 0.47          # no-sound SD units per unit of block heard state: 1 gain-world unit in Sergent (output is positive)
S_LEVELS = (2, 3, 4, 5)   # authors' level codes for -13 to -7 dB: the threshold sounds whose answers make the state
S_CUT = 3              # the authors' "heard" criterion: audibility >= 3 of 10
# ---- fixed here (DESIGN.md section 4): scales of the interval-only secondaries, by proportional gain
A_GAIN_LATE = +2.4 * 2.20 / 4.43       # +1.19 uV per unit (the late response is positive)
A_GAIN_N1 = -2.4 * 3.86 / 4.43         # -2.09 uV per unit
S_GAIN_LATE = 0.47 * 2.12 / 1.10       # 0.906 SD units per unit
MIN_PROBES = 20        # kept probe trials a subject needs
MIN_BEFORE_A, MIN_BEFORE_S = 4, 8      # threshold sounds before the probe needed by the before-only rate
FLOOR = 60             # of 70 subjects, else INCONCLUSIVE
SEED = 20270103


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def input_files():
    logs = [B.LOGS / f"fp{s:02d}" / f"AAN4_fp{s:02d}.txt" for s in P.SUBJECTS]
    return ([ROOT / "experiments" / "rules" / "evidence.py"] + logs + [P.PREP / f"fp{s:02d}.npz" for s in P.SUBJECTS]
            + [P.AUTH / "bad_trials" / f"fp{s:02d}.txt" for s in P.SUBJECTS] + F.subject_files())


def manifest_text():
    return "".join(f"{sha(f)}  {f.relative_to(ROOT).as_posix()}\n" for f in input_files())


# ------------------------------------------------------------------ AAN4
def aan4_design(s):
    """Label-free: stimulus codes for the 600 trials; 6 blocks of 10 sets of 10 trials (8 threshold, 1 audible, 1 no tone)."""
    f = B.LOGS / f"fp{s:02d}" / f"AAN4_fp{s:02d}.txt"
    R = np.array([[int(x) for x in r] for r in B.rows(f, ("trial", "block", "cond"))])
    if list(R[:, 0]) != list(range(1, 601)) or list(R[:, 1]) != [1 + i // 100 for i in range(600)]:
        raise RuntimeError(f"fp{s:02d}: trial / block columns are not 1..600 in six blocks of 100")
    c = R[:, 2].reshape(60, 10)
    if not (((c == 0).sum(1) == 8).all() and ((c == 1).sum(1) == 1).all() and ((c == 2).sum(1) == 1).all()):
        raise RuntimeError(f"fp{s:02d}: a set of 10 trials is not 8 threshold + 1 audible + 1 no tone")
    return R[:, 2]


def _win(wave, t, w):
    return wave[:, (t > w[0]) & (t < w[1])].astype(float).mean(1)


def aan4_probe(s):
    """Label-free. One row per set (60, in order): the set's audible-tone (probe) response in three windows (uV), whether
    the trial is kept (authors' blind rejection list), block 0-5, the probe's trial index inside its block 0-99; and the
    subject's kept no-tone trials in the primary window."""
    z = np.load(P.PREP / f"fp{s:02d}.npz")
    cond = aan4_design(s)
    if not np.array_equal(z["cond"], cond) or z["wave"].shape[0] != 600 or not np.all(np.isfinite(z["wave"])):
        raise RuntimeError(f"fp{s:02d}: prep file does not match the log's stimulus codes")
    t, keep = z["times"], z["keep"].astype(bool)
    i = np.flatnonzero(cond == 1)
    if not np.array_equal(i // 10, np.arange(60)):
        raise RuntimeError(f"fp{s:02d}: not one audible tone per set")
    w = z["wave"]
    return dict(y=_win(w[i], t, A_WIN), y_late=_win(w[i], t, A_LATE), y_n1=_win(w[i], t, A_N1), keep=keep[i],
                grp=i // 100, pos=(i % 100).astype(float), trial=i,
                no=_win(w[(cond == 2) & keep], t, A_WIN), no_late=_win(w[(cond == 2) & keep], t, A_LATE))


def aan4_answers(s):
    """READS ANSWERS (no EEG). `aware` (1 heard, 0 not heard) for the 600 trials, checked against the key press
    (copied from experiments/aan4_state_audit/run.py)."""
    f = B.LOGS / f"fp{s:02d}" / f"AAN4_fp{s:02d}.txt"
    R = np.array([[int(x) for x in r] for r in B.rows(f, ("gonogo", "pressed", "aware"))])
    go, pr, aw = R[:, 0], R[:, 1], R[:, 2]
    if set(aw) - {0, 1} or set(pr) - {0, 1}:
        raise RuntimeError(f"fp{s:02d}: unexpected answer codes")
    same = [bool((aw[go == g] == pr[go == g]).all()) for g in (0, 1)]
    flip = [bool((aw[go == g] == 1 - pr[go == g]).all()) for g in (0, 1)]
    if not ((same[0] and flip[1]) or (same[1] and flip[0])):
        raise RuntimeError(f"fp{s:02d}: `aware` is not press / no-press by instruction")
    return aw


def local_rate(c):
    """c: (..., 60) heard counts per set of 8 threshold tones. The local heard rate of each set: its own set and one set
    either side, inside the block (24 tones; 16 at a block's first and last set; mean 22.4)."""
    c = np.asarray(c, float).reshape(c.shape[:-1] + (6, 10))
    tot, n = c.copy(), np.full(10, 8.0)
    tot[..., 1:] += c[..., :-1]; tot[..., :-1] += c[..., 1:]
    n[1:] += 8; n[:-1] += 8
    return (tot / n).reshape(c.shape[:-2] + (60,))


def aan4_rates(s):
    """READS ANSWERS (no EEG). Per set: x = local heard rate (3 sets); xb = heard rate of the threshold tones that come
    before the set's probe, from the start of the previous set, inside the block (nan under MIN_BEFORE_A tones); c = heard
    count of the set's 8 tones. Rejected EEG trials count: an answer is an answer."""
    cond, aw = aan4_design(s), aan4_answers(s)
    thr = cond == 0
    c = (aw * thr).reshape(60, 10).sum(1)
    xb = np.full(60, np.nan)
    for j, i in enumerate(np.flatnonzero(cond == 1)):
        lo = max(i // 100 * 100, (j - 1) * 10)
        m = thr[lo:i]
        if m.sum() >= MIN_BEFORE_A:
            xb[j] = aw[lo:i][m].mean()
    return dict(x=local_rate(c), xb=xb, c=c, n_heard=int(aw[thr].sum()), n_thr=int(thr.sum()),
                rates=[float(aw[cond == k].mean()) for k in (2, 0, 1)])


# ------------------------------------------------------------------ Sergent
def serg_probe(f):
    """Label-free (columns block, level, first timing column; never columns 3-5). One row per -5 dB (probe) trial in
    time order: early and late decoder output in no-sound SD units, block 0-19; plus the block and level of every trial."""
    d = np.load(f)
    T = d["trialinfo"][:, [0, 1, 6]]
    block, level, tt = T[:, 0].astype(int), T[:, 1].astype(int), T[:, 2]
    if not (np.all(np.diff(tt) > 0) and np.all(np.diff(block) >= 0)):
        raise RuntimeError(f"{f.stem}: file order is not time order")
    ub = np.unique(block)
    if len(ub) != 20:
        raise RuntimeError(f"{f.stem}: {len(ub)} blocks, expected 20")
    bi = np.searchsorted(ub, block)
    early, late = F.window_mean(d[F.KEY], d["time"], F.EARLY), F.window_mean(d[F.KEY], d["time"], F.LATE)
    if not (np.all(np.isfinite(early)) and np.all(np.isfinite(late))):
        raise RuntimeError(f"{f.stem}: non-finite decoder output")
    ns, pr = level == F.NO_SOUND, level == F.LOUDEST
    ue, ul = F.unit_sd(early[ns], block[ns]), F.unit_sd(late[ns], block[ns])
    return dict(y=early[pr] / ue, y_late=late[pr] / ul, grp=bi[pr], keep=np.ones(int(pr.sum()), bool), trial=np.flatnonzero(pr),
                block_all=bi, level_all=level, wave=float((early[pr].mean() - early[ns].mean()) / ue),
                wave_late=float((late[pr].mean() - late[ns].mean()) / ul))


def block_state(h, level, bi):
    """h: (..., n_trials) 0/1 heard, all trials. Level-removed heard state of each block: mean over the block's -13 to
    -7 dB trials of (heard - the subject's own heard rate at that level). Returns (..., 20) and the residual (..., n)."""
    h = np.asarray(h, float)
    r = np.zeros_like(h)
    for L in S_LEVELS:
        m = level == L
        r[..., m] = h[..., m] - h[..., m].mean(-1, keepdims=True)
    use = np.isin(level, S_LEVELS)
    M = ((bi[None, :] == np.arange(20)[:, None]) & use[None, :]).astype(float)
    if (M.sum(1) < 8).any():
        raise RuntimeError("a block has fewer than 8 trials at -13 to -7 dB")
    return r @ (M / M.sum(1, keepdims=True)).T, r


def serg_state(f):
    """READS ANSWERS (no decoder output: np.load is lazy). x = level-removed heard state of each of the 20 blocks;
    xb = per probe trial, the same over the block's threshold trials that come before it (nan under MIN_BEFORE_S)."""
    T = np.load(f)["trialinfo"]
    block, level, aud = T[:, 0].astype(int), T[:, 1].astype(int), T[:, 5]
    if not np.all(np.isfinite(aud)) or aud.min() < 0 or aud.max() > 10:
        raise RuntimeError(f"{f.stem}: audibility outside 0-10")
    bi = np.searchsorted(np.unique(block), block)
    h = (aud >= S_CUT).astype(float)
    x, r = block_state(h, level, bi)
    use = np.isin(level, S_LEVELS)
    pr = np.flatnonzero(level == F.LOUDEST)
    xb = np.full(len(pr), np.nan)
    for k, i in enumerate(pr):
        m = use[:i] & (bi[:i] == bi[i])
        if m.sum() >= MIN_BEFORE_S:
            xb[k] = r[:i][m].mean()
    return dict(x=x, xb=xb, h=h, level=level, bi=bi, n_heard=int(h[use].sum()), n_thr=int(use.sum()),
                by_level=[float(h[level == L].mean()) for L in range(1, 7)],
                p_level={L: float(h[level == L].mean()) for L in S_LEVELS})


# ------------------------------------------------------------------ measurement
def resid_maker(grp, cov=None):
    """Projection that removes one intercept per group (AAN4: block; Sergent: a single intercept) and, if given, one
    linear covariate. Returns the n x n residual-maker matrix."""
    Z = (np.asarray(grp)[:, None] == np.unique(grp)[None, :]).astype(float)
    if cov is not None:
        Z = np.column_stack([Z, np.asarray(cov, float) - np.mean(cov)])
    return np.eye(len(Z)) - Z @ np.linalg.pinv(Z)


def slopes(y, X, R):
    """Least-squares slope of y on each row of X (n_sims x n) after the terms in R are removed from both.
    Returns (slopes, information = sum of squared residual x)."""
    Xr = np.atleast_2d(X) @ R
    info = (Xr ** 2).sum(1)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(info > 1e-9, (Xr @ y) / info, np.nan), info


def subject_slope(pr, x_trial, key="y", detrend=False):
    """One subject. pr: aan4_probe() or serg_probe(); x_trial: the rate attached to each probe trial (nan = no rate).
    AAN4: block terms removed (rival e). Sergent: the state is a block value, so only the intercept is removed.
    detrend: also removes a linear term (AAN4: the probe's position inside its block; Sergent: block order)."""
    x_trial = np.asarray(x_trial, float)
    k = pr["keep"] & np.isfinite(x_trial)
    if k.sum() < MIN_PROBES:
        return None
    aan4 = "pos" in pr
    grp = pr["grp"][k] if aan4 else np.zeros(int(k.sum()), int)
    cov = (pr["pos"][k] if aan4 else pr["grp"][k].astype(float)) if detrend else None
    b, info = slopes(pr[key][k], x_trial[k], resid_maker(grp, cov))
    return None if not np.isfinite(b[0]) else (float(b[0]), float(info[0]), int(k.sum()))


def tint(x, alpha=0.05):
    """Mean over subjects and the two-sided t-interval (spec rule 1). The SE is the between-subject SE."""
    x = np.asarray(x, float)
    n = len(x)
    if n < 3 or not np.all(np.isfinite(x)):
        return dict(mean=None, se=None, lo=-np.inf, hi=np.inf, n=n)
    m, se = float(x.mean()), float(x.std(ddof=1) / np.sqrt(n))
    hw = float(stats.t.ppf(1 - alpha / 2, n - 1)) * se
    return dict(mean=m, se=se, lo=m - hw, hi=m + hw, n=n)


def decide(s):
    """DESIGN.md section 5. s: per-subject slopes in gain-world units, positive = the gain side. Directional calls only."""
    st = tint(s)
    if st["n"] < FLOOR:
        return "INCONCLUSIVE", st
    return ("PROBE-FOLLOWS" if st["lo"] > 0 else "PROBE-OPPOSES" if st["hi"] < 0 else "INCONCLUSIVE"), st


def x_per_trial(pr, x):
    """Attach the per-set (AAN4, 60) or per-block (Sergent, 20) rate to each probe trial."""
    return np.asarray(x, float)[np.arange(60)] if "pos" in pr else np.asarray(x, float)[pr["grp"]]


def permuted(rng, pr, x):
    """The real local rates with their order drawn uniformly at random: AAN4, the 10 sets inside each block; Sergent,
    the 20 blocks. Every rate and every probe response is kept; only the pairing is redrawn. The draw does not depend
    on the real order, so nothing computed from it can depend on the real pairing (DESIGN.md section 6)."""
    x = np.asarray(x, float)
    if "pos" in pr:
        return np.concatenate([x[b * 10 + rng.permutation(10)] for b in range(6)])
    return x[rng.permutation(20)]


def measure_all(PR, X):
    """PR: {id: probe dict}; X: {id: dict(x=per set/block rate, xb=before-only rate)}. Per-subject slopes in gain-world
    units for the primary and the secondaries. Used by run() on the real pairing and by check() on a permuted one."""
    out = {}
    for i, pr in PR.items():
        aan4 = "pos" in pr
        xt = x_per_trial(pr, X[i]["x"])
        xb = np.asarray(X[i]["xb"], float)
        g, gl = (A_GAIN, A_GAIN_LATE) if aan4 else (S_GAIN, S_GAIN_LATE)
        r = dict(primary=subject_slope(pr, xt), late=subject_slope(pr, xt, "y_late"), before=subject_slope(pr, xb),
                 detrended=subject_slope(pr, xt, detrend=True), n1=subject_slope(pr, xt, "y_n1") if aan4 else None)
        o = {q: (None if v is None else v[0] / (gl if q == "late" else A_GAIN_N1 if q == "n1" else g)) for q, v in r.items()}
        o["raw_slope"] = None if r["primary"] is None else r["primary"][0]
        o["info"], o["n_probe"] = (None, 0) if r["primary"] is None else r["primary"][1:]
        out[i] = o
    return out


def load_probes():
    PR = {f"A{s:02d}": aan4_probe(s) for s in P.SUBJECTS}
    PR.update({f.stem: serg_probe(f) for f in F.subject_files()})
    return PR


def load_rates():
    X = {f"A{s:02d}": aan4_rates(s) for s in P.SUBJECTS}
    X.update({f.stem: serg_state(f) for f in F.subject_files()})
    return X


def polarity(X):
    """Behaviour only: 'heard' must be coded the right way round in every subject."""
    for i, x in X.items():
        if i.startswith("A"):
            r = x["rates"]
            if not r[0] < r[1] < r[2]:
                raise RuntimeError(f"{i}: 'heard' rates are not ordered no tone < threshold < audible: {r}")
        elif not (x["by_level"][5] > 0.85 and x["by_level"][5] > x["by_level"][2] > x["by_level"][0] - 1e-9):
            raise RuntimeError(f"{i}: the share rated >= {S_CUT} does not rise with level: {x['by_level']}")


def summary(M, ids, q):
    v = [M[i][q] for i in ids if M[i][q] is not None]
    return tint(v)


def var_within(x):
    """Mean over the 6 blocks of the variance over the block's 10 sets."""
    return np.asarray(x, float).reshape(x.shape[:-1] + (6, 10)).var(-1).mean(-1)


def drift_moments(X, n_deal=200, seed=SEED + 7):
    """ANSWERS ONLY (no EEG). How much of the variance of the heard rate is real drift, by dealing the same heard counts
    at random: AAN4, each block's heard count dealt over its 10 sets of 8 tones (so the block rate is kept: what is left
    is drift INSIDE blocks, the part the primary measure can use); Sergent, each level's heard count dealt over the
    session. Group means over subjects. Used by check() and to size the synthetic worlds of killtest.py."""
    rng = np.random.default_rng(seed)
    a, s = [], []
    for i, x in X.items():
        if i.startswith("A"):
            c = x["c"]
            deal = np.concatenate([rng.multivariate_hypergeometric([8] * 10, int(c[b * 10:b * 10 + 10].sum()), size=n_deal)
                                   for b in range(6)], axis=1)
            pb = c.reshape(6, 10).sum(1) / 80.0
            a.append([var_within(local_rate(c)), var_within(local_rate(deal)).mean(), var_within(c / 8.0),
                      var_within(deal / 8.0).mean(), pb.var(ddof=1), np.mean(pb * (1 - pb) / 80.0), x["x"].var()])
        else:
            h, lev, bi = x["h"], x["level"], x["bi"]
            H = np.repeat(h[None, :], n_deal, 0)
            for L in S_LEVELS:
                m = np.flatnonzero(lev == L)
                H[:, m] = h[m][np.argsort(rng.random((n_deal, len(m))), axis=1)]
            s.append([x["x"].var(), block_state(H, lev, bi)[0].var(-1).mean()])
    a, s = np.mean(a, 0), np.mean(s, 0)
    return dict(a_v3_within=float(a[0]), a_v3_within_dealt=float(a[1]), a_v1_within=float(a[2]), a_v1_within_dealt=float(a[3]),
                a_block_var=float(a[4]), a_block_var_binomial=float(a[5]), a_v3_total=float(a[6]),
                a_rel_within=float(1 - a[1] / a[0]), s_var=float(s[0]), s_var_dealt=float(s[1]), s_rel=float(1 - s[1] / s[0]))


# ------------------------------------------------------------------ modes
def trend(y, t, grp):
    """Label-free helper: least-squares slope of y on t with one intercept per group."""
    R = resid_maker(grp)
    tr = R @ np.asarray(t, float)
    return float(tr @ y / (tr ** 2).sum())


def check():
    rng = np.random.default_rng(SEED + 1)
    PR = load_probes()                                                   # EEG and stimulus codes; no answer
    A = [i for i in PR if i.startswith("A")]; S = [i for i in PR if not i.startswith("A")]
    print(f"{len(A)} AAN4 + {len(S)} Sergent subjects = {len(PR)}")
    nk = np.array([PR[i]["keep"].sum() for i in A]); ns = np.array([len(PR[i]["y"]) for i in S])
    print(f"   kept probe trials: AAN4 median {np.median(nk):.0f} (min {nk.min()}, mean {nk.mean():.1f}; planner 58); Sergent median {np.median(ns):.0f} (min {ns.min()})")
    print("ANCHORS BY STIMULUS CODE (no answer):")
    for nm, a, b, ref in (("80-260 ms", "y", "no", -4.43), ("350-550 ms", "y_late", "no_late", 2.20)):
        t = tint([PR[i][a][PR[i]["keep"]].mean() - PR[i][b].mean() for i in A])
        print(f"   AAN4 audible - no tone, {nm}: {t['mean']:+.2f} uV [{t['lo']:+.2f}, {t['hi']:+.2f}] (planner {ref:+.2f})")
    for nm, a, ref in (("early 100-248 ms", "wave", 1.10), ("late 250-600 ms", "wave_late", 2.12)):
        t = tint([PR[i][a] for i in S])
        print(f"   Sergent -5 dB - no sound, {nm}: {t['mean']:+.2f} no-sound SD [{t['lo']:+.2f}, {t['hi']:+.2f}] (planner {ref:+.2f})")
    X = load_rates()                                                     # answers; no EEG
    polarity(X)
    print("BEHAVIOUR ALONE (no EEG):")
    print(f"   AAN4 heard rate of threshold tones: mean {np.mean([X[i]['n_heard'] / X[i]['n_thr'] for i in A]):.3f} (planner 0.447)")
    pa = np.array([X[i]["rates"][2] for i in A])
    print(f"   AAN4 share of probes (audible tones) answered heard: mean {pa.mean():.3f}, min {pa.min():.2f}, subjects under 0.90: {(pa < 0.9).sum()}")
    print("   Sergent share rated >= 3 by level:", " ".join(f"{v:.2f}" for v in np.mean([X[i]["by_level"] for i in S], 0)), "(planner 0.09 0.15 0.28 0.55 0.87 0.98)")
    va = np.array([X[i]["x"].var() for i in A]); vs = np.array([X[i]["x"].var() for i in S])
    bino = np.array([np.mean(X[i]["n_heard"] / X[i]["n_thr"] * (1 - X[i]["n_heard"] / X[i]["n_thr"]) / np.r_[16, [24] * 8, 16]) for i in A])
    print(f"   AAN4 variance of the 3-set local rate: mean {va.mean():.4f}; binomial part {bino.mean():.4f}; real {va.mean() - bino.mean():.4f} (planner 0.0132), "
          f"reliability {(va.mean() - bino.mean()) / va.mean():.2f} (planner 0.48)")
    print(f"   Sergent variance of the block state: mean {vs.mean():.4f} (planner real 0.0047, reliability 0.39)")
    m = drift_moments(X)
    print(f"   AAN4 INSIDE blocks (block terms are removed by the measure): variance of the 3-set rate {m['a_v3_within']:.4f}, with the block's heard "
          f"count dealt at random {m['a_v3_within_dealt']:.4f}: real {m['a_v3_within'] - m['a_v3_within_dealt']:.4f}, reliability {m['a_rel_within']:.2f}")
    print(f"      one set: {m['a_v1_within']:.4f}, dealt {m['a_v1_within_dealt']:.4f}; between blocks: variance of the block rate {m['a_block_var']:.4f}, binomial {m['a_block_var_binomial']:.4f}")
    print(f"      a full gain world (true slope {A_GAIN / 0.48:.2f} uV per unit of real rate) therefore gives an AAN4 slope of {m['a_rel_within'] / 0.48:.2f} gain-world units, not 1")
    print(f"   Sergent block state: variance {m['s_var']:.4f}, with each level's heard count dealt at random {m['s_var_dealt']:.4f}: real {m['s_var'] - m['s_var_dealt']:.4f}, "
          f"reliability {m['s_rel']:.2f}; a full gain world (true slope {S_GAIN / 0.39:.3f}) gives {m['s_rel'] / 0.39:.2f} gain-world units")
    print(f"      so a full gain world gives S = {(52 * m['a_rel_within'] / 0.48 + 18 * m['s_rel'] / 0.39) / 70:.2f}")
    # separate summaries for the null-world arithmetic: residual variance of the probe response (EEG only) and
    # information of the rate (answers only). Their product is a variance; no covariance is formed.
    var_i, ids = [], []
    for i in PR:
        pr = PR[i]; aan4 = i in A
        k = pr["keep"]
        if k.sum() < MIN_PROBES:
            continue
        grp = pr["grp"][k] if aan4 else np.zeros(int(k.sum()), int)
        R = resid_maker(grp)
        ry = R @ pr["y"][k]
        s2 = float((ry ** 2).sum() / (k.sum() - len(np.unique(grp))))
        xr = R @ x_per_trial(pr, X[i]["x"])[k]
        info = float((xr ** 2).sum())
        if info <= 1e-9:
            continue
        var_i.append(s2 / info / (A_GAIN if aan4 else S_GAIN) ** 2); ids.append(i)
    var_i = np.array(var_i); isA = np.array([i in A for i in ids])
    n = len(ids)
    seA, seS = np.sqrt(var_i[isA].sum()) / isA.sum(), np.sqrt(var_i[~isA].sum()) / (~isA).sum()
    se = float(np.sqrt(var_i.sum()) / n); tq = float(stats.t.ppf(0.975, n - 1))
    print("NULL-WORLD ARITHMETIC (stated before any simulation; EEG and answers enter only as separate per-subject summaries):")
    print(f"   eligible subjects {n} (AAN4 {isA.sum()}, Sergent {(~isA).sum()})")
    print(f"   per-subject slope SD, gain-world units: AAN4 median {np.sqrt(np.median(var_i[isA])):.2f}, Sergent median {np.sqrt(np.median(var_i[~isA])):.2f}")
    print(f"   SE of the dataset mean: AAN4 {seA:.3f} = {seA * abs(A_GAIN):.2f} uV per unit (planner 1.20); Sergent {seS:.3f} = {seS * S_GAIN:.3f} SD per unit (planner 0.25)")
    print(f"   SE(S), unweighted mean over {n}: {se:.3f} gain-world units (spec 0.34); half-width {tq * se:.3f}")
    print("   each direction at truth 0: 0.025 (two-sided 95% t-interval; the permutation null is symmetric about 0)")
    for nm, k in (("kill-test SE", 1.0), ("1.3 x", 1.3), ("1.6 x", 1.6)):
        z = 1 / (k * se) - tq
        print(f"   plant of 1 gain-world unit at {nm}: z {z:.2f}, P(PROBE-FOLLOWS) {stats.norm.cdf(z):.3f} (no gate: under 0.90, rule 3)")
    for a in (0.05 / 13, 0.05 / 16):
        ta = float(stats.t.ppf(1 - a / 2, n - 1))
        print(f"   family-wise alpha {a:.5f}: t {ta:.2f}; plant of 1 detected in {stats.norm.cdf(1 / se - ta):.3f} at the kill-test SE, {stats.norm.cdf(1 / (1.3 * se) - ta):.3f} at 1.3 x")
    # label-free sizes for the time-on-task rival (f): each trend alone, group mean and SE. Never paired per subject.
    print("TIME-ON-TASK RIVAL, EACH TREND ALONE (group mean, SE over subjects; EEG and answers are never paired per subject):")
    ty = [trend(PR[i]["y"][PR[i]["keep"]], PR[i]["pos"][PR[i]["keep"]] / 100, PR[i]["grp"][PR[i]["keep"]]) for i in A]
    tx = [trend(X[i]["c"] / 8.0, (np.arange(60) % 10 + 0.5) / 10, np.arange(60) // 10) for i in A]
    for nm, v in (("AAN4 probe response, uV per block length", ty), ("AAN4 heard rate, per block length", tx)):
        t = tint(v); print(f"   {nm}: {t['mean']:+.4f} (SE {t['se']:.4f}; SD over subjects {np.std(v, ddof=1):.4f})")
    ty = [trend(PR[i]["y"], PR[i]["grp"] / 20, np.zeros(len(PR[i]["y"]), int)) for i in S]
    tx = [trend(X[i]["x"], (np.arange(20) + 0.5) / 20, np.zeros(20, int)) for i in S]
    for nm, v in (("Sergent probe output, SD units per session", ty), ("Sergent block state, per session", tx)):
        t = tint(v); print(f"   {nm}: {t['mean']:+.4f} (SE {t['se']:.4f}; SD over subjects {np.std(v, ddof=1):.4f})")
    # one permuted pass through the code path run() uses
    Xp = {i: dict(x=permuted(rng, PR[i], X[i]["x"]),
                  xb=(permuted(rng, PR[i], X[i]["xb"]) if i in A else rng.permutation(X[i]["xb"]))) for i in PR}
    M = measure_all(PR, Xp)
    elig = [i for i in M if M[i]["primary"] is not None]
    call, st = decide([M[i]["primary"] for i in elig])
    print(f"ONE PERMUTED PASS, NOTHING PLANTED (pipeline check only, no meaning): {call}; n {st['n']}; S {st['mean']:+.3f} (SE {st['se']:.3f}) [{st['lo']:+.3f}, {st['hi']:+.3f}]")
    for q in ("late", "n1", "before", "detrended"):
        t = summary(M, elig, q); print(f"   secondary {q}: n {t['n']}, SE {t['se']:.3f}")
    if (OUT / "result.json").exists():
        raise RuntimeError("out/result.json already exists")
    print("inputs manifest:", "matches" if MANIFEST.exists() and MANIFEST.read_text() == manifest_text() else "MISSING OR STALE (run.py manifest)")
    print("check OK: the real local rate was not paired with the real probe response")


def run():
    sys.path.insert(0, str(ROOT / "experiments" / "rules"))
    from evidence import require_sealed
    for f in FILES_SEALED:
        require_sealed(str(ROOT / f))
    if (OUT / "result.json").exists():
        raise RuntimeError("out/result.json exists: refusing to overwrite")
    K = json.loads((OUT / "killtest.json").read_text())
    if K.get("PASS") is not True:
        raise RuntimeError("kill test did not pass: no run")
    if K.get("code_sha") != {f: sha(ROOT / f) for f in CODE}:
        raise RuntimeError("code differs from the code the kill test ran")
    if not MANIFEST.exists() or manifest_text() != MANIFEST.read_text():
        raise RuntimeError("an input file differs from the sealed inputs_manifest.txt")
    PR, X = load_probes(), load_rates()
    polarity(X)
    if {i: [X[i]["n_heard"], X[i]["n_thr"]] for i in X} != K["behaviour_counts"]:
        raise RuntimeError("heard totals differ from those used in the kill test")
    M = measure_all(PR, X)                                              # the only place the real pairing is formed
    elig = [i for i in M if M[i]["primary"] is not None]
    excl = {i: f"fewer than {MIN_PROBES} kept probe trials, or a local rate that does not vary" for i in M if i not in elig}
    call, st = decide([M[i]["primary"] for i in elig])
    A = [i for i in elig if i.startswith("A")]; S = [i for i in elig if not i.startswith("A")]
    out = dict(verdict=call, call=call, n=len(elig), n_aan4=len(A), n_sergent=len(S), excluded=excl, S=st,
               S_familywise={f"alpha_0.05/{m}": tint([M[i]["primary"] for i in elig], 0.05 / m) for m in (13, 14, 15, 16)},
               gain_world_units=dict(aan4_uV_per_unit=A_GAIN, sergent_sd_per_unit=S_GAIN, aan4_late=A_GAIN_LATE,
                                     aan4_n1=A_GAIN_N1, sergent_late=S_GAIN_LATE),
               secondary_intervals_only=dict(
                   late=summary(M, elig, "late"), n1_aan4=summary(M, A, "n1"), before_only=summary(M, elig, "before"),
                   detrended=summary(M, elig, "detrended"), aan4_alone=summary(M, A, "primary"),
                   sergent_alone=summary(M, S, "primary"), aan4_late=summary(M, A, "late"), sergent_late=summary(M, S, "late"),
                   aan4_detrended=summary(M, A, "detrended"), sergent_detrended=summary(M, S, "detrended")),
               per_subject=M, sha={f: sha(ROOT / f) for f in FILES_SEALED},
               reading=("S = mean over subjects of the slope of the single-trial probe response on the local heard rate of threshold "
                        "sounds, in gain-world units, positive on the gain side. PROBE-FOLLOWS: the 95% interval of S is above 0, "
                        "nothing more; it stands at 95% only (not family-wise), and a time-on-task trend shared by the heard rate and "
                        "the probe response is not excluded by the primary (see the detrended secondary). PROBE-OPPOSES: the interval "
                        "is below 0. INCONCLUSIVE: neither; it does NOT say the probe is flat (saturation, rival c), and no bound is "
                        "claimed. Secondaries are intervals, never calls."))
    OUT.mkdir(exist_ok=True)
    json.dump(out, open(OUT / "result.json", "x"), indent=1, default=float)
    print(out["verdict"], "| S", st, "| detrended", out["secondary_intervals_only"]["detrended"])


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "check":
        check()
    elif mode == "manifest":
        MANIFEST.write_text(manifest_text()); print("wrote", MANIFEST.name, len(input_files()), "files", sha(MANIFEST))
    elif mode == "run":
        run()
    else:
        raise SystemExit("usage: run.py check | manifest | run")
