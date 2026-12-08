"""Round 26 #1: when a fixed click is heard more often, is it also localised better on later trials? DRAFT, not sealed.

    .venv/bin/python -I experiments/click_drift_localise/run.py pool      # label-free: AAN3 structure check (pool or no pool)
    .venv/bin/python -I experiments/click_drift_localise/run.py check     # label-free: totals, world fit, bound, gate arithmetic
    .venv/bin/python -I experiments/click_drift_localise/run.py manifest  # label-free, before sealing: writes inputs_manifest.txt
    .venv/bin/python -I experiments/click_drift_localise/run.py run       # sealed only: pairs answers with ratings -> out/result.json

Everything follows DESIGN.md. killtest.py imports the reader, the measure, the calls and the worlds from this file.
Seeds fixed. Writes only to this folder. Behaviour only. The logs are untrusted: they are read from the zip in memory
and parsed as text (split on tabs, int()); nothing is unpacked, executed or imported.

Data (both CC BY 4.0, Stockholm University figshare; see DATA.md):
  LRclick  Eklund, Gerdfeldter & Wiens 2021, 10.17045/sthlmuni.13067018. Click from the left or right, side answer then rating.
  AAN3     Eklund, Gerdfeldter & Wiens 2020, 10.17045/sthlmuni.9724280. Low or high tone, pitch answer then rating.
Both: 800 trials = 40 sets of 20 = 9 + 9 stimuli + 2 with no sound, order random inside a set. "Heard" = rating 2 or 3.

What stays blind until `run` is WHICH TRIAL each identification answer (`correct`) belongs to:
  read(labels=False)  per subject: the heard matrix of the 18 stimulus trials of each set, the stimulus codes, and
                      TOTALS only of the answers (number correct, number correct among heard, number of false reports).
  read(labels=True)   the real run only: also `correct` trial by trial.
The real rho+, and any link between a real identification answer and a rating on another trial, is computed only in `run`.
No answer on a no-sound trial is ever read by trial here (that is study #2's blind variable).
"""
import hashlib, json, re, sys, zipfile
from pathlib import Path

import numpy as np
from scipy import optimize, stats

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NTRIAL, NSET, PER_SET, NSTIM, NCATCH = 800, 40, 20, 18, 2
NPAIR = NSTIM * (NSTIM - 1) // 2          # 153 ordered pairs i < j in a set
NCLICK = NSET * NSTIM                     # 720
DS = {
    "LRclick": dict(zip=ROOT / "datasets" / "local" / "r25_lrclick" / "AAN_LRclick_behavior_log.zip",
                    member=r"fp(\d\d)/AAN_LRclick_fp(\d\d)_Exp\.txt", nlogs=28,
                    header=["fp", "trial", "cond", "level", "obj_key", "sub_key", "correct", "aware"],
                    rating="sub_key", stim=(0, 1), catch=2,
                    excluded={5: "authors' exclusion (analysis.py line 432; 26 subjects in the paper)",
                              10: "authors' exclusion (analysis.py line 432; 26 subjects in the paper)"}),
    "AAN3": dict(zip=ROOT / "datasets" / "local" / "r26_aan3_logs" / "AAN3_rawdata_log.zip",
                 member=r"fp(\d\d)/AAN3_fp(\d\d)\.txt", nlogs=28,
                 header=["fp", "trial", "block", "cond", "level", "subj_resp", "obj_resp", "aware", "correct", "trigger"],
                 rating="subj_resp", stim=(1, 2), catch=3, excluded={}),
}
POOL_MIN = 24                     # spec: AAN3 is pooled only with at least 24 usable subjects
POOL_AAN3 = True                  # the pooling decision (DESIGN.md section 3; `run.py pool`, out/pool_check.log)
AAN3_UNUSABLE = {}                # fp -> reason, from `run.py pool` (fixed before any kill test)
BOUND = 0.0449                    # model-bound size of rho+ in the pure sensitivity world (DESIGN.md section 5)
HYST = 0.3                        # criterion carry-over in the CRIT+HYST world, z units (the planner's size)
F_FLOOR, D0_FLOOR = 1.0 / 80, 0.3  # false-report rate floor (one report) and detection d' floor, world fit only
SEED = 20261301
FILES_SEALED = ["experiments/click_drift_localise/DESIGN.md", "experiments/click_drift_localise/run.py",
                "experiments/click_drift_localise/killtest.py", "experiments/click_drift_localise/DATA.md",
                "experiments/click_drift_localise/out/killtest.json", "experiments/click_drift_localise/inputs_manifest.txt"]
