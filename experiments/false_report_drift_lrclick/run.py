"""Round 26 #2 (audit of round 25 #2 on new subjects): do reports of a sound that was not there rise when the real
sound is heard more? DRAFT, not sealed.

    .venv/bin/python -I experiments/false_report_drift_lrclick/run.py check     # label-free: totals, world fit, bound, gate arithmetic
    .venv/bin/python -I experiments/false_report_drift_lrclick/run.py manifest  # label-free, before sealing: writes inputs_manifest.txt
    .venv/bin/python -I experiments/false_report_drift_lrclick/run.py run       # sealed only: pairs no-sound answers with their set -> out/result.json

Everything follows DESIGN.md. killtest.py imports the reader, the measure, the calls and the worlds from this file.
Seeds fixed. Writes only to this folder. Behaviour only. The logs are untrusted: they are read from the zip in memory
and parsed as text (split on tabs, int()); nothing is unpacked, executed or imported. The reader is copied from
experiments/click_drift_localise/run.py (study #1, same logs, sealed together); the pooling decision is made there.

Data (both CC BY 4.0, Stockholm University figshare; experiments/click_drift_localise/DATA.md):
  LRclick  Eklund, Gerdfeldter & Wiens 2021, 10.17045/sthlmuni.13067018.   AAN3  the same lab 2020, 10.17045/sthlmuni.9724280.
Both: 800 trials = 40 sets of 20 = 9 + 9 stimuli + 2 with no sound, order random inside a set. "Heard" = rating 2 or 3.

What stays blind until `run` is WHICH no-sound trial each false report belongs to:
  read(labels=False)  per subject: `heard` on every stimulus trial, where the no-sound trials sit, and the TOTAL
                      number of false reports over the 80 no-sound trials.
  read(labels=True)   the real run only: also the answer on each no-sound trial.
The real C, and any link between a real no-sound answer and the heard rate of its set or block, is computed only in
`run`. The identification answers (`correct`) are never read here (that is study #1's blind variable).
"""
import hashlib, json, re, sys, zipfile
from pathlib import Path

import numpy as np
from scipy import optimize, stats

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NTRIAL, NSET, PER_SET, NSTIM, NCATCH = 800, 40, 20, 18, 2
NCLICK, NNO = NSET * NSTIM, NSET * NCATCH            # 720 stimulus trials, 80 no-sound trials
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
POOL_AAN3 = True                  # the pooling decision of study #1 (its DESIGN.md section 3, out/pool_check.log)
AAN3_UNUSABLE = {}
BOUND = 0.0132                    # model-bound size of C in the pure criterion world (DESIGN.md section 5)
VARIANTS = ("PLAIN", "NO-NEIGHBOUR")   # set rate over the set's 18 stimulus trials / without the no-sound trial's two neighbours
SEED = 20261311
FILES_SEALED = ["experiments/false_report_drift_lrclick/DESIGN.md", "experiments/false_report_drift_lrclick/run.py",
                "experiments/false_report_drift_lrclick/killtest.py", "experiments/click_drift_localise/DATA.md",
                "experiments/false_report_drift_lrclick/out/killtest.json", "experiments/false_report_drift_lrclick/inputs_manifest.txt"]
SIBLING = "experiments/click_drift_localise"         # study #1 reads the same logs: sealed together (ruling 2)
MANIFEST = HERE / "inputs_manifest.txt"
CALLS = ("FALSE-REPORTS-FOLLOW", "BELOW-CRITERION-SIZE", "FALSE-REPORTS-FOLLOW-BELOW-CRITERION-SIZE", "INCONCLUSIVE")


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
    """Returns (cond, heard) and a list of structure problems. `correct` is not indexed."""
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
        trial, cond, rating, aware = (np.array([int(x) for x in col(c)]) for c in ("trial", "cond", cfg["rating"], "aware"))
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
    return dict(cond=cond, heard=(rating >= 2).astype(int)), bad


