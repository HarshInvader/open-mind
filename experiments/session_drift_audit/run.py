"""Round 24 #2 (audit): at a fixed sound level, is the late heard-vs-unheard decoder difference made by drift over the
session, or does it hold inside blocks? Design: DESIGN.md. Data: Sergent et al. 2021 decoder outputs (CC BY 4.0),
datasets/local/sergent2021_decoded.

    python -I run.py check      # label-free: structure, behaviour totals, behaviour-only weights, label-free drift facts,
                                #             one pseudo-rating pass
    python -I run.py manifest   # writes inputs_manifest.txt (sha256 of every input file)
    python -I run.py run        # sealed only: pairs ratings with outputs -> out/result.json (refuses to overwrite one)

Ratings meet decoder outputs in compute() only, and compute() is called by run() alone, after its guards. behaviour()
and real_weights() load the trialinfo array alone (ratings with blocks and levels: behaviour with behaviour).
load_outputs() and order() read the block, level and timing columns and the decoder output, never columns 3-5
(correct, response side, audibility).

Reused unchanged from sealed modules: experiments/below_cut_identity/run.py (trialinfo reader, output loader,
least-squares residual, within-subject difference and weight) and, through it, experiments/false_alarm_late/run.py
(file list, window mean, block-centring, the no-sound SD unit, the weighted group interval, sha).
"""
import importlib.util, json, sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "out"
MANIFEST = HERE / "inputs_manifest.txt"
REUSED = [ROOT / "experiments" / "below_cut_identity" / "run.py", ROOT / "experiments" / "false_alarm_late" / "run.py"]
FILES_SEALED = ["experiments/session_drift_audit/DESIGN.md", "experiments/session_drift_audit/run.py",
                "experiments/session_drift_audit/killtest.py", "experiments/session_drift_audit/out/killtest.json",
                "experiments/session_drift_audit/inputs_manifest.txt", "experiments/below_cut_identity/run.py",
                "experiments/false_alarm_late/run.py"]
CODE = ["experiments/session_drift_audit/run.py", "experiments/session_drift_audit/killtest.py",
        "experiments/below_cut_identity/run.py", "experiments/false_alarm_late/run.py"]   # hashed into killtest.json


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


B = _load(REUSED[0], "below_cut_identity_run")
F = B.F
sha, subject_files, group, residual, subject_d = F.sha, F.subject_files, F.group, B.residual, B.subject_d
NO_SOUND = F.NO_SOUND

LEVELS = (3, 4, 5)              # authors' level codes for -11, -9, -7 dB
CUT = 3                         # the authors' "heard" criterion: audibility >= 3 of 10; unheard = rated < 3
MIN_EACH = 10                   # a subject needs this many heard, and unheard, trials at -11 to -7 dB
FLOOR = 15                      # eligible subjects needed for any call
SIZE = 1.1                      # the spec's expected across-session difference (no-sound SD units)
LO_BOUND, HI_BOUND = 0.37, 0.73  # one third and two thirds of 1.1 (spec, fixed)
T_COL = 6                       # first timing column of trialinfo (sample index of the trial; label-free)
SEED = 20261225


def input_files():
    return [ROOT / "experiments" / "rules" / "evidence.py"] + REUSED + subject_files()


def manifest_text():
    return "".join(f"{sha(f)}  {f.relative_to(ROOT).as_posix()}\n" for f in input_files())


def behaviour():
    """Per-subject behaviour totals at -11 to -7 dB: per level, n trials and n rated >= 3. No decoder output is loaded."""
    out = {}
    for f in subject_files():
        b = B.trialinfo(f)
        lev = {f"L{L}": dict(n=int((b["level"] == L).sum()), n_heard=int(((b["level"] == L) & (b["aud"] >= CUT)).sum()))
               for L in LEVELS}
        nh = sum(c["n_heard"] for c in lev.values())
        out[f.stem] = dict(n=sum(c["n"] for c in lev.values()), n_heard=nh,
                           n_unheard=sum(c["n"] for c in lev.values()) - nh, levels=lev)
    return out


def eligible(C):
    return [s for s, c in C.items() if c["n_heard"] >= MIN_EACH and c["n_unheard"] >= MIN_EACH]