SIBLING = "experiments/false_report_drift_lrclick"      # study #2 reads the same logs: sealed together (ruling 2)
MANIFEST = HERE / "inputs_manifest.txt"
CALLS = ("ACCURACY-FOLLOWS", "BELOW-SENSITIVITY-SIZE", "ACCURACY-FOLLOWS-BELOW-SENSITIVITY-SIZE", "INCONCLUSIVE")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def datasets():
    return ("LRclick", "AAN3") if POOL_AAN3 else ("LRclick",)


def input_files():
    return [ROOT / "experiments" / "rules" / "evidence.py"] + [DS[d]["zip"] for d in datasets()]


def manifest_text():
    return "".join(f"{sha(f)}  {f.relative_to(ROOT).as_posix()}\n" for f in input_files())


# ------------------------------------------------------------------ reading (text only, from the zip in memory)
def logs(ds):
    """{subject number: text of the main-experiment log}. Calibration and validation logs are not opened."""
    cfg, out = DS[ds], {}
    with zipfile.ZipFile(cfg["zip"]) as z:
        for info in z.infolist():
            m = re.fullmatch(cfg["member"], info.filename)
            if not m or m.group(1) != m.group(2):
                continue
            if info.file_size > 200_000:
                raise RuntimeError(f"{info.filename}: unexpectedly large")
            out[int(m.group(1))] = z.read(info).decode("ascii", errors="strict")
    if len(out) != cfg["nlogs"]:
        raise RuntimeError(f"{ds}: expected {cfg['nlogs']} main logs, found {len(out)}")
    return out


def parse(ds, text):
    """Returns (columns dict or None, list of structure problems). Label-free: only the structure is judged."""
    cfg = DS[ds]
    split = lambda l: [x.strip() for x in l.rstrip("\t\r ").split("\t")]
    L = text.splitlines()
    at = [i for i, l in enumerate(L) if split(l) == cfg["header"]]
    if len(at) != 1:
        return None, ["header not found once"]
    body = [split(l) for l in L[at[0] + 1:] if l.strip()]
    if len(body) != NTRIAL or any(len(r) != len(cfg["header"]) for r in body):
        return None, [f"not {NTRIAL} complete rows ({len(body)})"]
    col = lambda c: [r[cfg["header"].index(c)] for r in body]
    try:
        trial, cond, rating, correct, aware = (np.array([int(x) for x in col(c)]) for c in ("trial", "cond", cfg["rating"], "correct", "aware"))
    except ValueError:
        return None, ["a non-integer code"]
    level = col("level")
    bad = []
    if list(trial) != list(range(1, NTRIAL + 1)):
        bad.append("trial column is not 1..800")
    if not set(cond) <= set(cfg["stim"]) | {cfg["catch"]}:
        bad.append("unknown stimulus code")
    cs = cond.reshape(NSET, PER_SET)
    if not all(((cs == cfg["stim"][0]).sum(1) == 9) & ((cs == cfg["stim"][1]).sum(1) == 9) & ((cs == cfg["catch"]).sum(1) == NCATCH)):
        bad.append("a set of 20 is not 9 + 9 + 2")
    if any(len({l for l, c in zip(level, cond) if c == k}) != 1 for k in cfg["stim"] + (cfg["catch"],) if (cond == k).any()):
        bad.append("more than one level for a stimulus")
    if not set(rating) <= {1, 2, 3} or not ((rating >= 2).astype(int) == aware).all():
        bad.append("rating is not 1-3 or `aware` is not rating >= 2")
    if not set(correct) <= {0, 1}:
        bad.append("`correct` is not 0/1")
    return dict(cond=cond, heard=(rating >= 2).astype(int), correct=correct), bad


def read(labels=False):
    """Dict of arrays over the subjects (LRclick, then AAN3 if pooled), S subjects:
      ds (S,) dataset name   fp (S,)   hd (S,40,18) heard, the 18 stimulus trials of each set in time order
      stim (S,40,18) stimulus code 0/1   tpos (S,40,18) trial index 0..799
      nC (S,) number correct on stimulus trials   nCH (S,) number correct among heard   K (S,) false reports (of 80)
      cr (S,40,18) correct by trial: ONLY if labels (the sealed run)."""
    out = dict(ds=[], fp=[], hd=[], stim=[], tpos=[], nC=[], nCH=[], K=[], cr=[])
    for ds in datasets():
        cfg = DS[ds]
        for fp, text in sorted(logs(ds).items()):
            if fp in cfg["excluded"] or (ds == "AAN3" and fp in AAN3_UNUSABLE):
                continue
            c, bad = parse(ds, text)
            if bad:
                raise RuntimeError(f"{ds} fp{fp:02d}: {bad}")
            click = c["cond"] != cfg["catch"]
            hd = c["heard"][click].reshape(NSET, NSTIM)
            cr = c["correct"][click].reshape(NSET, NSTIM)
            out["ds"].append(ds); out["fp"].append(fp); out["hd"].append(hd)
            out["stim"].append((c["cond"][click] == cfg["stim"][1]).astype(int).reshape(NSET, NSTIM))
            out["tpos"].append(np.flatnonzero(click).reshape(NSET, NSTIM))
            out["nC"].append(int(cr.sum())); out["nCH"].append(int((cr * hd).sum())); out["K"].append(int(c["heard"][~click].sum()))
            if labels:
                out["cr"].append(cr)
    D = {k: np.array(v) for k, v in out.items() if k != "cr" or labels}
    n = D["hd"].sum((1, 2))
    if ((n == 0) | (n == NCLICK) | (D["nC"] == 0) | (D["nC"] == NCLICK)).any():
        raise RuntimeError("a subject has a heard rate or an accuracy of 0 or 1: rho+ is undefined")
    return D


