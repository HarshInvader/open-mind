"""Round 23 #1: on no-sound trials, is the late decoder output higher when a sound is reported?
Design: DESIGN.md. Data: Sergent et al. 2021 decoder outputs (CC BY 4.0), datasets/local/sergent2021_decoded.

    python -I run.py check      # label-free: structure, behaviour totals, anchors, a pseudo-label pipeline pass
    python -I run.py manifest   # writes inputs_manifest.txt (sha256 of every input file)
    python -I run.py run        # sealed only: pairs ratings with outputs -> out/result.json (refuses to overwrite one)

Ratings are paired with decoder outputs in run() only. Everything else sees ratings as per-subject totals
(behaviour_counts) or not at all.
"""
import hashlib, json, sys
from pathlib import Path

import numpy as np
from scipy.stats import t as tdist

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEC = ROOT / "datasets" / "local" / "sergent2021_decoded"
OUT = HERE / "out"
MANIFEST = HERE / "inputs_manifest.txt"
FILES_SEALED = ["experiments/false_alarm_late/DESIGN.md", "experiments/false_alarm_late/run.py",
                "experiments/false_alarm_late/killtest.py", "experiments/false_alarm_late/out/killtest.json",
                "experiments/false_alarm_late/inputs_manifest.txt"]

KEY = "diag"                    # per-sample decoder output, liblinear (the earlier study's primary solver), 500 Hz
LATE = (250.0, 600.0)           # ms from the (nominal) sound onset, both ends inclusive: the primary window
EARLY = (100.0, 248.0)          # secondary window, 100 to just under 250 ms (no shared sample with LATE)
NO_SOUND, LOUDEST = 1, 6        # authors' level codes: 1 = no sound, 6 = -5 dB
CUT, DOSE_CUT = 1, 3            # reported = audibility >= 1; dose check = audibility >= 3 (the authors' "heard")
MIN_REP, MIN_ZERO = 10, 10      # a subject needs this many no-sound trials rated >= 1, and rated 0
MIN_DOSE = 5                    # dose check: subjects with at least this many no-sound trials rated >= 3
FLOOR = 15                      # eligible subjects needed for any call
LO_BOUND, HI_BOUND = 0.08, 0.20
SEED = 20261208


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def subject_files():
    return sorted((f for f in DEC.glob("S*.npz") if ".tmp" not in f.name), key=lambda p: int(p.stem[1:]))


def input_files():
    return [ROOT / "experiments" / "rules" / "evidence.py"] + subject_files()


def manifest_text():
    return "".join(f"{sha(f)}  {f.relative_to(ROOT).as_posix()}\n" for f in input_files())


def window_mean(diag, time, win):
    ms = np.round(time * 1000.0, 3)
    m = (ms >= win[0]) & (ms <= win[1])
    if m.sum() < 10:
        raise RuntimeError(f"window {win} holds {int(m.sum())} samples")
    return diag[:, m].astype(float).mean(1)


def behaviour_counts():
    """Per-subject totals over no-sound trials: n, rated >= 1, rated 0, rated >= 3. Reads the level and rating
    columns only; no decoder output is loaded here."""
    out = {}
    for f in subject_files():
        T = np.load(f)["trialinfo"]
        a = T[T[:, 1].astype(int) == NO_SOUND, 5]
        if not np.all(np.isfinite(a)) or a.min() < 0 or a.max() > 10:
            raise RuntimeError(f"{f.stem}: audibility outside 0-10")
        out[f.stem] = dict(n=int(len(a)), n_rep=int((a >= CUT).sum()), n_zero=int((a < CUT).sum()),
                           n_dose=int((a >= DOSE_CUT).sum()))
    return out


def eligible(counts):
    return [s for s, c in counts.items() if c["n_rep"] >= MIN_REP and c["n_zero"] >= MIN_ZERO]


def load_outputs():
    """Label-free. Per subject: block, late and early window means on no-sound trials (file order), and the
    -5 dB minus no-sound mean in each window (the plant's wave, used by the kill test and the anchors)."""
    out = {}
    for f in subject_files():
        d = np.load(f)
        T = d["trialinfo"]
        snr, block = T[:, 1].astype(int), T[:, 0].astype(int)
        late, early = window_mean(d[KEY], d["time"], LATE), window_mean(d[KEY], d["time"], EARLY)
        if not (np.all(np.isfinite(late)) and np.all(np.isfinite(early))):
            raise RuntimeError(f"{f.stem}: non-finite decoder output")
        ns, hi = snr == NO_SOUND, snr == LOUDEST
        if ns.sum() < 50 or hi.sum() < 50:
            raise RuntimeError(f"{f.stem}: too few no-sound or -5 dB trials")
        out[f.stem] = dict(block=block[ns], late=late[ns], early=early[ns],
                           wave_late=float(late[hi].mean() - late[ns].mean()),
                           wave_early=float(early[hi].mean() - early[ns].mean()))
    return out


