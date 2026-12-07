"""Round 23 #2 (audit): is round 21 #1's early seen advantage at matched contrast a slow-state effect made by the
staircase? Design: DESIGN.md. Data: ds006171 (CC0), prep in ../tg_jitter_audit/out/prep_eog.

    python -I run.py check      # label-free: join, scorer and identity checks, anchors, one pseudo-label pass
    python -I run.py manifest   # label-free, before sealing: writes inputs_manifest.txt (sha256 of every input)
    python -I run.py run        # sealed only: reads the answers -> out/result.json (refuses to overwrite one)

Loaders, the trial-to-events join, the 37 posterior channels, the EOG regression of both pairs, the common decoder
and the contrast matching are round 21 #1's (../late_location/run.py), imported, not copied; the one copied block
(`scores`, which must return per-trial scores) is asserted equal to the original in `check`.
Answers (124/125) are paired with EEG trials in run() only. killtest.py imports the measurement from this file.
"""
import hashlib, importlib.util, json, sys
from pathlib import Path

import numpy as np
from scipy.stats import t as tdist

if not __debug__:
    raise RuntimeError("do not run with -O: the reused round 21 #1 join guards are assert statements")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "out"
MANIFEST = HERE / "inputs_manifest.txt"
_sp = importlib.util.spec_from_file_location("late_location_run", ROOT / "experiments" / "late_location" / "run.py")
R = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(R)     # round 21 #1 pipeline (loads VK.match, RK.counts)

FILES_SEALED = ["experiments/slow_state_audit/DESIGN.md", "experiments/slow_state_audit/run.py",
                "experiments/slow_state_audit/killtest.py", "experiments/slow_state_audit/out/killtest.json",
                "experiments/slow_state_audit/inputs_manifest.txt",
                "experiments/late_location/run.py", "experiments/ds006171_van/killtest.py",
                "experiments/ds006171_r/killtest.py", "experiments/tg_jitter_audit/prep_tg.py",
                "experiments/ds006171_van/prep.py"]

STRATUM = 16                     # stimulus trials per block (file order, catch and rejected trials counted): about 39 s
SECONDARY = (8, 32)              # reported, interval only
LO_BOUND, HI_BOUND = 0.042, 0.085   # one third and two thirds of round 21 #1's +0.127
MIN_INFO = 10.0                  # a subject needs this much pair information on each side at 16-trial strata
MIN_SUBJ = R.MIN_SUBJ            # 24: floor for any call
SEED = 20261212


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def manifest_text():
    return "".join(f"{sha(f)}  {f.relative_to(ROOT).as_posix()}\n" for f in R.input_files())


# ------------------------------------------------------------------ data
def load(sub, read_answers=False):
    """Round 21 #1's load (kept Gabor trials with a contrast; early features FE = 2 bins, 100-225 ms, 37 posterior
    channels; EE = HEOG and VEOG bins), plus each kept trial's position among ALL stimulus trials (`idx`)."""
    d = R.load(sub, read_answers=read_answers)
    if "y" not in d:
        return d
    z = np.load(R.SRC / f"{sub}.npz")
    code, con = z["code"], z["contrast"]
    k = z["keep"] & np.isin(code, list(R.GAB)) & np.isfinite(con)
    if read_answers:
        ans = R.join(sub, code, con, True)
        k &= ans >= 0
        if not np.array_equal(ans[k], d["ans"]):
            raise RuntimeError(f"{sub}: answers differ from the round 21 #1 loader's")
    idx = np.where(k)[0]
    if len(idx) != d["n"] or not np.array_equal(np.array([R.GAB[c] for c in code[idx]]), d["y"]) \
            or not np.array_equal(con[idx].astype(float), d["con"]):
        raise RuntimeError(f"{sub}: trial positions do not reproduce the round 21 #1 loader's trials")
    if not np.all(d["con"] > 0):
        raise RuntimeError(f"{sub}: non-positive contrast")
    d.update(idx=idx, n_stim=int(len(code)), lnc=np.log(d["con"]))
    return d