# ------------------------------------------------------------------ measurement
def rho_pairs(hd, cr):
    """Per subject, the tested measure rho+ and the secondary rho-. hd, cr: (S,40,18).
    rho+ = [mean over sets of (1/153) sum over i < j of (heard_i - p)(correct_j - a)] / sqrt(p(1-p)a(1-a)),
    p and a the subject's totals: the rating comes first, the identification answer later. rho-: answer first."""
    p, a = hd.mean((1, 2)), cr.mean((1, 2))
    H, C = hd - p[:, None, None], cr - a[:, None, None]
    sd = np.sqrt(p * (1 - p) * a * (1 - a))
    plus = (np.cumsum(H, 2)[:, :, :-1] * C[:, :, 1:]).sum((1, 2)) / (NSET * NPAIR)
    minus = (np.cumsum(C, 2)[:, :, :-1] * H[:, :, 1:]).sum((1, 2)) / (NSET * NPAIR)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(sd > 0, plus / sd, 0.0), np.where(sd > 0, minus / sd, 0.0)


def measure(hd, cr):
    return rho_pairs(hd, cr)[0]


def secondaries(D):
    """Interval only, never a call (run only): rho-; rho+ over same-stimulus and other-stimulus pairs; block scale."""
    hd, cr, stim = D["hd"], D["cr"], D["stim"]
    S = hd.shape[0]
    p, a = hd.mean((1, 2)), cr.mean((1, 2))
    sd = np.sqrt(p * (1 - p) * a * (1 - a))
    H, C = hd - p[:, None, None], cr - a[:, None, None]
    iu = np.triu_indices(NSTIM, 1)
    prod = H[:, :, iu[0]] * C[:, :, iu[1]]                       # (S,40,153): heard at i, correct at later j
    same = stim[:, :, iu[0]] == stim[:, :, iu[1]]
    out = {"rho_minus_answer_before_rating": rho_pairs(hd, cr)[1],
           "rho_plus_same_stimulus_pairs": (prod * same).sum((1, 2)) / same.sum((1, 2)) / sd,
           "rho_plus_other_stimulus_pairs": (prod * ~same).sum((1, 2)) / (~same).sum((1, 2)) / sd}
    Hb, Cb = H.reshape(S, 8, 90), C.reshape(S, 8, 90)            # blocks of 100 trials = 90 stimulus trials
    out["rho_plus_block_scale"] = (np.cumsum(Hb, 2)[:, :, :-1] * Cb[:, :, 1:]).sum((1, 2)) / (8 * 90 * 89 / 2) / sd
    return out


def tint(x):
    """Two-sided 95% t-interval over subjects."""
    x = np.asarray(x, float)
    n = len(x)
    if n < 3:
        return dict(mean=float(x.mean()) if n else None, sd=None, lo=-np.inf, hi=np.inf, n=n)
    h = stats.t.ppf(0.975, n - 1) * x.std(ddof=1) / np.sqrt(n)
    return dict(mean=float(x.mean()), sd=float(x.std(ddof=1)), lo=float(x.mean() - h), hi=float(x.mean() + h), n=n)


def decide(x, bound=None):
    """DESIGN.md section 5. FOLLOWS: lower bound > 0. BELOW: upper bound < BOUND. Both: the joint label."""
    bound = BOUND if bound is None else bound
    st = tint(x)
    follow, below = st["lo"] > 0, st["hi"] < bound
    call = CALLS[2] if follow and below else CALLS[0] if follow else CALLS[1] if below else CALLS[3]
    return call, st


# ------------------------------------------------------------------ worlds fitted to totals (check and killtest.py)
_X, _W = np.polynomial.hermite_e.hermegauss(80)
_W = _W / _W.sum()
_T = np.linspace(-8.0, 8.0, 3201)