def centre(x, block):
    x = np.asarray(x, float).copy()
    for b in np.unique(block):
        x[block == b] -= x[block == b].mean()
    return x


def unit_sd(y, block):
    """Within-block SD of the no-sound output: the unit. It needs no labels."""
    r = centre(y, block)
    return float(np.sqrt((r ** 2).sum() / (len(r) - len(np.unique(block)))))


def subject_d(y, block, lab):
    """Block-centred reported - not-reported difference in no-sound SD units (within-block least squares: output and
    label are both centred by block), and its weight = sum of squared centred labels. The weight depends on labels
    and blocks only, never on outputs. Blocks where every trial has the same label add nothing."""
    yc, lc = centre(y, block), centre(np.asarray(lab, float), block)
    w = float((lc ** 2).sum())
    if w <= 0:
        raise RuntimeError("labels do not vary inside any block")
    return float((yc * lc).sum() / w / unit_sd(y, block)), w


def group(d, w):
    """Weighted mean over subjects and a two-sided 95% t-interval. With weights proportional to inverse sampling
    variance, s2 below is unbiased for the variance of the weighted mean; df = effective n - 1."""
    d, w = np.asarray(d, float), np.asarray(w, float)
    m = float((w * d).sum() / w.sum())
    neff = float(w.sum() ** 2 / (w ** 2).sum())
    se = float(np.sqrt((w ** 2 * (d - m) ** 2).sum() / w.sum() ** 2 * neff / (neff - 1)))
    h = float(tdist.ppf(0.975, neff - 1)) * se
    return dict(mean=m, se=se, lo=m - h, hi=m + h, n=int(len(d)), n_eff=neff)


def call(st):
    if st["n"] < FLOOR:
        return "INVALID"
    rep, stim = st["lo"] > LO_BOUND, st["hi"] < HI_BOUND
    if rep and stim:                       # a narrow interval inside (0.08, 0.20): neither rival, by definition
        return "INCONCLUSIVE"
    return "REPORT-BOUND" if rep else "STIMULUS-BOUND" if stim else "INCONCLUSIVE"


def analyse(Y, labels, subs, key="late"):
    """Y: load_outputs(); labels: {subject: 0/1 per no-sound trial}. Returns the group interval and per-subject D."""
    per = {s: subject_d(Y[s][key], Y[s]["block"], labels[s]) for s in subs}
    st = group([per[s][0] for s in subs], [per[s][1] for s in subs])
    return st, per


def auc(a, b):
    r = np.argsort(np.argsort(np.r_[a, b])) + 1
    return (r[:len(a)].sum() - len(a) * (len(a) + 1) / 2) / (len(a) * len(b))


def check():
    C, Y = behaviour_counts(), load_outputs()
    subs = eligible(C)
    print(f"{len(C)} subjects; eligible (>= {MIN_REP} rated >= {CUT} and >= {MIN_ZERO} rated 0 on no-sound trials): {len(subs)}")
    print("   no-sound trials, median", int(np.median([c["n"] for c in C.values()])), "| rated >= 1:", [C[s]["n_rep"] for s in C],
          "| total in eligible:", sum(C[s]["n_rep"] for s in subs), "| rated >= 3, median:", int(np.median([c["n_dose"] for c in C.values()])))
    if len(subs) < FLOOR:
        raise RuntimeError("fewer eligible subjects than the floor")
    nb = [len(np.unique(Y[s]["block"])) for s in Y]
    print(f"   blocks per subject {min(nb)}-{max(nb)}; no-sound trials per block, minimum {min(int(np.bincount(Y[s]['block'])[np.unique(Y[s]['block'])].min()) for s in Y)}")
    for key, name in (("late", "250-600 ms"), ("early", "100-248 ms")):
        z = [Y[s]["wave_" + key] / unit_sd(Y[s][key], Y[s]["block"]) for s in Y]
        print(f"   {name}: -5 dB minus no-sound in no-sound SD units, mean {np.mean(z):.2f} (min {min(z):.2f})")
    rng = np.random.default_rng(SEED + 1)
    lab = {}
    for s in subs:
        l = np.zeros(C[s]["n"], int); l[rng.choice(C[s]["n"], C[s]["n_rep"], replace=False)] = 1; lab[s] = l
    st, _ = analyse(Y, lab, subs)
    print(f"   PSEUDO-LABELS (pipeline check only): D {st['mean']:+.3f}, SE {st['se']:.3f}, 95% [{st['lo']:+.3f}, {st['hi']:+.3f}], "
          f"effective n {st['n_eff']:.1f} -> {call(st)}")
    if (OUT / "result.json").exists():
        raise RuntimeError("out/result.json already exists")
    print("inputs manifest:", "matches" if MANIFEST.exists() and MANIFEST.read_text() == manifest_text() else "MISSING OR STALE (python -I run.py manifest)")
    print("check OK: no rating was paired with a decoder output")