def check_polarity(C, subs):
    """Behaviour only: the share rated >= 3 must rise from -11 to -7 dB in every subject, or 'heard' is mis-coded."""
    for s in subs:
        l = C[s]["levels"]
        if not l["L5"]["n_heard"] / l["L5"]["n"] > l["L3"]["n_heard"] / l["L3"]["n"]:
            raise RuntimeError(f"{s}: the share rated >= {CUT} does not rise from -11 to -7 dB")


def order(f):
    """Label-free trial order: block, level and first timing column. File order must be time order."""
    T = np.load(f)["trialinfo"][:, [0, 1, T_COL]]
    block, t = T[:, 0].astype(int), T[:, 2]
    if not (np.all(np.diff(t) > 0) and np.all(np.diff(block) >= 0)):
        raise RuntimeError(f"{f.stem}: file order is not time order")
    half = np.zeros(len(block), int)
    for b in np.unique(block):
        i = np.flatnonzero(block == b)
        half[i[len(i) // 2:]] = 1                       # second half of the block's kept trials
    return dict(block=block, level=T[:, 1].astype(int), t=t, half=half)


def load_outputs():
    """Label-free. below_cut_identity's loader (block, level, late, early, units, wave) plus the trial order."""
    Y = B.load_outputs()
    for f in subject_files():
        o = order(f)
        y = Y[f.stem]
        if not (np.array_equal(o["block"], y["block"]) and np.array_equal(o["level"], y["level"])):
            raise RuntimeError(f"{f.stem}: order and outputs do not line up")
        y["half"], y["t"] = o["half"], o["t"]
    return Y


def cells(level, block, half=None):
    c = np.asarray(level) * 1000 + np.asarray(block) * 10
    return c if half is None else c + np.asarray(half)


def estimate(y, lab, level, block, unit, half=None):
    """One subject, trials at the target levels. D_w: heard - unheard least-squares difference inside level x block
    cells (or level x block x half). D_all: the same with level terms only (across the session). Both in no-sound SD
    units, each with its weight = sum of squared residual labels (labels, levels and blocks only)."""
    dw, ww = subject_d(y, [cells(level, block, half)], lab, unit)
    da, wa = subject_d(y, [level], lab, unit)
    return dict(D_w=dw, w_w=ww, D_all=da, w_all=wa, gap=da - dw)


def summarise(per):
    """Group intervals (two-sided 95% t over subjects). D_w and D_all: weighted by their own weights (round 23 #1's
    `group`). Gap = D_all - D_w per subject, equal weights: its sampling variance is not proportional to either weight."""
    return dict(D_w=group([p["D_w"] for p in per], [p["w_w"] for p in per]),
                D_all=group([p["D_all"] for p in per], [p["w_all"] for p in per]),
                gap=group([p["gap"] for p in per], [1.0] * len(per)))


def call(S):
    """The call rests on D_w, and only once D_all shows a contrast to audit (its lower bound above 0.73)."""
    if S["D_w"]["n"] < FLOOR:
        return "INVALID"
    if not S["D_all"]["lo"] > HI_BOUND:
        return "NO-CONTRAST"
    trial, drift = S["D_w"]["lo"] > LO_BOUND, S["D_w"]["hi"] < HI_BOUND
    if trial and drift:                     # a narrow interval inside (0.37, 0.73): neither rival, by definition
        return "INCONCLUSIVE"
    return "TRIAL-SPECIFIC" if trial else "SESSION-DRIFT" if drift else "INCONCLUSIVE"


# ---------------------------------------------------------------- pseudo-ratings (kill test and check; label-free)
SIGMA_BLOCKS = 3.0              # kernel SD of the planted latent state, in blocks
B_STATE = 2.5                   # weight of the state in the pseudo-rating score (logistic noise has SD 1.81)


def block_state(rng, blocks):
    """Planted slow state: Gaussian noise over the block sequence, smoothed (kernel SD 3 blocks), standardised over
    blocks. One value per block: it is constant inside a block, so the drift it carries is purely between blocks."""
    h = int(4 * SIGMA_BLOCKS)
    ker = np.exp(-0.5 * (np.arange(-h, h + 1) / SIGMA_BLOCKS) ** 2)
    z = np.convolve(rng.standard_normal(len(blocks) + 2 * h), ker, "valid")
    return (z - z.mean()) / z.std()


def pseudo_draw(rng, c, y):
    """Pseudo-ratings for one subject: score = B_STATE x block state + logistic noise; at each level the top trials,
    at the subject's real heard count for that level, are pseudo-heard. Uses behaviour totals only; independent of the
    decoder output. Returns the target-level trial indices, the 0/1 pseudo-rating and the state of each trial."""
    blocks = np.unique(y["block"])
    zb = block_state(rng, blocks)
    z = zb[np.searchsorted(blocks, y["block"])]
    score = B_STATE * z + rng.logistic(size=len(z))
    sel, lab = [], []
    for L in LEVELS:
        k = c["levels"][f"L{L}"]
        idx = np.flatnonzero(y["level"] == L)
        if len(idx) != k["n"]:
            raise RuntimeError("level trial counts differ between behaviour and outputs")
        l = np.zeros(len(idx), int)
        l[np.argsort(-score[idx])[:k["n_heard"]]] = 1
        sel.append(idx); lab.append(l)
    sel, lab = np.concatenate(sel), np.concatenate(lab)
    return sel, lab, z[sel]


def pseudo_study(draws, Y, subs, p=0.0, a=0.0):
    """One simulated study from per-subject draws (sel, lab, z). Planted, in the subject's unit: p on pseudo-heard
    trials (trial-specific part) and a x state on every target-level trial, whatever its pseudo-rating (drift part).
    The scaled -5 dB minus no-sound wave has a 250-600 ms mean of exactly that size (the window mean is linear)."""
    per = []
    for s in subs:
        sel, lab, z = draws[s]
        y = Y[s]["late"][sel] + Y[s]["unit_late"] * (p * lab + a * z)
        per.append(estimate(y, lab, Y[s]["level"][sel], Y[s]["block"][sel], Y[s]["unit_late"]))
    return summarise(per), per


def state_slope(draws, Y, subs):
    """Label and state arithmetic only (no decoder output): how much D_all a state wave of amplitude 1 adds, as the
    weighted group mean. D_all = p + a x this, and D_w = p exactly (the state is constant inside a cell)."""
    k, w = [], []
    for s in subs:
        sel, lab, z = draws[s]
        ks, ws = subject_d(z, [Y[s]["level"][sel]], lab, 1.0)
        k.append(ks); w.append(ws)
    return float(np.dot(k, w) / np.sum(w))


def real_weights(subs):
    """Behaviour only (trialinfo): each subject's real within-cell and across-session weights, and the share of the
    rating information that sits inside level x block cells."""
    out = {}
    for f in subject_files():
        if f.stem not in subs:
            continue
        b = B.trialinfo(f)
        m = np.isin(b["level"], LEVELS)
        lab = (b["aud"][m] >= CUT).astype(float)[:, None]
        ww = float((residual(lab, [cells(b["level"][m], b["block"][m])]) ** 2).sum())
        wa = float((residual(lab, [b["level"][m]]) ** 2).sum())
        out[f.stem] = dict(w_w=ww, w_all=wa, kept=ww / wa)
    return out


def drift_facts(Y, subs):
    """Label-free (no rating): between-block SD of the late output at the target levels, level means removed, in
    no-sound SD units, by the method of moments (variance of block means minus its sampling part)."""
    sd, raw = [], []
    for s in subs:
        y = Y[s]
        m = np.isin(y["level"], LEVELS)
        r = residual(y["late"][m][:, None], [y["level"][m]])[:, 0] / y["unit_late"]
        blk = y["block"][m]
        ub = np.unique(blk)
        n = np.array([(blk == b).sum() for b in ub]); mu = np.array([r[blk == b].mean() for b in ub])
        within = sum(((r[blk == b] - r[blk == b].mean()) ** 2).sum() for b in ub) / (len(r) - len(ub))
        v = float(np.average(mu ** 2, weights=n) - within * np.mean(1.0 / n))
        raw.append(v); sd.append(np.sqrt(max(v, 0.0)))
    return dict(between_block_var_mean=float(np.mean(raw)), between_block_sd_from_mean_var=float(np.sqrt(max(np.mean(raw), 0.0))),
                between_block_sd_median=float(np.median(sd)))


def check():
    C, Y = behaviour(), load_outputs()
    subs = eligible(C)
    print(f"{len(C)} subjects; eligible (>= {MIN_EACH} heard and >= {MIN_EACH} unheard trials at -11 to -7 dB): {len(subs)}")
    if len(subs) < FLOOR:
        raise RuntimeError("fewer eligible subjects than the floor")
    check_polarity(C, subs)
    for L in LEVELS:
        n = [C[s]["levels"][f"L{L}"]["n"] for s in subs]; h = [C[s]["levels"][f"L{L}"]["n_heard"] for s in subs]
        print(f"   level code {L}: median {int(np.median(n))} trials, median {int(np.median(h))} rated >= {CUT} (min {min(h)}, max {max(h)})")
    for s in subs:
        if Y[s]["wave_late"] <= 0:
            raise RuntimeError(f"{s}: the -5 dB minus no-sound late output is not positive")
    nb = [len(np.unique(Y[s]["block"])) for s in subs]
    span = [np.median([np.ptp(Y[s]["t"][Y[s]["block"] == b]) for b in np.unique(Y[s]["block"])]) for s in subs]
    print(f"   blocks per subject {min(nb)}-{max(nb)}; median span of a block's kept trials {np.median(span):.0f} timing samples; "
          f"session span {np.median([np.ptp(Y[s]['t']) for s in subs]):.0f}")
    W = real_weights(subs)
    rng = np.random.default_rng(SEED + 1)
    draws = {s: pseudo_draw(rng, C[s], Y[s]) for s in subs}
    S, per = pseudo_study(draws, Y, subs)
    kept_p = np.mean([p["w_w"] / p["w_all"] for p in per])
    print(f"   rating information inside level x block cells (behaviour only): real mean {np.mean([w['kept'] for w in W.values()]):.3f} "
          f"(min {min(w['kept'] for w in W.values()):.3f}); one pseudo draw {kept_p:.3f}")
    print(f"   real within-cell weight sum {sum(w['w_w'] for w in W.values()):.0f} vs pseudo {sum(p['w_w'] for p in per):.0f} "
          f"-> real sampling SE about x {np.sqrt(sum(p['w_w'] for p in per) / sum(w['w_w'] for w in W.values())):.3f} of the kill test's")
    print(f"   state slope of one pseudo draw (D_all added per unit of state amplitude): {state_slope(draws, Y, subs):.3f}")
    print("   label-free drift facts (late output, level means removed, no-sound SD units):",
          {k: round(v, 3) for k, v in drift_facts(Y, subs).items()})
    for k in ("D_w", "D_all", "gap"):
        print(f"   PSEUDO-RATINGS, nothing planted (pipeline check only): {k} {S[k]['mean']:+.3f}, SE {S[k]['se']:.3f}, "
              f"95% [{S[k]['lo']:+.3f}, {S[k]['hi']:+.3f}]")
    print("   call on that pass:", call(S))
    if (OUT / "result.json").exists():
        raise RuntimeError("out/result.json already exists")
    print("inputs manifest:", "matches" if MANIFEST.exists() and MANIFEST.read_text() == manifest_text() else "MISSING OR STALE (python -I run.py manifest)")
    if (OUT / "killtest.json").exists():
        K = json.loads((OUT / "killtest.json").read_text())
        print("kill test:", "PASS" if K.get("PASS") is True else "NOT PASSED", "| code hashes", "match" if K.get("sha") == {f: sha(ROOT / f) for f in CODE} else "DIFFER",
              "| behaviour totals", "match" if K.get("behaviour_counts") == C else "DIFFER")
    print("check OK: no rating was paired with a decoder output")


def run():
    sys.path.insert(0, str(ROOT / "experiments" / "rules"))
    from evidence import require_sealed
    for f in FILES_SEALED:
        require_sealed(str(ROOT / f))
    if not (OUT / "killtest.json").exists():
        raise RuntimeError("out/killtest.json is missing: no run")
    K = json.loads((OUT / "killtest.json").read_text())
    if K.get("PASS") is not True:
        raise RuntimeError("kill test did not pass: no run")
    if (OUT / "result.json").exists():
        raise RuntimeError("out/result.json exists: refusing to overwrite")
    if not MANIFEST.exists() or manifest_text() != MANIFEST.read_text():
        raise RuntimeError("an input file differs from the sealed inputs_manifest.txt")
    if K.get("sha") != {f: sha(ROOT / f) for f in CODE}:
        raise RuntimeError("run.py, killtest.py or a reused module changed since the kill test")
    C, Y = behaviour(), load_outputs()
    if C != K["behaviour_counts"]:
        raise RuntimeError("behaviour totals differ from those used in the kill test")
    subs = eligible(C)
    if subs != K["eligible"]:
        raise RuntimeError("eligible subjects differ from the kill test's")
    if len(subs) < FLOOR:
        raise RuntimeError("fewer eligible subjects than the floor")
    check_polarity(C, subs)
    R = {}
    for f in subject_files():                           # ratings per trial, handed to compute() below
        s = f.stem
        if s not in subs:
            continue
        b = B.trialinfo(f)
        if len(b["aud"]) != len(Y[s]["late"]) or not (np.array_equal(b["level"], Y[s]["level"]) and np.array_equal(b["block"], Y[s]["block"])):
            raise RuntimeError(f"{s}: behaviour and output trials do not line up")
        heard = (b["aud"] >= CUT).astype(int)
        for L in LEVELS:
            k = K["behaviour_counts"][s]["levels"][f"L{L}"]
            if int((b["level"] == L).sum()) != k["n"] or int(heard[b["level"] == L].sum()) != k["n_heard"]:
                raise RuntimeError(f"{s}: rating totals at level {L} differ from those used in the kill test")
        R[s] = dict(heard=heard, zero_or_heard=(b["aud"] == 0) | (b["aud"] >= CUT))
    res = compute(C, Y, R, subs)
    res["sha"] = {f: sha(ROOT / f) for f in FILES_SEALED}
    OUT.mkdir(exist_ok=True)
    (OUT / "result.json").write_text(json.dumps(res, indent=1) + "\n")
    print(res["verdict"], {k: {a: round(v, 3) for a, v in res[k].items()} for k in ("D_w", "D_all", "gap")})


def compute(C, Y, R, subs):
    """The only place a rating meets a decoder output. Called by run() alone (after its guards)."""
    def one(s, key="late", mask=None, half=False):
        y = Y[s]
        m = np.isin(y["level"], LEVELS) if mask is None else mask(s)
        lab = R[s]["heard"][m]
        if min(int(lab.sum()), int((1 - lab).sum())) < MIN_EACH:
            return None
        try:
            return estimate(y[key][m], lab, y["level"][m], y["block"][m], y["unit_" + key], y["half"][m] if half else None)
        except RuntimeError:                            # labels do not vary inside any cell: the subject adds nothing
            return None

    def many(**kw):
        per = {s: one(s, **kw) for s in subs}
        per = {s: p for s, p in per.items() if p is not None}
        if len(per) < 3:
            return dict(skipped="fewer than 3 subjects")
        return dict(summarise(list(per.values())), subjects=list(per))

    per = {s: one(s) for s in subs}
    if any(p is None for p in per.values()):
        raise RuntimeError("an eligible subject has no usable primary estimate")
    S = summarise([per[s] for s in subs])
    res = dict(verdict=call(S), D_w=S["D_w"], D_all=S["D_all"], gap=S["gap"], bounds=[LO_BOUND, HI_BOUND],
               window_ms=F.LATE, n_eligible=len(subs),
               per_subject={s: dict(per[s], n_heard=C[s]["n_heard"], n_unheard=C[s]["n_unheard"]) for s in subs})
    res["secondaries_interval_only_no_call"] = dict(
        half_block_cells=many(half=True),
        early_100_248=many(key="early"),
        rated0_vs_heard=many(mask=lambda s: np.isin(Y[s]["level"], LEVELS) & R[s]["zero_or_heard"]),
        **{f"level_code_{L}": many(mask=lambda s, L=L: Y[s]["level"] == L) for L in LEVELS})
    res["drift_facts_label_free"] = drift_facts(Y, subs)
    res["reading"] = ("Verdict = the call on D_w, made only if D_all's lower bound is above 0.73 (DESIGN.md 5, 8). TRIAL-SPECIFIC: inside "
                      "level x block cells the heard - unheard late difference is above 0.37; states faster than a block are not excluded. "
                      "SESSION-DRIFT: the difference is above 0.73 across the session and below 0.73 inside blocks; it is read as drift only "
                      "if the gap interval is above 0, and it does not say the within-block difference is zero. NO-CONTRAST: the "
                      "across-session difference is not shown to exceed 0.73, so there is nothing of the expected size to audit; no call. "
                      "gap = D_all - D_w per subject (the between-block component), equal weights. Secondaries are intervals only.")
    return res


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "check":
        check()
    elif mode == "manifest":
        MANIFEST.write_text(manifest_text()); print("wrote", MANIFEST.name, len(input_files()), "files")
    elif mode == "run":
        run()
    else:
        raise SystemExit(__doc__)
