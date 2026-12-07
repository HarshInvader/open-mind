"""Round 23 #4: at the same sound level, is the early decoder output (100-250 ms) higher when the sound is heard?
Design: DESIGN.md. Data: Sergent et al. 2021 decoder outputs (CC BY 4.0), datasets/local/sergent2021_decoded.

    python -I run.py check      # label-free: structure, behaviour totals, anchors, a pseudo-label pipeline pass
    python -I run.py manifest   # writes inputs_manifest.txt (sha256 of every input file)
    python -I run.py run        # sealed only: pairs ratings with outputs -> out/result.json (refuses to overwrite one)

Ratings are paired with decoder outputs in run() only. Everything else sees ratings as per-subject, per-level totals
(behaviour_counts), as label weights built from ratings, levels and blocks alone (behaviour_weights), or not at all.

Reused unchanged from the sealed round 23 #1 module (experiments/false_alarm_late/run.py, hash checked on import):
subject_files, window_mean, centre (block-centring, here applied to level x block cells), unit_sd, group (weighted
mean and t-interval), sha, and the EARLY and LATE windows.
"""
import hashlib, importlib.util, json, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "out"
MANIFEST = HERE / "inputs_manifest.txt"
FA_PATH = ROOT / "experiments" / "false_alarm_late" / "run.py"
FA_SHA = "182a755f73a4e6f5099a75f1d28a6dc8e14d423c6ad58f5f9c3a78a4a74615cf"     # as sealed 2026-12-07T23:04:16Z
if hashlib.sha256(FA_PATH.read_bytes()).hexdigest() != FA_SHA:
    raise RuntimeError("experiments/false_alarm_late/run.py differs from its sealed version")
_spec = importlib.util.spec_from_file_location("false_alarm_late_run", FA_PATH)
FA = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(FA)

FILES_SEALED = ["experiments/early_heard/DESIGN.md", "experiments/early_heard/run.py",
                "experiments/early_heard/killtest.py", "experiments/early_heard/out/killtest.json",
                "experiments/early_heard/inputs_manifest.txt", "experiments/false_alarm_late/run.py"]

KEY = FA.KEY                    # "diag": per-sample decoder output (no sound vs -5 dB), 500 Hz
EARLY, LATE = FA.EARLY, FA.LATE  # (100, 248) ms = 100 to just under 250 ms: primary. (250, 600) ms: secondary
NO_SOUND = FA.NO_SOUND          # level code 1
LEVELS = (2, 3, 4, 5)           # authors' level codes for -13, -11, -9, -7 dB
LEVEL_DB = {2: -13, 3: -11, 4: -9, 5: -7}
HEARD_CUT = 3                   # heard = audibility >= 3 on the 0-10 scale (the authors' cut)
MIN_HEARD, MIN_UNHEARD = 20, 20  # a subject needs this many heard and unheard trials over the four levels
FLOOR = 15                      # eligible subjects needed for any call
ZERO, BOUND = 0.0, 0.08         # the two size limits of the calls, in no-sound SD units
SEED = 20261209


def input_files():
    return [ROOT / "experiments" / "rules" / "evidence.py"] + FA.subject_files()


def manifest_text():
    return "".join(f"{FA.sha(f)}  {f.relative_to(ROOT).as_posix()}\n" for f in input_files())


def behaviour_counts():
    """Per subject and level (-13 to -7 dB): n, heard (rated >= 3), unheard. Reads the level and rating columns
    only; no decoder output is loaded here."""
    out = {}
    for f in FA.subject_files():
        T = np.load(f)["trialinfo"]
        lev, a = T[:, 1].astype(int), T[:, 5]
        if not np.all(np.isfinite(a)) or a.min() < 0 or a.max() > 10:
            raise RuntimeError(f"{f.stem}: audibility outside 0-10")
        out[f.stem] = {str(L): dict(n=int((lev == L).sum()), n_heard=int((a[lev == L] >= HEARD_CUT).sum()),
                                    n_unheard=int((a[lev == L] < HEARD_CUT).sum())) for L in LEVELS}
    return out


def eligible(counts):
    return [s for s, c in counts.items() if sum(v["n_heard"] for v in c.values()) >= MIN_HEARD
            and sum(v["n_unheard"] for v in c.values()) >= MIN_UNHEARD]


def cell_code(level, block):
    return np.asarray(level, int) * 1000 + np.asarray(block, int)