def totals(D):
    hd = D["hd"]
    p = hd.mean((1, 2))
    a = D["nC"] / NCLICK
    aH = D["nCH"] / hd.sum((1, 2))
    v = hd.mean(2).var(1, ddof=1)                      # variance over the 40 sets of the set heard rate
    return dict(p=p, a=a, aH=aH, F=D["K"] / 80.0, v=v, b=p * (1 - p) / NSTIM)


def lag1(hd, tpos):
    """Per subject: correlation of `heard` between stimulus trials that are next to each other in time (ratings only)."""
    out = []
    for h, t in zip(hd.reshape(len(hd), -1), tpos.reshape(len(tpos), -1)):
        m = np.diff(t) == 1
        out.append(np.corrcoef(h[:-1][m], h[1:][m])[0, 1])
    return np.array(out)


def _p_joint(m, t, r):
    """P(x > t, y > 0) for x ~ N(0,1), y ~ N(m,1), correlation r. One-dimensional integral."""
    x = _T[_T > t]
    f = stats.norm.pdf(x) * stats.norm.cdf((m + r * x) / np.sqrt(1 - r * r))
    return float(((f[1:] + f[:-1]) / 2 * np.diff(x)).sum() + stats.norm.pdf(t) * stats.norm.cdf((m + r * t) / np.sqrt(1 - r * r)) * (x[0] - t))


def fit(D):
    """Per-subject world parameters, from totals only (no trial pairing of answers and ratings on different trials).
      sigma  SD of the set state in z units of the heard probability. The set-rate variance above binomial is clipped
             at 0 per subject and scaled by one factor per dataset so that its mean equals the real mean; then
             Var(P) = 18/17 x that (a sample variance of 18-trial rates holds 17/18 of Var(P) plus binomial).
      zHk    Phi^-1(p) sqrt(1 + sigma^2): P(heard | state u) = Phi(zHk + sigma u) has mean p exactly.
      d0     detection d' = Phi^-1(p) - Phi^-1(F), F floored at one false report in 80, d0 floored at 0.3.
      r      correlation of the detection and the identification evidence on one trial, fitted to accuracy among heard.
      mloc   {mix: m}: identification mean m x max(1 + mix sigma u / d0, 0) (proportional d'), m solved so that the
             mean accuracy is a (m < 0 for a subject below chance: the answers then move against the state).
             mix = share of the state that is sensitivity (1 SENS, 0.5 HALF, 0 CRIT)."""
    T = totals(D)
    p, a, aH = T["p"], T["a"], T["aH"]
    S = len(p)
    ex = T["v"] - T["b"]
    varP = np.zeros(S)
    scale = {}
    for ds in sorted(set(D["ds"])):
        m = D["ds"] == ds
        scale[ds] = float(ex[m].sum() / np.maximum(ex[m], 0).sum())
        varP[m] = NSTIM / (NSTIM - 1) * scale[ds] * np.maximum(ex[m], 0)
    z0 = stats.norm.ppf(p)
    PU = lambda i, s: stats.norm.cdf(z0[i] * np.sqrt(1 + s * s) + s * _X)
    vP = lambda i, s: float((PU(i, s) ** 2) @ _W - (PU(i, s) @ _W) ** 2)
    sigma = np.array([0.0 if varP[i] <= 0 else optimize.brentq(lambda s: vP(i, s) - varP[i], 1e-6, 6.0, xtol=1e-12) for i in range(S)])
    d0 = np.maximum(z0 - stats.norm.ppf(np.clip(T["F"], F_FLOOR, 0.9)), D0_FLOOR)
    m0 = stats.norm.ppf(a)
    r = np.zeros(S)
    for i in range(S):
        if aH[i] > a[i] and _p_joint(m0[i], -z0[i], 0.99) / p[i] > aH[i]:
            r[i] = optimize.brentq(lambda rr: _p_joint(m0[i], -z0[i], rr) / p[i] - aH[i], 0.0, 0.99, xtol=1e-8)
        elif aH[i] > a[i]:
            r[i] = 0.99
    mloc = {}
    for mix in (1.0, 0.5):
        g = lambda i, m: stats.norm.cdf(m * np.maximum(1 + mix * sigma[i] * _X / d0[i], 0)) @ _W - a[i]
        mloc[mix] = np.array([optimize.brentq(lambda m: g(i, m), -12.0, 12.0, xtol=1e-10) for i in range(S)])   # m < 0 if accuracy < 0.5
    mloc[0.0] = m0.copy()
    return dict(T, sigma=sigma, zHk=z0 * np.sqrt(1 + sigma ** 2), d0=d0, r=r, mloc=mloc, m0=m0, scale=scale, varP=varP)