def read(labels=False):
    """Dict of arrays over the subjects (LRclick, then AAN3 if pooled), S subjects:
      ds (S,)  fp (S,)  isclick (S,800) stimulus trial or not
      hc (S,800) `heard` on stimulus trials, 0 on no-sound trials (their answers are NOT in this array)
      ci (S,80) trial index 0..799 of the no-sound trials, in time order   K (S,) total false reports
      fa (S,80) the answer on each no-sound trial: ONLY if labels (the sealed run)."""
    out = dict(ds=[], fp=[], isclick=[], hc=[], ci=[], K=[], fa=[])
    for ds in datasets():
        cfg = DS[ds]
        for fp, text in sorted(logs(ds).items()):
            if fp in cfg["excluded"] or (ds == "AAN3" and fp in AAN3_UNUSABLE):
                continue
            c, bad = parse(ds, text)
            if bad:
                raise RuntimeError(f"{ds} fp{fp:02d}: {bad}")
            click = c["cond"] != cfg["catch"]
            out["ds"].append(ds); out["fp"].append(fp); out["isclick"].append(click)
            out["hc"].append(np.where(click, c["heard"], 0)); out["ci"].append(np.flatnonzero(~click))
            out["K"].append(int(c["heard"][~click].sum()))
            if labels:
                out["fa"].append(c["heard"][~click])
    D = {k: np.array(v) for k, v in out.items() if k != "fa" or labels}
    n = D["hc"].sum(1)
    if ((n == 0) | (n == NCLICK)).any():
        raise RuntimeError("a subject has a heard rate of 0 or 1")
    return D


