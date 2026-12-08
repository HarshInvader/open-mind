"""Round 25 #2: when the same tone is heard more in some blocks, do reports of a tone that was not there rise too? DRAFT, not sealed.

    .venv/bin/python -I experiments/false_report_drift/run.py check     # label-free: heard-rate drift, null SE, criterion-world arithmetic
    .venv/bin/python -I experiments/false_report_drift/run.py manifest  # label-free, before sealing: writes inputs_manifest.txt
    .venv/bin/python -I experiments/false_report_drift/run.py run       # sealed only: pairs no-tone answers with their block -> out/result.json

Everything follows DESIGN.md. killtest.py imports the measure and the calls from this file. Seeds fixed. Writes only to
this folder. Behaviour only: no EEG and no response time is read. The data files are untrusted: they are parsed as
text (split on tabs, int()), never executed or imported. Reader copied from experiments/aan4_miss_rt/run.py.

Data: Eklund, Gerdfeldter & Wiens 2019 ("AAN4"), figshare 10.17045/sthlmuni.8281406, CC BY 4.0
(experiments/aan4_miss_rt/DATA.md). Log columns: fp, trial, block, cond (0 threshold tone, 1 clearly audible tone,
2 no tone), level, gonogo, pressed, RT, aware, trigger.

What stays blind until `run` is WHICH BLOCK each no-tone answer belongs to:
  read(fa_by_block=False)  per block: heard rate on threshold tones, share of audible tones rated "not heard".
                           No-tone answers are only summed over the three blocks of an instruction (30 trials).
  read(fa_by_block=True)   the real run only: also the number of false reports in each block.
The real C, and any link between real false reports and the real heard rate of a block, is computed only in `run`.
"""
import hashlib, json, sys
from pathlib import Path

import numpy as np
from scipy import optimize, stats

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "datasets" / "local" / "r25_aan4_logs"
LOGS = DATA / "data" / "log"
HEADER = ["fp", "trial", "block", "cond", "level", "gonogo", "pressed", "RT", "aware", "trigger"]
NTRIAL, NBLOCK, PER_BLOCK = 600, 6, 100
N_THR, N_AUD, N_NOTONE = 80, 10, 10      # per block
EXCLUDED = {50: "authors' exclusion: stopped after half the experiment (AAN4_behavior.R; 52 subjects in the paper)"}
SLOPE = 0.365                     # spec: phi(1.43) / phi(0.13), equal-variance detection at heard 0.44, false reports 0.077
DRIFT_SPEC = 0.029                # spec: the measured real heard-rate drift (mean over subjects of the sum over blocks of centred heard rate squared)
BOUND = 0.0106                    # spec: SLOPE x DRIFT_SPEC, fixed there
FLOOR = 40                        # subjects, else INCONCLUSIVE
SEED = 20261227
FILES_SEALED = ["experiments/false_report_drift/DESIGN.md", "experiments/false_report_drift/run.py",
                "experiments/false_report_drift/killtest.py", "experiments/aan4_miss_rt/DATA.md",
                "experiments/false_report_drift/out/killtest.json", "experiments/false_report_drift/inputs_manifest.txt"]
MANIFEST = HERE / "inputs_manifest.txt"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def log_files():
    fs = sorted(LOGS.glob("fp*/AAN4_fp*.txt"))
    if len(fs) != 53:
        raise RuntimeError(f"expected 53 behaviour logs, found {len(fs)}")
    return fs


def input_files():
    return [ROOT / "experiments" / "rules" / "evidence.py", DATA / "AAN4_beh_data_and_R_scripts.zip"] + log_files()


def manifest_text():
    return "".join(f"{sha(f)}  {f.relative_to(ROOT).as_posix()}\n" for f in input_files())


# ------------------------------------------------------------------ reading (text only)
def rows(f, cols):
    """Yield tuples of the named columns (strings) for the 600 trial rows. Only the named columns are indexed."""
    L = f.read_text(encoding="ascii", errors="strict").splitlines()
    if [x.strip() for x in L[6].split("\t")] != HEADER:
        raise RuntimeError(f"{f.name}: unexpected header")
    body = [l.split("\t") for l in L[7:] if l.strip()]
    if len(body) != NTRIAL or any(len(r) != len(HEADER) for r in body):
        raise RuntimeError(f"{f.name}: expected {NTRIAL} rows of {len(HEADER)} fields")
    ix = [HEADER.index(c) for c in cols]
    for r in body:
        yield tuple(r[i].strip() for i in ix)