def behaviour_weights():
    """Per subject: the real label weight (sum of squared heard labels centred within level x block cells). Built
    from ratings, levels and blocks only; no decoder output is loaded here."""
    out = {}
    for f in FA.subject_files():
        T = np.load(f)["trialinfo"]
        lev = T[:, 1].astype(int)
        k = np.isin(lev, LEVELS)
        lc = FA.centre((T[k, 5] >= HEARD_CUT).astype(float), cell_code(lev[k], T[k, 0].astype(int)))
        out[f.stem] = float((lc ** 2).sum())
    return out


def load_outputs():
    """Label-free. Per subject: level, cell (level x block) and the early and late window means on trials at
    -13 to -7 dB (file order); the no-sound within-block SD of each window (the unit); the mean by level."""
    out = {}
    for f in FA.subject_files():
        d = np.load(f)
        T = d["trialinfo"]
        lev, block = T[:, 1].astype(int), T[:, 0].astype(int)
        early, late = FA.window_mean(d[KEY], d["time"], EARLY), FA.window_mean(d[KEY], d["time"], LATE)
        if not (np.all(np.isfinite(early)) and np.all(np.isfinite(late))):
            raise RuntimeError(f"{f.stem}: non-finite decoder output")
        ns, k = lev == NO_SOUND, np.isin(lev, LEVELS)
        if ns.sum() < 50 or min((lev == L).sum() for L in LEVELS) < 50:
            raise RuntimeError(f"{f.stem}: too few trials at a level")
        ue, ul = FA.unit_sd(early[ns], block[ns]), FA.unit_sd(late[ns], block[ns])
        if not (ue > 0 and ul > 0):
            raise RuntimeError(f"{f.stem}: the no-sound SD unit is not positive")
        out[f.stem] = dict(level=lev[k], cell=cell_code(lev[k], block[k]), early=early[k], late=late[k],
                           unit_early=ue, unit_late=ul,
                           level_mean_early={L: float((early[lev == L].mean() - early[ns].mean()) / ue) for L in LEVELS})
    return out


def subject_d(y, cell, lab, unit):
    """Heard - unheard difference within level x block cells (least squares: output and label are both centred by
    cell), in no-sound SD units, and its weight = sum of squared centred labels. This is the inverse-variance pooling
    of the per-level, block-centred differences. The weight depends on labels, levels and blocks only, never on
    outputs. Cells where every trial has the same label add nothing."""
    yc, lc = FA.centre(y, cell), FA.centre(np.asarray(lab, float), cell)
    w = float((lc ** 2).sum())
    if w <= 0:
        raise RuntimeError("labels do not vary inside any level x block cell")
    return float((yc * lc).sum() / w / unit), w


def call(st):
    """Each label states a size limit on D and nothing else (DESIGN.md section 5)."""
    if st["n"] < FLOOR:
        return "INVALID"
    above, below = st["lo"] > ZERO, st["hi"] < BOUND
    return "ABOVE-0-BELOW-0.08" if above and below else "ABOVE-0" if above else "BELOW-0.08" if below else "UNRESOLVED"


CALLS = ("ABOVE-0", "BELOW-0.08", "ABOVE-0-BELOW-0.08", "UNRESOLVED", "INVALID")


def analyse(Y, labels, subs, key="early", level=None):
    """Y: load_outputs(); labels: {subject: 0/1 per trial at -13 to -7 dB}. Group interval and per-subject D.
    With level set, only that level is used and subjects whose labels do not vary inside a cell are left out."""
    per = {}
    for s in subs:
        k = np.ones(len(Y[s]["level"]), bool) if level is None else Y[s]["level"] == level
        lab = np.asarray(labels[s])[k]
        if level is not None and float((FA.centre(lab.astype(float), Y[s]["cell"][k]) ** 2).sum()) <= 0:
            continue
        per[s] = subject_d(Y[s][key][k], Y[s]["cell"][k], lab, Y[s]["unit_" + key])
    if len(per) < 3:
        return None, per
    return FA.group([v[0] for v in per.values()], [v[1] for v in per.values()]), per


def pseudo_labels(rng, level, counts):
    """Random labels within each level at the subject's real number of heard trials at that level."""
    lab = np.zeros(len(level), int)
    for L in LEVELS:
        idx = np.flatnonzero(level == L)
        if len(idx) != counts[str(L)]["n"]:
            raise RuntimeError("trial counts differ between behaviour and outputs")
        lab[rng.choice(idx, counts[str(L)]["n_heard"], replace=False)] = 1
    return lab


