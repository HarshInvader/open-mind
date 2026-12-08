"""Round 25 #3 (audit): how much of the auditory awareness negativity sits in slow state? DRAFT, not sealed.

    .venv/bin/python -I experiments/aan4_state_audit/run.py check     # label-free: joins, anchors by stimulus code, null-world arithmetic
    .venv/bin/python -I experiments/aan4_state_audit/run.py manifest  # label-free, before sealing: writes inputs_manifest.txt
    .venv/bin/python -I experiments/aan4_state_audit/run.py run       # sealed only: pairs real answers with EEG trials -> out/result.json

Design: DESIGN.md. Data: Eklund, Gerdfeldter & Wiens 2019 ("AAN4"), figshare 10.17045/sthlmuni.8281406, CC BY 4.0
(DATA.md). EEG prep: prep.py (label-blind). killtest.py imports the measure, the interval and the calls from here.

Where an answer may meet an EEG trial:
  answers(s)      the only reader of the `aware` column.
  shifted(h, k)   the answer sequence of the 480 threshold tones, circularly shifted by k >= 50 trials: the only
                  form in which answers reach EEG in `check` and in killtest.py.
  run()           the only place the unshifted answers are paired with EEG. The real D_all, D_w and G are computed
                  nowhere else.
"""
import hashlib, importlib.util, json, sys
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "out"
MANIFEST = HERE / "inputs_manifest.txt"
_sp = importlib.util.spec_from_file_location("aan4_state_audit_prep", HERE / "prep.py")
P = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(P)       # constants and paths; loads the behaviour-log text reader
B = P.B

FILES_SEALED = ["experiments/aan4_state_audit/DESIGN.md", "experiments/aan4_state_audit/DATA.md",
                "experiments/aan4_state_audit/run.py", "experiments/aan4_state_audit/prep.py",
                "experiments/aan4_state_audit/killtest.py", "experiments/aan4_state_audit/fetch.py",
                "experiments/aan4_state_audit/out/killtest.json", "experiments/aan4_state_audit/inputs_manifest.txt",
                "experiments/false_report_drift/run.py"]

N_THR, PER_BLOCK_THR = 480, 80
STRATUM = 16                      # consecutive threshold tones (20 trials, about 1 minute); 5 strata per block
SECONDARY = (8, 32)               # reported as intervals, no call
ANCHOR = -1.53                    # uV: the published heard - unheard difference (paper Table 2, pooled; spec)
PRECOND = 0.75                    # uV: the interval of D_all must lie beyond this, on the negative side
G_BOUND = 0.30                    # uV
MIN_CELL = 5                      # kept heard and kept unheard threshold trials needed in each instruction
FLOOR = 40                        # subjects, else INCONCLUSIVE
MIN_SHIFT = 50
SEED = 20261231


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def input_files():
    logs = [B.LOGS / f"fp{s:02d}" / f"AAN4_fp{s:02d}.txt" for s in P.SUBJECTS]
    return ([ROOT / "experiments" / "rules" / "evidence.py", P.AUTH / "bad_cha_AAN4.py"] + logs
            + [P.PREP / f"fp{s:02d}.npz" for s in P.SUBJECTS]
            + [P.AUTH / "bad_trials" / f"fp{s:02d}.txt" for s in P.SUBJECTS]
            + [P.AUTH / "icas" / f"fp{s:02d}-ica.fif" for s in P.SUBJECTS])


def manifest_text():
    return "".join(f"{sha(f)}  {f.relative_to(ROOT).as_posix()}\n" for f in input_files())