def state_rates(P, mix):
    """Heard probability and accuracy at the quadrature nodes, (S,nodes)."""
    PU = stats.norm.cdf(P["zHk"][:, None] + P["sigma"][:, None] * _X)
    if mix == 0.0:
        AU = np.broadcast_to(P["a"][:, None], PU.shape)
    else:
        m = P["mloc"][mix]
        AU = stats.norm.cdf(m[:, None] * np.maximum(1 + mix * P["sigma"][:, None] * _X / P["d0"][:, None], 0))
    return PU, AU


def expect(P, mix):
    """Arithmetic, no simulation. Per subject in the world with sensitivity share `mix`:
      E rho+ = [G (1 - 18/720) - p (aH - a) / 720] / sqrt(p(1-p)a(1-a)),  G = Cov over states of (P heard, accuracy).
      (The two small terms come from centring on the subject's own totals, which hold the same-trial tie.)
      sampling variance of rho+ ~ [153 E(PQ) + 1785 Var(P)] / (40 x 153^2 x p(1-p)).
    Returns E rho+ (S,), sampling variance (S,), expected set-rate variance (S,)."""
    PU, AU = state_rates(P, mix)
    p, a = P["p"], P["a"]
    G = (PU * AU) @ _W - (PU @ _W) * (AU @ _W)
    vP = (PU ** 2) @ _W - (PU @ _W) ** 2
    ePQ = (PU * (1 - PU)) @ _W
    sd = np.sqrt(p * (1 - p) * a * (1 - a))
    e = (G * (1 - NSTIM / NCLICK) - p * (P["aH"] - a) / NCLICK) / sd
    var = (NPAIR * ePQ + 1785 * vP) / (NSET * NPAIR ** 2 * p * (1 - p))
    return e, var, vP + ePQ / NSTIM


def null_var(hd, nC):
    """Exact variance per subject of rho+ when `correct` is shuffled over the 720 stimulus trials: rho+ is linear in
    `correct` with weights w_j = (sum of centred heard over the earlier trials of j's set) / (40 x 153 x sd)."""
    p, a = hd.mean((1, 2)), nC / NCLICK
    H = hd - p[:, None, None]
    w = np.concatenate([np.zeros_like(H[:, :, :1]), np.cumsum(H, 2)[:, :, :-1]], 2).reshape(len(p), -1)
    w = w / (NSET * NPAIR * np.sqrt(p * (1 - p) * a * (1 - a)))[:, None]
    return nC * (NCLICK - nC) / (NCLICK * (NCLICK - 1.0)) * ((w - w.mean(1, keepdims=True)) ** 2).sum(1)


def gate_arithmetic(D, P, bound):
    """The gates' expected pass rates by arithmetic (normal approximation at a fixed SE). Between-subject variation
    of the true rho+ is added to the SE of every synthetic world."""
    S = len(P["p"])
    t = stats.t.ppf(0.975, S - 1)
    N = stats.norm.cdf
    se0 = float(np.sqrt(null_var(D["hd"], D["nC"]).sum()) / S)
    A = dict(S=S, t=float(t), shuffle=dict(mean=0.0, se=se0))
    for nm, mix in (("crit", 0.0), ("sens", 1.0), ("half", 0.5)):
        e, var, _ = expect(P, mix)
        A[nm] = dict(mean=float(e.mean()), se=float(np.sqrt(var.mean() + e.var(ddof=1)) / np.sqrt(S)),
                     sd_between=float(e.std(ddof=1)), sd_sampling=float(np.sqrt(var.mean())))
    def rates(mu, se):
        lo_pos = 1 - N((t * se - mu) / se)                       # P(lower bound > 0)
        hi_below = N((bound - t * se - mu) / se)                  # P(upper bound < bound)
        joint = max(0.0, N((bound - t * se - mu) / se) - N((t * se - mu) / se))
        return dict(follows_alone=float(lo_pos - joint), below_alone=float(hi_below - joint), joint=float(joint))
    for k in (1.0, 1.3, 1.6):
        A[f"x{k}"] = {w: rates(A[w]["mean"], k * A[w]["se"]) for w in ("shuffle", "crit", "sens", "half")}
    r = A["x1.0"]
    A["gates"] = {"G1 SHUFFLE BELOW >= 0.80": r["shuffle"]["below_alone"], "G2 CRIT BELOW >= 0.80": r["crit"]["below_alone"],
                  "G3 SENS FOLLOWS >= 0.80": r["sens"]["follows_alone"],
                  "G4 SHUFFLE FOLLOWS (alone or joint) <= 0.07": r["shuffle"]["follows_alone"] + r["shuffle"]["joint"],
                  "G5 CRIT FOLLOWS (alone or joint) <= 0.07": r["crit"]["follows_alone"] + r["crit"]["joint"],
                  "G6 CRIT+HYST FOLLOWS (alone or joint) <= 0.07": r["crit"]["follows_alone"] + r["crit"]["joint"],
                  "G7 SENS BELOW (alone or joint) <= 0.07": r["sens"]["below_alone"] + r["sens"]["joint"]}
    A["detection_gates_ok"] = bool(min(A["gates"][g] for g in list(A["gates"])[:3]) >= 0.90)
    # truth on the bound (G7): the true rho+ is right-skewed over subjects, so the upper bound misses a little more
    # often than 0.025. First-order (Johnson) correction: + skew / (6 sqrt(S)) x phi(t) (2 t^2 + 1).
    e, var, _ = expect(P, 1.0)
    skew = float(stats.skew(e) * e.var() ** 1.5 / (e.var() + var.mean()) ** 1.5)
    A["sens_skew"] = skew
    A["G7_skew_corrected"] = float(A["gates"]["G7 SENS BELOW (alone or joint) <= 0.07"] + skew / (6 * np.sqrt(S)) * stats.norm.pdf(t) * (2 * t * t + 1))
    return A