# ------------------------------------------------------------------ measurement
def set_rates(hc, isclick, ci):
    """For each no-sound trial, the heard rate of the stimulus trials of its set of 20.
    PLAIN: all 18. NO-NEIGHBOUR: without the trial just before and just after the no-sound trial (when they are
    stimulus trials of the same set): 16 to 18 trials. Returns {variant: (S,80)}. Ratings on stimulus trials only."""
    S = hc.shape[0]
    rows = np.arange(S)[:, None]
    ssum = hc.reshape(S, NSET, PER_SET).sum(2)[rows, ci // PER_SET]
    drop, ndrop = np.zeros(ci.shape), np.zeros(ci.shape)
    for step, edge in ((-1, 0), (1, PER_SET - 1)):
        ok = (ci % PER_SET != edge)
        j = np.clip(ci + step, 0, NTRIAL - 1)
        ok = ok & isclick[rows, j]
        drop += ok * hc[rows, j]; ndrop += ok
    return {"PLAIN": ssum / NSTIM, "NO-NEIGHBOUR": (ssum - drop) / (NSTIM - ndrop)}


def measure(hc, isclick, ci, fa, variant):
    """C per subject (THE tested measure) = mean over the 80 no-sound trials of (false report - the subject's
    false-report rate) x (heard rate of the stimulus trials of the same set - the subject's heard rate)."""
    R = set_rates(hc, isclick, ci)[variant]
    p = hc.sum(1) / NCLICK
    return ((fa - fa.mean(1, keepdims=True)) * (R - p[:, None])).mean(1)


def measure_block(hc, isclick, ci, fa):
    """Secondary, interval only: the same with the heard rate of the 90 stimulus trials of the block of 100."""
    S = hc.shape[0]
    R = hc.reshape(S, 8, 100).sum(2)[np.arange(S)[:, None], ci // 100] / 90.0
    return ((fa - fa.mean(1, keepdims=True)) * (R - (hc.sum(1) / NCLICK)[:, None])).mean(1)


def tint(x):
    """Two-sided 95% t-interval over subjects."""
    x = np.asarray(x, float)
    n = len(x)
    if n < 3:
        return dict(mean=float(x.mean()) if n else None, sd=None, lo=-np.inf, hi=np.inf, n=n)
    h = stats.t.ppf(0.975, n - 1) * x.std(ddof=1) / np.sqrt(n)
    return dict(mean=float(x.mean()), sd=float(x.std(ddof=1)), lo=float(x.mean() - h), hi=float(x.mean() + h), n=n)


def decide(x, bound=None):
    """DESIGN.md section 5. FOLLOW: lower bound > 0. BELOW: upper bound < BOUND. Both: the joint label."""
    bound = BOUND if bound is None else bound
    st = tint(x)
    follow, below = st["lo"] > 0, st["hi"] < bound
    call = CALLS[2] if follow and below else CALLS[0] if follow else CALLS[1] if below else CALLS[3]
    return call, st


# ------------------------------------------------------------------ worlds fitted to totals (check and killtest.py)
_X, _W = np.polynomial.hermite_e.hermegauss(80)
_W = _W / _W.sum()


def lag1(D):
    """Per subject: correlation of `heard` between stimulus trials next to each other in time (ratings on stimuli only)."""
    out = []
    for h, c in zip(D["hc"], D["isclick"]):
        m = c[:-1] & c[1:]
        out.append(np.corrcoef(h[:-1][m], h[1:][m])[0, 1])
    return np.array(out)


def fit(D):
    """Per-subject world parameters from totals only.
      p, F    heard rate on stimuli, false-report rate.   v, b  variance over the 40 sets of the set heard rate, binomial.
      sigma   SD of the set state (criterion shift) in z units; sized as in study #1: the set-rate variance above
              binomial, clipped at 0 per subject and scaled by one factor per dataset so that its mean is the real
              mean; Var(P) = 18/17 x that.
      zHk, zFk  Phi^-1(rate) sqrt(1 + sigma^2): P(heard | u) = Phi(zHk + sigma u), P(false report | u) = Phi(zFk + sigma u)
              have the real totals as their means. A subject with no false report has none.
      zFk_half  the same for half the shift on no-sound trials (HALF world).
      carry   {h, zH, zF}: the carry-over worlds (no state): the cut moves by -/+ h after a heard / not-heard rating
              on the trial before (any trial type). h per dataset, solved so that the mean lag-1 correlation of
              `heard` between neighbouring stimulus trials equals the real one (CARRY: all of it; CARRY_HALF: half)."""
    hc = D["hc"]
    S = len(hc)
    p, F = hc.sum(1) / NCLICK, D["K"] / NNO
    v = (hc.reshape(S, NSET, PER_SET).sum(2) / NSTIM).var(1, ddof=1)
    b = p * (1 - p) / NSTIM
    ex = v - b
    varP, scale = np.zeros(S), {}
    for ds in sorted(set(D["ds"])):
        m = D["ds"] == ds
        scale[ds] = float(ex[m].sum() / np.maximum(ex[m], 0).sum())
        varP[m] = NSTIM / (NSTIM - 1) * scale[ds] * np.maximum(ex[m], 0)
    z0 = stats.norm.ppf(p)
    PU = lambda i, s: stats.norm.cdf(z0[i] * np.sqrt(1 + s * s) + s * _X)
    vP = lambda i, s: float((PU(i, s) ** 2) @ _W - (PU(i, s) @ _W) ** 2)
    sigma = np.array([0.0 if varP[i] <= 0 else optimize.brentq(lambda s: vP(i, s) - varP[i], 1e-6, 6.0, xtol=1e-12) for i in range(S)])
    with np.errstate(divide="ignore"):
        zF0 = stats.norm.ppf(F)
    l1 = lag1(D)
    P = dict(p=p, F=F, v=v, b=b, sigma=sigma, varP=varP, scale=scale, zHk=z0 * np.sqrt(1 + sigma ** 2),
             zFk=zF0 * np.sqrt(1 + sigma ** 2), zFk_half=zF0 * np.sqrt(1 + sigma ** 2 / 4), lag1=l1, carry={})
    pi = 0.9 * p + 0.1 * F                                  # P(the trial before was rated heard), stationary
    def chain(h):
        zH = np.array([optimize.brentq(lambda z: pi[i] * stats.norm.cdf(z + h) + (1 - pi[i]) * stats.norm.cdf(z - h) - p[i], -8, 8) for i in range(S)])
        zF = np.array([optimize.brentq(lambda z: pi[i] * stats.norm.cdf(z + h) + (1 - pi[i]) * stats.norm.cdf(z - h) - F[i], -12, 8) if F[i] > 0 else -np.inf for i in range(S)])
        return zH, zF
    for nm, share in (("CARRY", 1.0), ("CARRY_HALF", 0.5)):
        h = np.zeros(S)
        for ds in sorted(set(D["ds"])):
            m = D["ds"] == ds
            def gap(hh):
                zH, _ = chain(hh)
                return (stats.norm.cdf(zH + hh) - stats.norm.cdf(zH - hh))[m].mean() - share * l1[m].mean()
            h[m] = optimize.brentq(gap, 1e-4, 2.0, xtol=1e-6)
        zH, zF = np.empty(S), np.empty(S)
        for hv in np.unique(h):
            a, c = chain(hv)
            zH[h == hv], zF[h == hv] = a[h == hv], c[h == hv]
        P["carry"][nm] = dict(h=h, zH=zH, zF=zF)
    return P


def expect(P, share, n_eff=NSTIM):
    """Arithmetic, no simulation. Per subject, in the world where the no-sound trials get `share` of the criterion
    shift (1 CRITERION, 0.5 HALF, 0 SENS):
      E C = (39/40) Cov over states of (P false report, P heard)   (39/40: the subject's own false-report rate holds
            the set's two no-sound trials);
      sampling variance of C ~ { E[(F_u(1-F_u) + (F_u-F)^2) ((P_u-p)^2 + P_u(1-P_u)/n_eff)] - Cov^2 } / 80."""
    PU = stats.norm.cdf(P["zHk"][:, None] + P["sigma"][:, None] * _X)
    zF = {1.0: P["zFk"], 0.5: P["zFk_half"], 0.0: stats.norm.ppf(np.maximum(P["F"], 1e-300))}[share]
    FU = np.where(P["F"][:, None] > 0, stats.norm.cdf(zF[:, None] + share * P["sigma"][:, None] * _X), 0.0)
    p, F = P["p"][:, None], P["F"][:, None]
    cov = ((FU - F) * (PU - p)) @ _W
    var = (((FU * (1 - FU) + (FU - F) ** 2) * ((PU - p) ** 2 + PU * (1 - PU) / n_eff)) @ _W - cov ** 2) / NNO
    return cov * (1 - NCATCH / NNO), var


def null_var(R, K):
    """Exact variance per subject of C when the K false reports are dealt at random over the 80 no-sound trials:
    C = (1/80) sum of fa_t (R_t - mean R), so Var = K(80-K) / (80 x 79) x sum (R_t - mean R)^2 / 80^2."""
    return K * (NNO - K) / (NNO * (NNO - 1.0)) * ((R - R.mean(1, keepdims=True)) ** 2).sum(1) / NNO ** 2


def gate_arithmetic(D, P, bound, variant):
    """The gates' expected pass rates by arithmetic (normal approximation at a fixed SE). Between-subject variation
    of the true C is added to the SE of every synthetic world."""
    S = len(P["p"])
    t = stats.t.ppf(0.975, S - 1)
    N = stats.norm.cdf
    R = set_rates(D["hc"], D["isclick"], D["ci"])[variant]
    A = dict(S=S, t=float(t), variant=variant, null=dict(mean=0.0, se=float(np.sqrt(null_var(R, D["K"]).sum()) / S)))
    n_eff = NSTIM if variant == "PLAIN" else NSTIM - 1.8
    for nm, share in (("sens", 0.0), ("crit", 1.0), ("half", 0.5)):
        e, var = expect(P, share, n_eff)
        A[nm] = dict(mean=float(e.mean()), se=float(np.sqrt(var.mean() + e.var(ddof=1)) / np.sqrt(S)),
                     sd_between=float(e.std(ddof=1)), sd_sampling=float(np.sqrt(var.mean())))
    def rates(mu, se):
        lo_pos = 1 - N((t * se - mu) / se)
        joint = max(0.0, N((bound - t * se - mu) / se) - N((t * se - mu) / se))
        return dict(follow_alone=float(lo_pos - joint), below_alone=float(N((bound - t * se - mu) / se) - joint), joint=float(joint))
    for k in (1.0, 1.3, 1.6):
        A[f"x{k}"] = {w: rates(A[w]["mean"], k * A[w]["se"]) for w in ("null", "sens", "crit", "half")}
    r = A["x1.0"]
    A["gates"] = {"G1 NULL BELOW >= 0.80": r["null"]["below_alone"], "G2 SENS BELOW >= 0.80": r["sens"]["below_alone"],
                  "G3 CRITERION FOLLOW >= 0.80": r["crit"]["follow_alone"],
                  "G4 NULL FOLLOW (alone or joint) <= 0.07": r["null"]["follow_alone"] + r["null"]["joint"],
                  "G5 SENS FOLLOW (alone or joint) <= 0.07": r["sens"]["follow_alone"] + r["sens"]["joint"],
                  "G6 CRITERION BELOW (alone or joint) <= 0.07": r["crit"]["below_alone"] + r["crit"]["joint"]}
    A["detection_gates_ok"] = bool(min(A["gates"][g] for g in list(A["gates"])[:3]) >= 0.90)
    # truth on the bound (G6): the true C is right-skewed over subjects, so the upper bound misses a little more
    # often than 0.025. First-order (Johnson) correction: + skew / (6 sqrt(S)) x phi(t) (2 t^2 + 1).
    e, var = expect(P, 1.0, n_eff)
    skew = float(stats.skew(e) * e.var() ** 1.5 / (e.var() + var.mean()) ** 1.5)
    A["crit_skew"] = skew
    A["G6_skew_corrected"] = float(A["gates"]["G6 CRITERION BELOW (alone or joint) <= 0.07"] + skew / (6 * np.sqrt(S)) * stats.norm.pdf(t) * (2 * t * t + 1))
    return A


def synth(D, P, world, idx, rng):
    """One synthetic study on the subjects idx (their real trial order, synthetic answers): (hc, fa).
      SENS / CRITERION / HALF  set state u ~ N(0,1): P(heard) = Phi(zHk + sigma u) on stimuli; on no-sound trials
                               Phi(zF + share x sigma u), share 0 / 1 / 0.5.
      CARRY / CARRY_HALF       no state; every rating moves the next trial's cut by h (heard: more likely heard)."""
    isclick, n = D["isclick"][idx], len(idx)
    e = rng.standard_normal((n, NTRIAL))
    if world in ("CARRY", "CARRY_HALF"):
        c = P["carry"][world]
        z = np.where(isclick, c["zH"][idx][:, None], c["zF"][idx][:, None])
        heard, prev = np.zeros((n, NTRIAL), int), np.zeros(n)
        for k in range(NTRIAL):
            heard[:, k] = e[:, k] + z[:, k] + c["h"][idx] * prev > 0
            prev = 2.0 * heard[:, k] - 1
    else:
        share = {"SENS": 0.0, "CRITERION": 1.0, "HALF": 0.5}[world]
        zF = {0.0: stats.norm.ppf(np.maximum(P["F"], 1e-300)), 1.0: P["zFk"], 0.5: P["zFk_half"]}[share][idx]
        zF = np.where(P["F"][idx] > 0, zF, -np.inf)
        shift = np.repeat(P["sigma"][idx][:, None] * rng.standard_normal((n, NSET)), PER_SET, axis=1)
        heard = (e + np.where(isclick, P["zHk"][idx][:, None] + shift, zF[:, None] + share * shift) > 0).astype(int)
    ci = D["ci"][idx]
    return np.where(isclick, heard, 0), heard[np.arange(n)[:, None], ci]


def deal(K, rng):
    """NULL: each subject's real NUMBER of false reports dealt at random over the 80 no-sound trials."""
    fa = (np.arange(NNO)[None, :] < K[:, None]).astype(int)
    return rng.permuted(fa, axis=1)


# ------------------------------------------------------------------ modes
def check():
    rng = np.random.default_rng(SEED + 1)
    D = read(labels=False)
    if "fa" in D:
        raise RuntimeError("label-free modes must not load the no-sound answers by trial")
    S = len(D["fp"])
    P = fit(D)
    print(f"{S} subjects: " + ", ".join(f"{ds} {int((D['ds'] == ds).sum())}" for ds in datasets()) + f"; excluded LRclick {sorted(DS['LRclick']['excluded'])}, AAN3 {sorted(AAN3_UNUSABLE)}")
    for ds in datasets() + ("all",):
        m = np.ones(S, bool) if ds == "all" else D["ds"] == ds
        print(f"[{ds}] totals: heard {P['p'][m].mean():.3f}; false reports {int(D['K'][m].sum())} in {int(m.sum()) * NNO} (rate mean {P['F'][m].mean():.3f}, median {np.median(P['F'][m]):.3f}; "
              f"subjects with none {int((D['K'][m] == 0).sum())}, with fewer than 3: {int((D['K'][m] < 3).sum())})")
        print(f"[{ds}] set heard-rate variance {P['v'][m].mean():.4f}, binomial {P['b'][m].mean():.4f}, above binomial {(P['v'] - P['b'])[m].mean():.4f}; Var(P) mean {P['varP'][m].mean():.4f}; "
              f"sigma median {np.median(P['sigma'][m]):.3f}; lag-1 correlation of heard {P['lag1'][m].mean():.3f}; carry-over h {P['carry']['CARRY']['h'][m][0]:.3f} (half: {P['carry']['CARRY_HALF']['h'][m][0]:.3f})")
    e1, v1 = expect(P, 1.0)
    PU = stats.norm.cdf(P["zHk"][:, None] + P["sigma"][:, None] * _X)
    vP = (PU ** 2) @ _W - (PU @ _W) ** 2
    print(f"BOUND re-derived (pure criterion world, mean over subjects of E C): {e1.mean():.5f}  = (39/40) x mean Cov(F_u, P_u) {e1.mean() * 40 / 39:.5f}")
    print(f"   spec 0.0071 (planner's analytic check 0.0059). Mean slope Cov / Var(P): {e1.sum() * 40 / 39 / vP.sum():.3f}; mean Var(P) {vP.mean():.4f}")
    with np.errstate(divide="ignore", invalid="ignore"):
        sl = stats.norm.pdf(stats.norm.ppf(P["F"])) / stats.norm.pdf(stats.norm.ppf(P["p"]))
    print(f"   first-order check: mean over subjects of phi(zF)/phi(zH) x Var(P) = {np.mean(sl * P['varP']):.5f}; at the group means {stats.norm.pdf(stats.norm.ppf(P['F'].mean())) / stats.norm.pdf(stats.norm.ppf(P['p'].mean())):.3f} x {P['varP'].mean():.4f}")
    for ds in datasets():
        m = D["ds"] == ds
        print(f"   [{ds}] alone: {e1[m].mean():.5f} (between-subject SD {e1[m].std(ddof=1):.4f})")
    if BOUND is None:
        print("BOUND is not fixed yet: set BOUND in run.py to the re-derived value before any kill test")
        return
    if abs(BOUND - e1.mean()) > 6e-5:
        raise RuntimeError(f"BOUND {BOUND} is not the re-derived {e1.mean():.5f}")
    print(f"BOUND fixed at {BOUND}.")
    ok = True
    for variant in VARIANTS:
        A = gate_arithmetic(D, P, BOUND, variant)
        print(f"[{variant}] t critical {A['t']:.3f} ({S - 1} df)")
        for w in ("null", "sens", "crit", "half"):
            x = A[w]
            print(f"   {w:5s} E C {x['mean']:+.5f}; SE of the group mean {x['se']:.5f}" + (f" (sampling SD {x['sd_sampling']:.4f}, between-subject SD of the truth {x['sd_between']:.4f})" if w != "null" else " (exact, from the real ratings and totals)"))
        for k in (1.0, 1.3, 1.6):
            print(f"   SE x {k}: " + "; ".join(f"{w} F {r['follow_alone']:.3f} B {r['below_alone']:.3f} J {r['joint']:.3f}" for w, r in A[f"x{k}"].items()))
        print("   GATE ARITHMETIC (before any simulation; F/B = label alone, J = joint):")
        for g, val in A["gates"].items():
            print(f"      {g}: {val:.3f}")
        print(f"      G6 with the skew of the true C over subjects ({A['crit_skew']:.2f}): {A['G6_skew_corrected']:.3f}")
        print("      every >= 0.80 gate is >= 0.90 by arithmetic:", A["detection_gates_ok"], "" if A["detection_gates_ok"] else " <-- STOP: do not run the kill test")
        ok = ok and A["detection_gates_ok"]
        fa = deal(D["K"], rng)
        call, st = decide(measure(D["hc"], D["isclick"], D["ci"], fa, variant))
        print(f"   ONE RANDOM DEAL (pipeline check only, no meaning): {call}; C {st['mean']:+.5f} [{st['lo']:+.5f}, {st['hi']:+.5f}] n {st['n']}")
    if (HERE / "out" / "result.json").exists():
        raise RuntimeError("out/result.json already exists")
    print("inputs manifest:", "matches" if MANIFEST.exists() and MANIFEST.read_text() == manifest_text() else "MISSING OR STALE (run.py manifest)")
    print("check OK: no no-sound answer was paired with its set or block; no identification answer was read")


def run():
    sys.path.insert(0, str(ROOT / "experiments" / "rules"))
    from evidence import require_sealed
    for f in FILES_SEALED:
        require_sealed(str(ROOT / f))
    sib = ROOT / SIBLING / "out" / "killtest.json"
    if sib.exists() and json.load(open(sib)).get("PASS") is True:       # study #1 passed: it must be sealed too
        for f in ("DESIGN.md", "run.py", "killtest.py", "out/killtest.json"):
            require_sealed(str(ROOT / SIBLING / f))
    kt = json.load(open(HERE / "out" / "killtest.json"))
    if kt.get("PASS") is not True or kt.get("variant") not in VARIANTS:
        raise RuntimeError("kill test did not pass: no run")
    if (HERE / "out" / "result.json").exists():
        raise RuntimeError("out/result.json exists: refusing to overwrite")
    if not MANIFEST.exists() or manifest_text() != MANIFEST.read_text():
        raise RuntimeError("an input file differs from the sealed inputs_manifest.txt")
    variant = kt["variant"]                                             # fixed by the kill test's carry-over rule
    D = read(labels=True)
    if not (D["fa"].sum(1) == D["K"]).all():
        raise RuntimeError("no-sound answers by trial do not add up to the totals")
    a = (D["hc"], D["isclick"], D["ci"], D["fa"])
    C = measure(*a, variant)
    call, st = decide(C)
    other = [v for v in VARIANTS if v != variant][0]
    sec = {f"C_{other}_set_rate": measure(*a, other), "C_block_scale": measure_block(*a)}
    r25 = dict(dataset="AAN4 (round 25 #2, sealed)", C=0.0032, lo=-0.0027, hi=0.0092, bound=0.0106)
    out = dict(verdict=call, call=call, C=st, bound=BOUND, n=st["n"], set_rate_variant=variant,
               by_dataset_interval_only={ds: tint(C[D["ds"] == ds]) for ds in datasets()},
               secondary_interval_only={k: tint(v) for k, v in sec.items()},
               in_units_of_own_bound_description_only=dict(this_study={k: st[k] / BOUND for k in ("mean", "lo", "hi")},
                                                           round25_AAN4={k: r25[k] / r25["bound"] for k in ("C", "lo", "hi")}),
               per_subject={f"{ds}-{int(fp)}": dict(C=float(c), false_reports=int(k), **{n: float(s[i]) for n, s in sec.items()})
                            for i, (ds, fp, c, k) in enumerate(zip(D["ds"], D["fp"], C, D["K"]))},
               sha={f: sha(ROOT / f) for f in FILES_SEALED},
               reading=("C = mean over the 80 no-sound trials of (false report - rate) x (heard rate of the same set's stimulus trials - "
                        "the subject's heard rate). FALSE-REPORTS-FOLLOW: the 95% interval is above 0, nothing more; a carry-over of "
                        "one rating into the next can also give it (DESIGN.md sections 2 and 8). BELOW-CRITERION-SIZE: the interval is "
                        f"below {BOUND}, the size a pure criterion drift gives under an equal-variance detection model fitted to "
                        "totals (a model-bound size); it does not say C is zero. The joint label says both. Secondaries and single "
                        "datasets are intervals, never calls."))
    json.dump(out, open(HERE / "out" / "result.json", "x"), indent=1, default=float)
    print(out["verdict"], "C", out["C"], "| set rate:", variant)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode not in ("check", "manifest", "run"):
        raise SystemExit("usage: run.py check | manifest | run")
    {"check": check, "run": run, "manifest": lambda: (MANIFEST.write_text(manifest_text()), print("wrote", MANIFEST.name, sha(MANIFEST)))}[mode]()