# ------------------------------------------------------------------ reading
def design(s):
    """Label-free. Block, stimulus code and the instruction on screen (`gonogo`) for the 600 trials. No answer."""
    f = B.LOGS / f"fp{s:02d}" / f"AAN4_fp{s:02d}.txt"
    R = np.array([[int(x) for x in r] for r in B.rows(f, ("trial", "block", "cond", "gonogo"))])
    if list(R[:, 0]) != list(range(1, 601)) or list(R[:, 1]) != [1 + i // 100 for i in range(600)]:
        raise RuntimeError(f"fp{s:02d}: trial / block columns are not 1..600 in six blocks of 100")
    blk, cond, go = R[:, 1], R[:, 2], R[:, 3]
    for b in range(1, 7):
        m = blk == b
        if len(set(go[m])) != 1 or ((cond[m] == 0).sum(), (cond[m] == 1).sum(), (cond[m] == 2).sum()) != (80, 10, 10):
            raise RuntimeError(f"fp{s:02d}: block {b} is not one instruction with 80 threshold, 10 audible, 10 no-tone trials")
    if sorted((go[::100] == g).sum() for g in (0, 1)) != [3, 3]:
        raise RuntimeError(f"fp{s:02d}: not three blocks per instruction")
    return blk, cond, go


def answers(s):
    """THE ONLY READER OF AN ANSWER. `aware` (1 heard, 0 not heard) for the 600 trials; checked against the key press:
    aware = pressed under one instruction and 1 - pressed under the other, in every row."""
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


def load(s):
    """Label-free. The subject's 480 threshold-tone trials in order (amp in uV, keep, instruction, position), plus
    the kept clearly audible and no-tone trials. Reads no answer."""
    z = np.load(P.PREP / f"fp{s:02d}.npz")
    blk, cond, go = design(s)
    if not np.array_equal(z["cond"], cond) or z["amp"].shape != (600,) or not np.all(np.isfinite(z["amp"])):
        raise RuntimeError(f"fp{s:02d}: prep file does not match the log's stimulus codes")
    thr = cond == 0
    pos = np.arange(N_THR)
    if not np.array_equal(blk[thr], 1 + pos // PER_BLOCK_THR):
        raise RuntimeError(f"fp{s:02d}: threshold trials are not 80 per block")
    keep = z["keep"]
    return dict(s=s, amp=z["amp"][thr].astype(float), keep=keep[thr], go=go[thr], pos=pos, thr=thr,
                amp_aud=z["amp"][(cond == 1) & keep], amp_no=z["amp"][(cond == 2) & keep],
                wave_aud=z["wave"][(cond == 1) & keep].mean(0), wave_no=z["wave"][(cond == 2) & keep].mean(0),
                times=z["times"], n_kept=int(keep.sum()))


def shifted(h, k):
    """Pseudo-answers: the subject's own answer sequence over the 480 threshold tones, circularly shifted by k."""
    k = int(k)
    if not MIN_SHIFT <= k <= N_THR - MIN_SHIFT:
        raise RuntimeError(f"shift {k} is closer than {MIN_SHIFT} trials to the real pairing")
    return np.roll(h, k)


# ------------------------------------------------------------------ measurement
def strata(pos, size):
    """Stratum id: run of `size` consecutive threshold tones inside a block (rejected trials count toward the run)."""
    return (pos // PER_BLOCK_THR) * 100 + (pos % PER_BLOCK_THR) // size


def slope(a, h, grp):
    """Least-squares heard - unheard difference of `a` with one intercept per group. Returns (difference, information);
    information = sum of squared group-centred h = sum over groups of n_heard n_unheard / n."""
    _, inv = np.unique(grp, return_inverse=True)
    hc = h - (np.bincount(inv, h) / np.bincount(inv))[inv]
    info = float((hc ** 2).sum())
    return (float((a * hc).sum() / info) if info > 1e-9 else float("nan")), info


def measure(a, h, go, pos, keep):
    """One subject; the arguments cover the 480 threshold tones in order. Returns None if not eligible.
    D_all  heard - unheard amplitude, instruction terms only (uV; the published negativity is negative)
    D_w    the same inside 16-tone strata
    G      D_w - D_all = -(D_all - D_w): positive when part of the negativity sits between strata"""
    k = np.asarray(keep, bool)
    a, h, go, pos = a[k], np.asarray(h, float)[k], go[k], pos[k]
    for g in (0, 1):
        if min((h[go == g] == 1).sum(), (h[go == g] == 0).sum()) < MIN_CELL:
            return None
    D_all, I_all = slope(a, h, go)
    D_w, I_w = slope(a, h, strata(pos, STRATUM))
    out = dict(D_all=D_all, D_w=D_w, G=D_w - D_all, info_all=I_all, info_w=I_w, n_heard=int(h.sum()), n_unheard=int((1 - h).sum()))
    for size in SECONDARY:
        out[f"D_{size}"] = slope(a, h, strata(pos, size))[0]
    out["D_block"] = slope(a, h, pos // PER_BLOCK_THR)[0]
    if not all(np.isfinite(out[q]) for q in ("D_all", "D_w", "D_8", "D_32", "D_block")):
        return None
    return out


def tint(x):
    """Mean over subjects and the two-sided 95% t-interval (spec rule 1)."""
    x = np.asarray(x, float)
    n = len(x)
    if n < 3 or not np.all(np.isfinite(x)):
        return dict(mean=None, se=None, lo=-np.inf, hi=np.inf, n=n)
    m, se = float(x.mean()), float(x.std(ddof=1) / np.sqrt(n))
    hw = float(stats.t.ppf(0.975, n - 1)) * se
    return dict(mean=m, se=se, lo=m - hw, hi=m + hw, n=n)


def decide(D_all, G):
    """DESIGN.md section 5. D_all, G: per-subject values. Order: floor, precondition, both (joint label), STATE-PART, NO-STATE-PART."""
    sd, sg = tint(D_all), tint(G)
    if sg["n"] < FLOOR:
        return "INCONCLUSIVE", sd, sg
    if not sd["hi"] < -PRECOND:
        return "NO-CONTRAST", sd, sg
    if sg["lo"] > 0 and sg["hi"] < G_BOUND:     # both hold: the label states both (coordinator ruling, 2026-12-08)
        return "STATE-PART+BELOW-0.30", sd, sg
    if sg["lo"] > 0:
        return "STATE-PART", sd, sg
    if sg["hi"] < G_BOUND:
        return "NO-STATE-PART-ABOVE-0.30", sd, sg
    return "INCONCLUSIVE", sd, sg


# ------------------------------------------------------------------ modes
def check():
    rng = np.random.default_rng(SEED + 1)
    D = {s: load(s) for s in P.SUBJECTS}                               # EEG + stimulus codes; no answer
    S = len(D)
    kept = np.array([d["n_kept"] for d in D.values()])
    print(f"{S} subjects; kept trials median {np.median(kept):.0f} (min {kept.min()}); rejected in all {600 * S - kept.sum()} "
          f"= {100 * (1 - kept.sum() / (600 * S)):.2f}% (paper: M 25.92 per subject, 4.32%)")
    thr = np.array([d["amp"][d["keep"]].mean() for d in D.values()])
    aud = np.array([d["amp_aud"].mean() for d in D.values()]); no = np.array([d["amp_no"].mean() for d in D.values()])
    for nm, x in (("threshold tone", thr), ("clearly audible tone", aud), ("no tone", no), ("audible - no tone", aud - no), ("threshold - no tone", thr - no)):
        t = tint(x)
        print(f"   160-260 ms amplitude, {nm:22s}: {t['mean']:+.2f} uV [{t['lo']:+.2f}, {t['hi']:+.2f}]")
    w = float((aud - no).mean())
    print(f"   kill-test plant: {ANCHOR} uV = {ANCHOR / w:.3f} x the group clearly-audible-minus-no-tone wave")
    # noise, label-free: residual SD of threshold-trial amplitude inside 16-tone strata; variance of stratum means inside instruction
    sig2, vbar = [], []
    for d in D.values():
        k = d["keep"]; a, st, go = d["amp"][k], strata(d["pos"][k], STRATUM), d["go"][k]
        u, inv = np.unique(st, return_inverse=True)
        n = np.bincount(inv); m = np.bincount(inv, a) / n
        sig2.append(float(((a - m[inv]) ** 2).sum() / (len(a) - len(u))))
        gi = np.array([go[inv == j][0] for j in range(len(u))])
        vbar.append(float(np.mean([m[gi == g].var(ddof=1) for g in (0, 1)])))
    sig2, vbar = np.array(sig2), np.array(vbar)
    print(f"single-trial SD inside strata: median {np.sqrt(np.median(sig2)):.2f} uV (min {np.sqrt(sig2.min()):.2f}, max {np.sqrt(sig2.max()):.2f}); spec inferred 11.7")
    print(f"SD of 16-tone stratum means inside instruction: median {np.sqrt(np.median(vbar)):.2f} uV (white noise alone would give {np.sqrt(np.median(sig2) / 15.5):.2f})")
    # information, answers alone (no EEG amplitude enters): real sequence and its shifts
    H = {s: answers(s)[D[s]["thr"]] for s in P.SUBJECTS}
    rate = np.array([h.mean() for h in H.values()])
    print(f"heard rate on threshold tones (answers alone): median {np.median(rate):.2f} ({rate.min():.2f}-{rate.max():.2f})")
    vG_white, vG_full, vD, ret = [], [], [], []
    for i, s in enumerate(P.SUBJECTS):
        d = D[s]; k = d["keep"]
        h, go, pos = H[s][k].astype(float), d["go"][k], d["pos"][k]
        I_all = slope(np.zeros(k.sum()), h, go)[1]; I_w = slope(np.zeros(k.sum()), h, strata(pos, STRATUM))[1]
        _, inv = np.unique(strata(pos, STRATUM), return_inverse=True)
        n = np.bincount(inv); hb = np.bincount(inv, h) / n
        hi = np.array([h[go == go[inv == j][0]].mean() for j in range(len(n))])
        Q = float((n ** 2 * (hb - hi) ** 2).sum())                      # between-strata lever
        ret.append(I_w / I_all)
        vD.append(sig2[i] / I_all)
        vG_white.append(sig2[i] * (1 / I_w - 1 / I_all))
        vG_full.append(((I_all - I_w) / I_all) ** 2 * sig2[i] / I_w + vbar[i] * Q / I_all ** 2)
    tq = float(stats.t.ppf(0.975, S - 1))
    print(f"information kept by 16-tone strata (real answers, kept trials): median {np.median(ret):.3f} ({min(ret):.2f}-{max(ret):.2f}); spec 0.886")
    print("NULL-WORLD ARITHMETIC (stated before any simulation; answers and EEG enter only as separate per-subject summaries):")
    for nm, v in (("white noise inside strata", vG_white), ("with the measured spread of stratum means", vG_full)):
        se = float(np.sqrt(np.sum(v)) / S); hw = tq * se; z = (G_BOUND - hw) / se
        print(f"   SE(G), {nm}: {se:.4f} uV; half-width {hw:.4f} (spec: 0.062, 0.125)")
        print(f"      G1 NO-STATE-PART at G = 0 needs G^ < {G_BOUND - hw:.3f}: z {z:.2f}, P {stats.norm.cdf(z) - 0.025:.3f} (0.025 of studies get the joint label)")
        print(f"      G2 STATE-PART at G = 0.30 needs G^ > {hw:.3f}: z {z:.2f}, P {stats.norm.cdf(z) - 0.025:.3f} (0.025 get the joint label)")
    print("      G3 STATE-PART or joint at G = 0 and G4 NO-STATE-PART or joint at G = 0.30: truth on the bound, 0.025 each")
    seD = float(np.sqrt(np.sum(vD)) / S); hwD = tq * seD; zD = (abs(ANCHOR) - PRECOND - hwD) / seD
    print(f"   SE(D_all) {seD:.4f} uV (paper, real between-subject spread: 0.173); G5 precondition needs D^_all < {-(PRECOND + hwD):.3f}: z {zD:.2f}, P {stats.norm.cdf(zD):.4f}")
    print(f"   at the paper's SE 0.173: needs D^_all < {-(PRECOND + tq * 0.173):.3f}: z {(abs(ANCHOR) - PRECOND - tq * 0.173) / 0.173:.2f}, P {stats.norm.cdf((abs(ANCHOR) - PRECOND - tq * 0.173) / 0.173):.3f}")
    # one pseudo pass: shifted answers, nothing planted
    res = [measure(D[s]["amp"], shifted(H[s], rng.integers(MIN_SHIFT, N_THR - MIN_SHIFT + 1)), D[s]["go"], D[s]["pos"], D[s]["keep"]) for s in P.SUBJECTS]
    res = [r for r in res if r is not None]
    call, sd, sg = decide([r["D_all"] for r in res], [r["G"] for r in res])
    print(f"   ONE SHIFTED PASS, NOTHING PLANTED (pipeline check only, no meaning): {call}; n {sg['n']}; D_all {sd['mean']:+.3f} (SE {sd['se']:.3f}); "
          f"G {sg['mean']:+.3f} (SE {sg['se']:.3f}) [{sg['lo']:+.3f}, {sg['hi']:+.3f}]")
    if (OUT / "result.json").exists():
        raise RuntimeError("out/result.json already exists")
    print("inputs manifest:", "matches" if MANIFEST.exists() and MANIFEST.read_text() == manifest_text() else "MISSING OR STALE (run.py manifest)")
    print("check OK: no unshifted answer was paired with an EEG trial")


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
    res, excl, rates = {}, {}, []
    for s in P.SUBJECTS:
        d = load(s)
        aw = answers(s)
        h = aw[d["thr"]]                                               # the only place a real answer meets an EEG trial
        if [int(h.sum()), int(len(h) - h.sum())] != K["behaviour_counts"][str(s)]:
            raise RuntimeError(f"fp{s:02d}: heard / not-heard totals differ from those used in the kill test")
        _, cond, _ = design(s)
        rates.append([aw[cond == c].mean() for c in (2, 0, 1)])
        m = measure(d["amp"], h, d["go"], d["pos"], d["keep"])
        if m is None:
            excl[s] = f"fewer than {MIN_CELL} kept heard or unheard threshold trials in an instruction"
            continue
        res[s] = m
    for r_ in rates:                                                   # per-subject polarity (pre-seal review)
        if not (r_[0] < r_[1] < r_[2]):
            raise RuntimeError(f"a subject's 'heard' rates are not ordered no tone < threshold < audible: {r_}")
    fa, hit, ctl = np.mean(rates, 0)                                   # answer polarity: no tone < threshold < audible
    if not (fa < 0.25 and hit > fa + 0.1 and ctl > 0.85 and ctl > hit + 0.1):
        raise RuntimeError(f"'heard' rates do not have the expected polarity: no tone {fa:.3f}, threshold {hit:.3f}, audible {ctl:.3f}")
    S = list(res)
    call, sd, sg = decide([res[s]["D_all"] for s in S], [res[s]["G"] for s in S])
    out = dict(verdict=call, call=call, n=len(S), excluded=excl, D_all=sd, G=sg, D_w=tint([res[s]["D_w"] for s in S]),
               bounds=dict(precondition=PRECOND, G=G_BOUND), stratum_tones=STRATUM,
               G_upper_below_0_30=bool(sg["hi"] < G_BOUND),
               secondary_intervals_only={q: tint([res[s][q] for s in S]) for q in ("D_8", "D_32", "D_block")},
               median_information_kept=float(np.median([res[s]["info_w"] / res[s]["info_all"] for s in S])),
               per_subject={int(s): res[s] for s in S}, sha={f: sha(ROOT / f) for f in FILES_SEALED},
               reading=("D_all = heard - unheard 160-260 ms amplitude with instruction terms; D_w = the same inside 1-minute strata; "
                        "G = D_w - D_all (positive: part of the negativity sits between strata). NO-CONTRAST: the interval of D_all does "
                        "not lie beyond -0.75 uV; no call. STATE-PART: the interval of G is above 0, nothing more. STATE-PART+BELOW-0.30: the interval of G "
                        "lies inside (0, 0.30) uV, so both hold. "
                        "NO-STATE-PART-ABOVE-0.30: the interval of G is below 0.30 uV; it does not say the state part is zero, and "
                        "state that changes faster than a minute is not excluded. Secondaries are intervals, never calls."))
    OUT.mkdir(exist_ok=True)
    json.dump(out, open(OUT / "result.json", "x"), indent=1, default=float)
    print(out["verdict"], "| D_all", sd, "| D_w", out["D_w"], "| G", sg)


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