def take(P, idx):
    """The world parameters of the subjects idx (a synthetic study redraws its subjects)."""
    Q = {k: v[idx] for k, v in P.items() if isinstance(v, np.ndarray)}
    Q["mloc"] = {k: v[idx] for k, v in P["mloc"].items()}
    return Q


def synth(P, mix, hyst, rng):
    """One synthetic study: (hd, cr), each (S,40,18). Set state u ~ N(0,1). Detection evidence x = e1 + zHk + sigma u,
    heard if x > 0 (CRIT+HYST: the cut moves by -/+ hyst after a heard / not-heard rating, across all stimulus trials
    in time order). Identification evidence y = e2 + m max(1 + mix sigma u / d0, 0), correct if y > 0. corr(e1, e2) = r."""
    S = len(P["p"])
    u = rng.standard_normal((S, NSET))
    e1 = rng.standard_normal((S, NSET, NSTIM))
    e2 = P["r"][:, None, None] * e1 + np.sqrt(1 - P["r"] ** 2)[:, None, None] * rng.standard_normal((S, NSET, NSTIM))
    x = e1 + P["zHk"][:, None, None] + (P["sigma"][:, None] * u)[:, :, None]
    if hyst:
        xf = x.reshape(S, -1)
        hf = np.zeros(xf.shape, int)
        prev = np.zeros(S)
        for k in range(xf.shape[1]):
            hf[:, k] = xf[:, k] + hyst * prev > 0
            prev = 2.0 * hf[:, k] - 1
        hd = hf.reshape(x.shape)
    else:
        hd = (x > 0).astype(int)
    if mix == 0.0:
        m = np.broadcast_to(P["m0"][:, None], u.shape)
    else:
        m = P["mloc"][mix][:, None] * np.maximum(1 + mix * P["sigma"][:, None] * u / P["d0"][:, None], 0)
    return hd, (e2 + m[:, :, None] > 0).astype(int)


def shuffle(D, rng):
    """Shuffle world: the real heard matrix; each subject's real NUMBER of correct answers dealt at random over the
    720 stimulus trials. The real arrangement is never formed."""
    S = len(D["nC"])
    cr = (np.arange(NCLICK)[None, :] < D["nC"][:, None]).astype(int)
    return D["hd"], rng.permuted(cr, axis=1).reshape(S, NSET, NSTIM)


# ------------------------------------------------------------------ modes
def pool():
    """Label-free structure check of the AAN3 log (spec, study #1 'Data'; coordinator ruling 1). Criteria, fixed in
    DESIGN.md section 3 before this ran:
      P1 (script) the identification answer is collected before the rating;
      P2 (logs)   one fixed level per stimulus over all 800 trials;
      P3 (script + logs) sets definable: 40 consecutive sets of 20 = 9 + 9 + 2, verified in every log;
      P4 a subject is usable if the log is complete (800 rows, valid codes), P2 and P3 hold, and the heard rate and
         the accuracy on the tones are strictly between 0 and 1 (else rho+ is undefined). Pool if usable >= 24."""
    usable, why = [], {}
    for fp, text in sorted(logs("AAN3").items()):
        c, bad = parse("AAN3", text)
        if not bad:
            click = c["cond"] != DS["AAN3"]["catch"]
            h, k = c["heard"][click].mean(), c["correct"][click].mean()
            if not (0 < h < 1 and 0 < k < 1):
                bad = ["heard rate or accuracy is 0 or 1"]
        (usable.append(fp) if not bad else why.__setitem__(fp, "; ".join(bad)))
    print("AAN3 main logs: 28. P1 (AAN3.py, experiment(): obj_def() is called before sub_def()): holds, read as text.")
    print("P3 (AAN3.py: 40 x random.sample of [1]*9 + [2]*9 + [3]*2): holds in the script; per log below.")
    print(f"usable subjects (P2, P3, P4 per log): {len(usable)} of 28: {usable}")
    print(f"not usable: {why if why else 'none'}")
    print(f"DECISION: {'POOL' if len(usable) >= POOL_MIN else 'NO POOL'} (needs >= {POOL_MIN})")
    for fp, text in sorted(logs("LRclick").items()):
        c, bad = parse("LRclick", text)
        if bad:
            print(f"LRclick fp{fp:02d} structure: {bad}" + (" (excluded anyway)" if fp in DS["LRclick"]["excluded"] else "  <-- PROBLEM"))
    print("LRclick: same structure checks run on all 28 logs (problems, if any, are listed above).")