def read(fa_by_block=False):
    """Returns dict of arrays over the 52 subjects. Axis 1: instruction (0 "press if heard", 1 "press if not heard").
    Axis 2: that instruction's three blocks, in time order.
      subj (S,)   h (S,2,3) heard rate on the 80 threshold tones of the block
      slip (S,2,3) share of the 10 clearly audible tones rated "not heard" (tag for rival d)
      K (S,2)     false reports summed over the instruction's 30 no-tone trials
      block (S,2,3) block number 1..6
      fa (S,2,3)  false reports in the block (0..10): ONLY if fa_by_block (the sealed run)."""
    out = dict(subj=[], h=[], slip=[], K=[], block=[], fa=[])
    pol = []
    for f in log_files():
        s = int(f.stem.split("fp")[1])
        if s in EXCLUDED:
            continue
        R = np.array([[int(x) for x in r] for r in rows(f, ("trial", "block", "cond", "gonogo", "pressed", "aware"))])
        if list(R[:, 0]) != list(range(1, NTRIAL + 1)) or list(R[:, 1]) != [1 + i // PER_BLOCK for i in range(NTRIAL)]:
            raise RuntimeError(f"fp{s}: trial / block columns are not 1..600 in six blocks of 100")
        blk, cond, go, pr, aw = R[:, 1], R[:, 2], R[:, 3], R[:, 4], R[:, 5]
        if not (set(cond) <= {0, 1, 2} and set(go) <= {0, 1} and set(pr) <= {0, 1} and set(aw) <= {0, 1}):
            raise RuntimeError(f"fp{s}: unexpected codes")
        for b in range(1, NBLOCK + 1):
            m = blk == b
            if len(set(go[m])) != 1:
                raise RuntimeError(f"fp{s}: the instruction changes inside block {b}")
            if ((cond[m] == 0).sum(), (cond[m] == 1).sum(), (cond[m] == 2).sum()) != (N_THR, N_AUD, N_NOTONE):
                raise RuntimeError(f"fp{s}: block {b} is not 80 threshold, 10 audible, 10 no-tone")
        pol.append({g: ((aw[go == g] == pr[go == g]).all(), (aw[go == g] == 1 - pr[go == g]).all()) for g in (0, 1)})
        bl = {g: sorted(set(blk[go == g])) for g in (0, 1)}
        if len(bl[0]) != 3 or len(bl[1]) != 3:
            raise RuntimeError(f"fp{s}: not three blocks per instruction")
        out["subj"].append(s)
        out["block"].append([bl[g] for g in (0, 1)])
        out["h"].append([[aw[(blk == b) & (cond == 0)].mean() for b in bl[g]] for g in (0, 1)])
        out["slip"].append([[1 - aw[(blk == b) & (cond == 1)].mean() for b in bl[g]] for g in (0, 1)])
        out["K"].append([int(aw[(go == g) & (cond == 2)].sum()) for g in (0, 1)])
        if fa_by_block:
            out["fa"].append([[int(aw[(blk == b) & (cond == 2)].sum()) for b in bl[g]] for g in (0, 1)])
    # which gonogo code is "press if NOT heard": `aware` = 1 - pressed there, = pressed in the other, in every row
    cand = [g for g in (0, 1) if all(p[g][1] and p[1 - g][0] for p in pol)]
    if len(cand) != 1:
        raise RuntimeError("cannot fix the instruction code: `aware` is not press / no-press by instruction in every row")
    nh = cand[0]
    D = {k: np.array(v) for k, v in out.items() if k != "fa" or fa_by_block}
    if nh == 0:                                   # put "press if heard" on index 0
        for k in ("h", "slip", "K", "block") + (("fa",) if fa_by_block else ()):
            D[k] = D[k][:, ::-1].copy()
    D["nh_code"] = nh
    hit, fa, ctl = D["h"].mean((0, 2)), D["K"].mean(0) / 30, 1 - D["slip"].mean((0, 2))
    for g in (0, 1):
        if not (fa[g] < 0.25 and hit[g] > fa[g] + 0.1 and ctl[g] > 0.85 and ctl[g] > hit[g] + 0.1):
            raise RuntimeError(f"'heard' rates do not have the expected polarity: no tone {fa[g]:.3f}, threshold {hit[g]:.3f}, audible {ctl[g]:.3f}")
    return D


# ------------------------------------------------------------------ measurement
def centre(h):
    """Heard rate centred within instruction (rival e)."""
    return h - h.mean(-1, keepdims=True)


def measure(h, fa):
    """C per subject (THE tested measure) = sum over the six blocks of (false-report rate in the block) x (heard rate
    on threshold tones in the block, centred within instruction). h, fa: (S,2,3); fa in counts of 10."""
    return ((fa / N_NOTONE) * centre(h)).sum((-1, -2))


def measure_clean(h, fa, slip):
    """Secondary, interval only (rival d): C over the blocks with no clearly audible tone rated "not heard". Heard
    rate re-centred over an instruction's clean blocks; an instruction counts with >= 2 clean blocks. nan if none."""
    out = np.full(h.shape[0], np.nan)
    for s in range(h.shape[0]):
        tot, used = 0.0, False
        for g in (0, 1):
            m = slip[s, g] == 0
            if m.sum() >= 2:
                hh = h[s, g][m]
                tot += float(((fa[s, g][m] / N_NOTONE) * (hh - hh.mean())).sum()); used = True
        if used:
            out[s] = tot
    return out


def tint(x):
    """Two-sided 95% t-interval over subjects."""
    x = np.asarray(x, float)
    n = len(x)
    if n < 3:
        return dict(mean=float(x.mean()) if n else None, sd=None, lo=-np.inf, hi=np.inf, n=n)
    h = stats.t.ppf(0.975, n - 1) * x.std(ddof=1) / np.sqrt(n)
    return dict(mean=float(x.mean()), sd=float(x.std(ddof=1)), lo=float(x.mean() - h), hi=float(x.mean() + h), n=n)


def decide(C):
    """DESIGN.md section 5. FOLLOW: lower bound > 0. BELOW: upper bound < BOUND. Both, or neither: INCONCLUSIVE."""
    st = tint(C)
    follow, below = st["lo"] > 0, st["hi"] < BOUND
    if st["n"] < FLOOR or follow == below:
        return "INCONCLUSIVE", st
    return ("FALSE-REPORTS-FOLLOW" if follow else "BELOW-CRITERION-SIZE"), st


# ------------------------------------------------------------------ label-free worlds (used by check and killtest.py)
def deal(K, rng):
    """Null: each instruction's false reports are dealt at random over its 30 no-tone trials (10 per block)."""
    fa = np.empty(K.shape + (3,), int)
    for i in np.ndindex(K.shape):
        fa[i] = rng.multivariate_hypergeometric([N_NOTONE] * 3, int(K[i]))
    return fa


def drift(h):
    """Per subject: sum over the six blocks of the centred heard rate, squared."""
    return (centre(h) ** 2).sum((-1, -2))


def null_se(h, K):
    """Exact SE of the group mean of C when false reports are dealt at random (hypergeometric), given the real heard
    rates and the real totals. Var per instruction = sum(hc^2) / 100 x p(1-p) x 10 x 30 / 29, p = K / 30."""
    p = K / 30.0
    v = ((centre(h) ** 2).sum(-1) / N_NOTONE ** 2 * p * (1 - p) * N_NOTONE * 30 / 29).sum(-1)
    return float(np.sqrt(v.sum()) / len(v)), v


_X, _W = np.polynomial.hermite_e.hermegauss(60)
_W = _W / _W.sum()


def criterion_rates(D, sigma):
    """Equal-variance detection, one criterion per block: c_b = c + d_b, d_b ~ N(0, sigma). Per subject and
    instruction the mean rates stay at the real totals: P(heard) = Phi(zH + d), P(false report) = Phi(zF + d), with
    zH = Phi^-1(H) sqrt(1 + sigma^2) (so that E Phi(zH + d) = H exactly); same for F. F = 0 stays 0.
    Returns pH, pF at the quadrature nodes: (S,2,nodes)."""
    H = D["h"].mean(-1)
    F = D["K"] / 30.0
    k = np.sqrt(1 + sigma ** 2)
    d = sigma * _X
    with np.errstate(divide="ignore"):
        zH, zF = stats.norm.ppf(H) * k, stats.norm.ppf(F) * k
    return stats.norm.cdf(zH[..., None] + d), stats.norm.cdf(zF[..., None] + d), zH, zF


def criterion_expect(D, sigma):
    """Arithmetic, no simulation: expected drift and expected C per subject in the criterion world.
    Three blocks centred: E sum(hc^2) = 2 [Var(pH) + E pH(1-pH) / 80]; E C = 2 Cov(pF, pH). Summed over instructions."""
    pH, pF, _, _ = criterion_rates(D, sigma)
    mH, mF = pH @ _W, pF @ _W
    varH = (pH ** 2) @ _W - mH ** 2
    cov = (pH * pF) @ _W - mH * mF
    dr = (2 * (varH + ((pH * (1 - pH)) @ _W) / N_THR)).sum(-1)
    return dr, (2 * cov).sum(-1), (2 * varH).sum(-1)


def calibrate(D, target):
    """sigma (z units) at which the criterion world's expected heard-rate drift equals the target."""
    return float(optimize.brentq(lambda s: criterion_expect(D, s)[0].mean() - target, 1e-4, 2.0, xtol=1e-10))


# ------------------------------------------------------------------ modes
def check():
    rng = np.random.default_rng(SEED + 1)
    D = read(fa_by_block=False)
    if "fa" in D:
        raise RuntimeError("label-free modes must not load false reports by block")
    S = len(D["subj"])
    h, K = D["h"], D["K"]
    print(f"{S} subjects ({len(EXCLUDED)} excluded: {EXCLUDED}); 'press if not heard' is gonogo == {D['nh_code']}")
    print(f"heard rate, threshold tone: press-if-heard {h[:, 0].mean():.3f}, press-if-not-heard {h[:, 1].mean():.3f}; all {h.mean():.3f}")
    print(f"false reports (totals only): {int(K.sum())} in {S * 60} no-tone trials; rate press-if-heard {K[:, 0].mean() / 30:.3f}, press-if-not-heard {K[:, 1].mean() / 30:.3f}; "
          f"subjects with none {int((K.sum(1) == 0).sum())}; per subject median {np.median(K.sum(1)):.0f} (max {K.sum(1).max()})")
    print(f"audible tones rated 'not heard' (rival d tag): mean share {D['slip'].mean():.3f}; blocks with any {float((D['slip'] > 0).mean()):.3f}")
    dr = drift(h)
    Hm = h.mean(-1)
    binom_plain = (2 * Hm * (1 - Hm) / N_THR).sum(-1)
    print(f"heard-rate drift (sum over blocks of centred heard rate squared): mean {dr.mean():.4f} (spec {DRIFT_SPEC}); "
          f"binomial expectation {binom_plain.mean():.4f}; ratio {dr.mean() / binom_plain.mean():.2f}; excess {dr.mean() - binom_plain.mean():.4f}")
    se0, v = null_se(h, K)
    hw = stats.t.ppf(0.975, S - 1) * se0
    print(f"NULL arithmetic (exact, no simulation): SE of mean C {se0:.5f}; half-width {hw:.5f}; per-subject SD median {np.sqrt(np.median(v)):.4f}")
    z = (BOUND - hw) / se0
    print(f"   G1 BELOW at 0 needs C < {BOUND - hw:.5f}: z {z:.2f}, P {stats.norm.cdf(z) - 0.025:.3f} (minus the 0.025 called FOLLOW);  G3 FOLLOW at 0: 0.025")
    sig = calibrate(D, dr.mean())
    edr, eC, etrue = criterion_expect(D, sig)
    print(f"CRITERION world arithmetic (no simulation): sigma {sig:.4f} z units gives expected drift {edr.mean():.4f}, of which criterion {etrue.mean():.4f} and binomial {edr.mean() - etrue.mean():.4f}")
    print(f"   expected C {eC.mean():.5f} (bound {BOUND}; ratio {eC.mean() / BOUND:.2f}); implied slope C / criterion part {eC.mean() / etrue.mean():.3f} (spec {SLOPE})")
    for nm, se in (("null SE", se0), ("null SE x 1.15", 1.15 * se0)):
        hw2 = stats.t.ppf(0.975, S - 1) * se
        print(f"   with {nm}: G2 FOLLOW needs C > {hw2:.5f}: P {1 - stats.norm.cdf((hw2 - eC.mean()) / se):.3f};  G4 BELOW needs C < {BOUND - hw2:.5f}: P {stats.norm.cdf((BOUND - hw2 - eC.mean()) / se):.3f}")
    fa = deal(K, rng)
    call, st = decide(measure(h, fa))
    sc = tint(measure_clean(h, fa, D["slip"])[~np.isnan(measure_clean(h, fa, D["slip"]))])
    print(f"   ONE RANDOM DEAL (pipeline check only, no meaning): {call}; C {st['mean']:+.5f} [{st['lo']:+.5f}, {st['hi']:+.5f}] n {st['n']}; clean-block C n {sc['n']}")
    if (HERE / "out" / "result.json").exists():
        raise RuntimeError("out/result.json already exists")
    print("inputs manifest:", "matches" if MANIFEST.exists() and MANIFEST.read_text() == manifest_text() else "MISSING OR STALE (run.py manifest)")
    print("check OK: no no-tone answer was paired with its block")


def run():
    sys.path.insert(0, str(ROOT / "experiments" / "rules"))
    from evidence import require_sealed
    for f in FILES_SEALED:
        require_sealed(str(ROOT / f))
    if json.load(open(HERE / "out" / "killtest.json")).get("PASS") is not True:
        raise RuntimeError("kill test did not pass: no run")
    if (HERE / "out" / "result.json").exists():
        raise RuntimeError("out/result.json exists: refusing to overwrite")
    if not MANIFEST.exists() or manifest_text() != MANIFEST.read_text():
        raise RuntimeError("an input file differs from the sealed inputs_manifest.txt")
    D = read(fa_by_block=True)
    if not (D["fa"].sum(-1) == D["K"]).all():
        raise RuntimeError("false reports by block do not add up to the totals")
    C = measure(D["h"], D["fa"])
    call, st = decide(C)
    Cc = measure_clean(D["h"], D["fa"], D["slip"])
    out = dict(verdict=call, call=call, C=st, bound=BOUND, n=st["n"],
               C_clean_blocks_secondary_interval_only=tint(Cc[~np.isnan(Cc)]),
               rival_d_tag=dict(mean_share_audible_not_heard=float(D["slip"].mean()), share_of_blocks_tagged=float((D["slip"] > 0).mean())),
               heard_rate_drift=float(drift(D["h"]).mean()),
               per_subject={int(s): dict(C=float(c), C_clean=None if np.isnan(k) else float(k), false_reports=int(n))
                            for s, c, k, n in zip(D["subj"], C, Cc, D["K"].sum(1))},
               sha={f: sha(ROOT / f) for f in FILES_SEALED},
               reading=("C = sum over blocks of (false-report rate) x (heard rate on threshold tones, centred within instruction). "
                        "FALSE-REPORTS-FOLLOW: the 95% interval is above 0, nothing more. BELOW-CRITERION-SIZE: the interval is below "
                        "0.0106, the spec's size for pure criterion drift; it does not say the co-movement is zero. "
                        "The clean-block C is an interval, never a call."))
    json.dump(out, open(HERE / "out" / "result.json", "x"), indent=1, default=float)
    print(out["verdict"], "C", out["C"], "| clean blocks", out["C_clean_blocks_secondary_interval_only"])


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode not in ("check", "manifest", "run"):
        raise SystemExit("usage: run.py check | manifest | run")
    {"check": check, "run": run, "manifest": lambda: (MANIFEST.write_text(manifest_text()), print("wrote", MANIFEST.name, sha(MANIFEST)))}[mode]()