def check():
    C, Y = behaviour_counts(), load_outputs()
    subs = eligible(C)
    print(f"{len(C)} subjects; eligible (>= {MIN_HEARD} heard and >= {MIN_UNHEARD} unheard over -13 to -7 dB): {len(subs)}")
    for L in LEVELS:
        print(f"   {LEVEL_DB[L]} dB: heard/unheard medians {int(np.median([C[s][str(L)]['n_heard'] for s in C]))}/"
              f"{int(np.median([C[s][str(L)]['n_unheard'] for s in C]))}; early mean output in no-sound SD units "
              f"{np.mean([Y[s]['level_mean_early'][L] for s in Y]):.2f}")
    if len(subs) < FLOOR:
        raise RuntimeError("fewer eligible subjects than the floor")
    cells = [np.unique(Y[s]["cell"], return_counts=True)[1] for s in Y]
    print(f"   level x block cells per subject {min(len(c) for c in cells)}-{max(len(c) for c in cells)}; trials per cell, "
          f"median {int(np.median(np.concatenate(cells)))}, minimum {min(int(c.min()) for c in cells)}")
    rng = np.random.default_rng(SEED + 1)
    lab = {s: pseudo_labels(rng, Y[s]["level"], C[s]) for s in subs}
    st, per = analyse(Y, lab, subs)
    print(f"   PSEUDO-LABELS (pipeline check only): D {st['mean']:+.3f}, SE {st['se']:.3f}, 95% [{st['lo']:+.3f}, {st['hi']:+.3f}], "
          f"effective n {st['n_eff']:.1f} -> {call(st)}")
    W = behaviour_weights()
    wp, wr = np.array([per[s][1] for s in subs]), np.array([W[s] for s in subs])
    print(f"   label weight (ratings, levels and blocks only): real {wr.sum():.0f} vs pseudo {wp.sum():.0f} "
          f"(sampling SE x {np.sqrt(wp.sum() / wr.sum()):.2f}); effective n real {wr.sum() ** 2 / (wr ** 2).sum():.1f} "
          f"vs pseudo {wp.sum() ** 2 / (wp ** 2).sum():.1f}")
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
    lab = {}
    for f in FA.subject_files():                        # the only place a rating meets a decoder output
        T = np.load(f)["trialinfo"]
        lev = T[:, 1].astype(int)
        k = np.isin(lev, LEVELS)
        s, h = f.stem, (T[k, 5] >= HEARD_CUT).astype(int)
        if len(h) != len(Y[s]["early"]) or not np.array_equal(lev[k], Y[s]["level"]):
            raise RuntimeError(f"{s}: rating and output trials differ")
        for L in LEVELS:
            kc = K["behaviour_counts"][s][str(L)]
            if int(h[lev[k] == L].sum()) != kc["n_heard"] or int((1 - h[lev[k] == L]).sum()) != kc["n_unheard"]:
                raise RuntimeError(f"{s}, level {L}: rating totals differ from those used in the kill test")
        lab[s] = h
    st, per = analyse(Y, lab, subs)
    if st is None:
        raise RuntimeError("no group estimate")
    res = dict(verdict=call(st), D_early=st, size_limits=[ZERO, BOUND], window_ms=EARLY, n_eligible=len(subs),
               per_subject={s: dict(D=per[s][0], weight=per[s][1], counts=C[s]) for s in subs})
    res["secondary_late_250_600"] = analyse(Y, lab, subs, "late")[0]                    # interval only, no call
    res["by_level_early"] = {}                                                          # intervals only, no call
    for L in LEVELS:
        stl, pl = analyse(Y, lab, subs, "early", level=L)
        res["by_level_early"][str(LEVEL_DB[L])] = dict(interval=stl, n_subjects=len(pl))
    res["sha"] = {f: FA.sha(ROOT / f) for f in FILES_SEALED}
    res["reading"] = ("Verdict = the call on D_early alone (DESIGN.md 5, 8). Each label is a size limit on D and nothing more. "
                      "ABOVE-0 is allowed by both the unimodal and the bifurcation account and does not separate them; "
                      "BELOW-0.08 does not show that early activity is unrelated to the report (a true D up to about 0.05 "
                      "gives it often). Read the interval against the all-or-none size of about 0.4.")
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