def check():
    rng = np.random.default_rng(SEED + 1)
    D = read(labels=False)
    if "cr" in D:
        raise RuntimeError("label-free modes must not load `correct` by trial")
    S = len(D["fp"])
    P = fit(D)
    print(f"{S} subjects: " + ", ".join(f"{ds} {int((D['ds'] == ds).sum())}" for ds in datasets()) + f"; excluded LRclick {sorted(DS['LRclick']['excluded'])}, AAN3 {sorted(AAN3_UNUSABLE)}")
    for ds in datasets() + ("all",):
        m = np.ones(S, bool) if ds == "all" else D["ds"] == ds
        l1 = lag1(D["hd"][m], D["tpos"][m])
        print(f"[{ds}] totals: heard {P['p'][m].mean():.3f}; correct {P['a'][m].mean():.3f}, when heard {P['aH'][m].mean():.3f}; false reports {int(D['K'][m].sum())} "
              f"(rate mean {P['F'][m].mean():.3f}, median {np.median(P['F'][m]):.3f}; subjects with none {int((D['K'][m] == 0).sum())})")
        print(f"[{ds}] set heard-rate variance {P['v'][m].mean():.4f}, binomial {P['b'][m].mean():.4f}, above binomial {(P['v'] - P['b'])[m].mean():.4f} (median {np.median((P['v'] - P['b'])[m]):.4f}); "
              f"lag-1 correlation of heard {l1.mean():.3f}")
        print(f"[{ds}] world fit: sigma median {np.median(P['sigma'][m]):.3f} (zero in {int((P['sigma'][m] == 0).sum())}); d0 median {np.median(P['d0'][m]):.2f} (floored in {int((P['d0'][m] == D0_FLOOR).sum())}); "
              f"evidence correlation r median {np.median(P['r'][m]):.2f}; Var(P) mean {P['varP'][m].mean():.4f}" + ("" if ds == "all" else f"; clip scale {P['scale'][ds]:.3f}"))
    e1, v1, sv = expect(P, 1.0)
    PU, AU = state_rates(P, 1.0)
    G = (PU * AU) @ _W - P["p"] * (AU @ _W)
    sd = np.sqrt(P["p"] * (1 - P["p"]) * P["a"] * (1 - P["a"]))
    print(f"BOUND re-derived (pure sensitivity world, mean over subjects of E rho+): {e1.mean():.5f}"
          f"  = mean[G/sd] {np.mean(G / sd):.5f} x (1 - 18/720) - mean[p(aH - a)/720/sd] {np.mean(P['p'] * (P['aH'] - P['a']) / NCLICK / sd):.5f}")
    print(f"   spec 0.021. Mean G {G.mean():.5f}; mean sd {sd.mean():.4f}; mean slope G/Var(P) {G.sum() / P['varP'].sum():.3f}; expected set variance {sv.mean():.4f} (real {P['v'].mean():.4f})")
    for ds in datasets():
        m = D["ds"] == ds
        print(f"   [{ds}] alone: {e1[m].mean():.5f} (between-subject SD {e1[m].std(ddof=1):.4f})")
    if BOUND is None:
        print("BOUND is not fixed yet: set BOUND in run.py to the re-derived value (4 decimals) before any kill test")
        return
    if abs(BOUND - e1.mean()) > 5e-5:
        raise RuntimeError(f"BOUND {BOUND} is not the re-derived {e1.mean():.5f}")
    A = gate_arithmetic(D, P, BOUND)
    print(f"BOUND fixed at {BOUND}. t critical {A['t']:.3f} ({S - 1} df)")
    for w in ("shuffle", "crit", "sens", "half"):
        x = A[w]
        print(f"   {w:8s} E rho+ {x['mean']:+.5f}; SE of the group mean {x['se']:.5f}" + (f" (sampling SD {x['sd_sampling']:.4f}, between-subject SD of the truth {x['sd_between']:.4f})" if w != "shuffle" else " (exact, from the real ratings and totals)"))
    for k in (1.0, 1.3, 1.6):
        print(f"   SE x {k}: " + "; ".join(f"{w} F {r['follows_alone']:.3f} B {r['below_alone']:.3f} J {r['joint']:.3f}" for w, r in A[f"x{k}"].items()))
    print("GATE ARITHMETIC (before any simulation; F/B = label alone, J = joint):")
    for g, val in A["gates"].items():
        print(f"   {g}: {val:.3f}")
    print(f"   G7 with the skew of the true rho+ over subjects ({A['sens_skew']:.2f}): {A['G7_skew_corrected']:.3f}")
    print("   every >= 0.80 gate is >= 0.90 by arithmetic:", A["detection_gates_ok"], "" if A["detection_gates_ok"] else " <-- STOP: do not run the kill test")
    hd, cr = shuffle(D, rng)
    call, st = decide(measure(hd, cr))
    print(f"   ONE RANDOM SHUFFLE (pipeline check only, no meaning): {call}; rho+ {st['mean']:+.5f} [{st['lo']:+.5f}, {st['hi']:+.5f}] n {st['n']}")
    if (HERE / "out" / "result.json").exists():
        raise RuntimeError("out/result.json already exists")
    print("inputs manifest:", "matches" if MANIFEST.exists() and MANIFEST.read_text() == manifest_text() else "MISSING OR STALE (run.py manifest)")
    print("check OK: no identification answer was paired with a rating on another trial; no no-sound answer was read by trial")