def run():
    sys.path.insert(0, str(ROOT / "experiments" / "rules"))
    from evidence import require_sealed
    for f in FILES_SEALED:
        require_sealed(str(ROOT / f))
    K = json.loads((OUT / "killtest.json").read_text())
    if K.get("PASS") is not True:
        raise RuntimeError("kill test did not pass: no run")
    if (OUT / "result.json").exists():
        raise RuntimeError("out/result.json exists: refusing to overwrite")
    if manifest_text() != MANIFEST.read_text():
        raise RuntimeError("an input file differs from the sealed inputs_manifest.txt")
    C, Y = behaviour_counts(), load_outputs()
    if C != K["behaviour_counts"]:
        raise RuntimeError("behaviour counts differ from those used in the kill test")
    subs = eligible(C)
    if subs != K["eligible"]:
        raise RuntimeError("eligible subjects differ from the kill test's")
    lab, dose = {}, {}
    for f in subject_files():                           # the only place a rating meets a decoder output
        T = np.load(f)["trialinfo"]
        a = T[T[:, 1].astype(int) == NO_SOUND, 5]
        s = f.stem
        if len(a) != len(Y[s]["late"]):
            raise RuntimeError(f"{s}: rating and output trial counts differ")
        if int((a >= CUT).sum()) != K["behaviour_counts"][s]["n_rep"] or int((a < CUT).sum()) != K["behaviour_counts"][s]["n_zero"]:
            raise RuntimeError(f"{s}: rating totals differ from the behaviour count used in the kill test")
        lab[s], dose[s] = (a >= CUT).astype(int), a
    st, per = analyse(Y, lab, subs)
    res = dict(verdict=call(st), D_late=st, bounds=[LO_BOUND, HI_BOUND], window_ms=LATE, n_eligible=len(subs),
               per_subject={s: dict(D=per[s][0], weight=per[s][1], **C[s]) for s in subs})
    st_e, _ = analyse(Y, lab, subs, "early")
    res["secondary_early_100_250"] = st_e               # interval only, no call
    ds = [s for s in subs if C[s]["n_dose"] >= MIN_DOSE]
    if len(ds) >= 3:                                    # dose check: rated >= 3 vs rated 0, trials rated 1-2 left out
        dd = []
        for s in ds:
            k = (dose[s] >= DOSE_CUT) | (dose[s] < CUT)
            yc, lc = centre(Y[s]["late"][k], Y[s]["block"][k]), centre((dose[s][k] >= DOSE_CUT).astype(float), Y[s]["block"][k])
            dd.append(((yc * lc).sum() / (lc ** 2).sum() / unit_sd(Y[s]["late"], Y[s]["block"]), (lc ** 2).sum()))
        res["dose_check_ge3_vs_0"] = group([v[0] for v in dd], [v[1] for v in dd])      # interval only, no call
    res["sha"] = {f: sha(ROOT / f) for f in FILES_SEALED}
    res["reading"] = ("Verdict = the call on D_late alone (DESIGN.md 5, 8). REPORT-BOUND does not separate experience from "
                      "decision. STIMULUS-BOUND bounds D (locked to nominal onset) below 0.20; a true D up to about 0.10 gives it, so it does not "
                      "show the late pattern is absent or needs a sound (read against report-bound only if the dose-check upper bound < 0.27).")
    OUT.mkdir(exist_ok=True)
    (OUT / "result.json").write_text(json.dumps(res, indent=1) + "\n")
    print(res["verdict"], {k: round(v, 3) for k, v in st.items()})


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