def strata(idx, y, size):
    """Same-side stratum id: block of `size` consecutive stimulus trials x Gabor side. Side = id % 2."""
    return (idx // size) * 2 + y


# ------------------------------------------------------------------ measurement
def scores(F, E, y, aware, folds):
    """Per-trial cross-validated score on round 21 #1's common decoder (copied from R.window_auc: EOG regressed and
    z-scored within the training fold; class means = unweighted mean of the seen and unseen cell means; covariance
    pooled within the four cells, Ledoit-Wolf). One row per CV repeat. `check` asserts it equals the original."""
    cell = 2 * y + aware
    sc = np.zeros((R.NREP, len(y)))
    for r in range(R.NREP):
        for f in range(R.KFOLD):
            te = folds[r] == f; tr = ~te
            Rtr = np.c_[np.ones(tr.sum()), E[tr]]; Rte = np.c_[np.ones(te.sum()), E[te]]
            B = np.linalg.lstsq(Rtr, F[tr], rcond=None)[0]
            Ftr, Fte = F[tr] - Rtr @ B, F[te] - Rte @ B
            m, sd = Ftr.mean(0), Ftr.std(0) + 1e-9
            Ftr, Fte = (Ftr - m) / sd, (Fte - m) / sd
            ctr = cell[tr]
            mu = np.stack([Ftr[ctr == c].mean(0) for c in range(4)])
            sc[r, te] = Fte @ R.lw_dir(Ftr - mu[ctr], (mu[2] + mu[3]) / 2 - (mu[0] + mu[1]) / 2)
    return sc


def centre(x, st):
    _, inv = np.unique(st, return_inverse=True)
    return x - (np.bincount(inv, x) / np.bincount(inv))[inv]


def evidence(sc, y, lnc, st):
    """Signed evidence e = score toward the trial's true side, residualised on ln contrast within side. The slope is
    fitted inside the 16-trial same-side strata (both centred by stratum), so it is a local contrast slope and is
    not shaped by slow drift. It uses no answer."""
    e = (2 * y - 1) * sc
    for side in (0, 1):
        k = y == side
        lc = centre(lnc[k], st[k])
        den = float((lc ** 2).sum())
        if den <= 0:
            raise RuntimeError("ln contrast does not vary inside any stratum")
        e[k] = e[k] - float((centre(e[k], st[k]) * lc).sum() / den) * (lnc[k] - lnc[k].mean())
    return e


def gbar(e, y, aware):
    """A trial's own share of the side AUC: the fraction of opposite-side trials it is ordered correctly against
    (e_i + e_k > 0; ties 0.5), averaged with EQUAL weight over the seen and the unseen opposite-side trials.
    Identity (asserted in check): sum over sides of [mean gbar(seen) - mean gbar(unseen)] = AUC(seen) - AUC(unseen)."""
    g = np.zeros(len(e))
    for side in (0, 1):
        i = np.where(y == side)[0]
        for a in (0, 1):
            ref = np.sort(e[(y == 1 - side) & (aware == a)])
            if len(ref) == 0:
                raise RuntimeError("empty side x awareness cell")
            lo, hi = np.searchsorted(ref, -e[i], "left"), np.searchsorted(ref, -e[i], "right")
            g[i] += 0.5 * (len(ref) - hi + 0.5 * (hi - lo)) / len(ref)
    return g


def strat_diff(g, aware, st):
    """Seen - unseen mean of g inside strata, strata weighted by n_seen n_unseen / n (least squares with one
    intercept per stratum), computed per side and summed over the two sides. Returns (D, information per side)."""
    u, inv = np.unique(st, return_inverse=True)
    n, ns = np.bincount(inv).astype(float), np.bincount(inv, aware).astype(float)
    nu = n - ns
    ok = (ns > 0) & (nu > 0)
    dif = np.zeros(len(u))
    dif[ok] = np.bincount(inv, g * aware)[ok] / ns[ok] - np.bincount(inv, g * (1 - aware))[ok] / nu[ok]
    w = np.where(ok, ns * nu / n, 0.0)
    D, info = 0.0, []
    for side in (0, 1):
        k = (u % 2) == side
        info.append(float(w[k].sum()))
        if info[-1] <= 0:
            return float("nan"), info
        D += float((w[k] * dif[k]).sum() / w[k].sum())
    return D, info


def measure(d, F, E, aware, P):
    """One subject. D_w (primary): stratified seen - unseen side AUC at 100-225 ms, 16-trial same-side strata.
    Also 8- and 32-trial strata, no strata (D_all: side only), and round 21 #1's contrast-matched difference on the
    same scores (D_match). Averages over the CV repeats (and matchings)."""
    y, idx = d["y"], d["idx"]
    st16 = strata(idx, y, STRATUM)
    sc = scores(F, E, y, aware, P["folds"])
    out = {k: [] for k in ("D_w", "D_8", "D_32", "D_all", "D_match")}
    info = None
    for r in range(R.NREP):
        g = gbar(evidence(sc[r], y, d["lnc"], st16), y, aware)
        Dw, info = strat_diff(g, aware, st16)
        out["D_w"].append(Dw)
        for size in SECONDARY:
            out[f"D_{size}"].append(strat_diff(g, aware, strata(idx, y, size))[0])
        out["D_all"].append(strat_diff(g, aware, y)[0])
        out["D_match"].append(np.mean([R.auc(sc[r][S[1]], sc[r][S[0]]) - R.auc(sc[r][U[1]], sc[r][U[0]])
                                       for S, U in P["matches"]]))
    res = {k: float(np.mean(v)) for k, v in out.items()}
    res.update(info=info, pairs=P["pairs"], dlnc=P["dlnc"])
    return res


def eligible_plan(d, aware, rng):
    """Round 21 #1's eligibility (cells >= 15, median matched pairs >= 10 per hemifield) and its folds and
    matchings, plus the information floor. Returns (plan, None) or (None, reason). Uses labels, never EEG."""
    P = R.plan(d["y"], aware, d["con"], rng)
    if not P["ok"]:
        return None, P["why"]
    info = strat_diff(np.zeros(d["n"]), aware, strata(d["idx"], d["y"], STRATUM))[1]
    if min(info) < MIN_INFO:
        return None, f"pair information on one side {min(info):.1f} < {MIN_INFO}"
    return P, None


def group(x):
    """Mean over subjects and the two-sided 95% t-interval (spec rule 1)."""
    x = np.asarray(x, float)
    if len(x) < 3 or not np.all(np.isfinite(x)):
        raise RuntimeError("group(): too few subjects or a non-finite value")
    m, se = float(x.mean()), float(x.std(ddof=1) / np.sqrt(len(x)))
    h = float(tdist.ppf(0.975, len(x) - 1)) * se
    return dict(mean=m, se=se, lo=m - h, hi=m + h, n=int(len(x)))


def call(st):
    if st["n"] < MIN_SUBJ:
        return "INCONCLUSIVE"
    ts, ss = st["lo"] > LO_BOUND, st["hi"] < HI_BOUND
    if ts and ss:                              # an interval wholly inside (0.042, 0.085): neither rival
        return "INCONCLUSIVE"
    return "TRIAL-SPECIFIC" if ts else "SLOW-STATE" if ss else "INCONCLUSIVE"


def subjects_loaded(read_answers=False):
    return {s: load(s, read_answers=read_answers) for s in R.subjects()}


# ------------------------------------------------------------------ modes
def check():
    rng = np.random.default_rng(SEED + 1)
    D = subjects_loaded(False)                             # join asserted inside; reads NO answer
    res, excl, at = {}, {}, []
    for s, d in D.items():
        if "y" not in d:
            excl[s] = f"kept Gabor trials {d['n_kept_gabor']} < {R.MIN_TRIALS}"
            continue
        h, m, _, _ = R.RK.counts(s)                        # behaviour totals only
        aw = np.zeros(d["n"], int); aw[rng.choice(d["n"], int(round(d["n"] * h / (h + m))), replace=False)] = 1
        P, why = eligible_plan(d, aw, rng)
        if P is None:
            excl[s] = why
            continue
        sc = scores(d["FE"], d["EE"], d["y"], aw, P["folds"])
        ref = R.window_auc(d["FE"], d["EE"], d["y"], aw, P)
        mine = [np.mean([R.auc(sc[r][X[1]], sc[r][X[0]]) for r in range(R.NREP) for X in (M[k] for M in P["matches"])]) for k in (0, 1)]
        if abs(mine[0] - ref["seen"]) > 1e-9 or abs(mine[1] - ref["unseen"]) > 1e-9:
            raise RuntimeError(f"{s}: scores() does not reproduce round 21 #1's window_auc")
        st16 = strata(d["idx"], d["y"], STRATUM)
        for r in range(R.NREP):                            # identity: unstratified gbar difference = AUC difference
            e = evidence(sc[r], d["y"], d["lnc"], st16)
            a = [R.auc(e[(d["y"] == 1) & (aw == k)], -e[(d["y"] == 0) & (aw == k)]) for k in (1, 0)]
            if abs(strat_diff(gbar(e, d["y"], aw), aw, d["y"])[0] - (a[0] - a[1])) > 1e-9:
                raise RuntimeError(f"{s}: gbar identity fails")
        res[s] = measure(d, d["FE"], d["EE"], aw, P)
        at.append(R.pooled_auc(d["FE"], d["EE"], d["y"], rng.permutation(d["n"]) % R.KFOLD))
        print(f"{s}: join ok; kept {d['n']} of {d['n_stim']} stimulus trials; info per side {[round(v, 1) for v in res[s]['info']]}; "
              f"pairs {res[s]['pairs']}", flush=True)
    S = list(res)
    print(f"{len(S)} eligible; excluded {excl}")
    print(f"all-trial side AUC 100-225 ms, EOG regressed (label-free): {np.mean(at):.3f} (planner anchor 0.612)")
    print(f"median kept trials {np.median([D[s]['n'] for s in S]):.0f}; median pair information, 16-trial strata "
          f"{np.median([sum(res[s]['info']) for s in S]):.1f} (random pseudo-labels at real counts)")
    for k in ("D_w", "D_8", "D_32", "D_all", "D_match"):
        g = group([res[s][k] for s in S])
        print(f"   PSEUDO-LABELS (pipeline check only) {k}: {g['mean']:+.4f}, SE {g['se']:.4f}, 95% [{g['lo']:+.4f}, {g['hi']:+.4f}]"
              + (f" -> {call(g)}" if k == "D_w" else ""))
    if (OUT / "result.json").exists():
        raise RuntimeError("out/result.json already exists")
    print("inputs manifest:", "matches" if MANIFEST.exists() and MANIFEST.read_text() == manifest_text() else "MISSING OR STALE (python -I run.py manifest)")
    print("check OK: no answer was read")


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
    if not MANIFEST.exists() or manifest_text() != MANIFEST.read_text():
        raise RuntimeError("an input file differs from the sealed inputs_manifest.txt")
    rng = np.random.default_rng(SEED)
    D = subjects_loaded(True)                              # the only place an answer meets an EEG trial
    res, excl = {}, {}
    for s, d in D.items():                                 # answer polarity: 124 = seen = hit, 125 = unseen = miss
        h, m, cr, fa = R.RK.counts(s)
        if not fa < cr:
            raise RuntimeError(f"{s}: false alarms not below correct rejections: answer polarity suspect")
        if (d["n_seen_all"], d["n_unseen_all"]) != (h, m):
            raise RuntimeError(f"{s}: seen/unseen totals differ from ds006171_r counts()")
        if [h, m] != K["behaviour_counts"][s]:
            raise RuntimeError(f"{s}: behaviour totals differ from those used in the kill test")
    for s, d in D.items():
        if "y" not in d:
            excl[s] = f"kept Gabor trials {d['n_kept_gabor']} < {R.MIN_TRIALS}"
            continue
        aw = np.asarray(d["ans"], int)
        if set(np.unique(aw)) - {0, 1}:
            raise RuntimeError(f"{s}: answer outside 0/1")
        P, why = eligible_plan(d, aw, rng)
        if P is None:
            excl[s] = why
            continue
        res[s] = dict(measure(d, d["FE"], d["EE"], aw, P), n_seen=int(aw.sum()), n_unseen=int((1 - aw).sum()))
        print(s, {k: round(res[s][k], 3) for k in ("D_w", "D_all", "D_match")}, flush=True)
    S = list(res)
    out = dict(n_eligible=len(S), excluded=excl, bounds=[LO_BOUND, HI_BOUND], stratum_trials=STRATUM)
    if len(S) < MIN_SUBJ:
        out.update(verdict="INCONCLUSIVE", reason=f"fewer than {MIN_SUBJ} eligible subjects")
    else:
        st = group([res[s]["D_w"] for s in S])
        out.update(verdict=call(st), D_w=st,
                   secondary={k: group([res[s][k] for s in S]) for k in ("D_8", "D_32", "D_all", "D_match")},   # intervals only, no call
                   D_match_minus_D_w=group([res[s]["D_match"] - res[s]["D_w"] for s in S]),   # interval only: evidence for a slow state
                   D_all_note="D_all is not comparable with D_w (reads -0.022 in the NULL kill-test world)",
                   median_pair_information=float(np.median([sum(res[s]["info"]) for s in S])))
    out["per_subject"] = res
    out["sha"] = {f: sha(ROOT / f) for f in FILES_SEALED}
    out["reading"] = ("Verdict = the call on D_w alone (DESIGN.md 5, 8). TRIAL-SPECIFIC: the seen advantage survives inside 39 s "
                      "same-side strata; state changes faster than 39 s are not excluded. SLOW-STATE bounds D_w below 0.085; "
                      "it does not show the within-stratum difference is zero, and on its own it is not evidence of a slow state "
                      "(a no-effect world also gets it): read D_match_minus_D_w for that. Not blind: round 21 #1's seen/unseen results were public.")
    OUT.mkdir(exist_ok=True)
    if (OUT / "result.json").exists():
        raise RuntimeError("out/result.json exists: refusing to overwrite")
    (OUT / "result.json").write_text(json.dumps(out, indent=1) + "\n")
    print(out["verdict"], {k: round(v, 4) for k, v in out.get("D_w", {}).items()})


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "check":
        check()
    elif mode == "manifest":
        MANIFEST.write_text(manifest_text()); print("wrote", MANIFEST.name, len(R.input_files()), "files", sha(MANIFEST))
    elif mode == "run":
        run()
    else:
        raise SystemExit(__doc__)