def run():
    sys.path.insert(0, str(ROOT / "experiments" / "rules"))
    from evidence import require_sealed
    for f in FILES_SEALED:
        require_sealed(str(ROOT / f))
    sib = ROOT / SIBLING / "out" / "killtest.json"
    if sib.exists() and json.load(open(sib)).get("PASS") is True:       # study #2 passed: it must be sealed too
        for f in ("DESIGN.md", "run.py", "killtest.py", "out/killtest.json"):
            require_sealed(str(ROOT / SIBLING / f))
    if json.load(open(HERE / "out" / "killtest.json")).get("PASS") is not True:
        raise RuntimeError("kill test did not pass: no run")
    if (HERE / "out" / "result.json").exists():
        raise RuntimeError("out/result.json exists: refusing to overwrite")
    if not MANIFEST.exists() or manifest_text() != MANIFEST.read_text():
        raise RuntimeError("an input file differs from the sealed inputs_manifest.txt")
    D = read(labels=True)
    if not (D["cr"].sum((1, 2)) == D["nC"]).all():
        raise RuntimeError("answers by trial do not add up to the totals")
    x = measure(D["hd"], D["cr"])
    call, st = decide(x)
    sec = secondaries(D)
    out = dict(verdict=call, call=call, rho_plus=st, bound=BOUND, n=st["n"],
               sign_note=("upper bound below 0: no rival predicts a negative rho+" if st["hi"] < 0 else None),
               by_dataset_interval_only={ds: tint(x[D["ds"] == ds]) for ds in datasets()},
               secondary_interval_only={k: tint(v) for k, v in sec.items()},
               per_subject={f"{ds}-{int(fp)}": dict(rho_plus=float(v), **{k: float(s[i]) for k, s in sec.items()})
                            for i, (ds, fp, v) in enumerate(zip(D["ds"], D["fp"], x))},
               sha={f: sha(ROOT / f) for f in FILES_SEALED},
               reading=("rho+ = co-movement of 'heard' on one trial with a correct identification answer on a LATER trial of the same "
                        "set of 18, in correlation units. ACCURACY-FOLLOWS: the 95% interval is above 0, nothing more. "
                        f"BELOW-SENSITIVITY-SIZE: the interval is below {BOUND}, the size a pure sensitivity drift gives under a "
                        "proportional-d' model fitted to totals (a model-bound size); it does not say rho+ is zero. The joint label "
                        "says both. Secondaries and single datasets are intervals, never calls."))
    json.dump(out, open(HERE / "out" / "result.json", "x"), indent=1, default=float)
    print(out["verdict"], "rho+", out["rho_plus"])


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode not in ("pool", "check", "manifest", "run"):
        raise SystemExit("usage: run.py pool | check | manifest | run")
    {"pool": pool, "check": check, "run": run,
     "manifest": lambda: (MANIFEST.write_text(manifest_text()), print("wrote", MANIFEST.name, sha(MANIFEST)))}[mode]()
