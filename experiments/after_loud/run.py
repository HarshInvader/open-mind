"""Round 24 #3: is the late decoder output to a threshold sound larger or smaller just after a loud trial?
Design: DESIGN.md. Data: Sergent et al. 2021 decoder outputs (CC BY 4.0), datasets/local/sergent2021_decoded.

    python -I run.py check      # no real contrast: structure, cell counts (level codes only), a permuted-order pipeline pass
    python -I run.py manifest   # writes inputs_manifest.txt (sha256 of every input file)
    python -I run.py run        # sealed only: pairs the real previous level with outputs -> out/result.json (refuses to overwrite)

No rating or answer column is read anywhere in this file. The real previous-trial level is paired with a decoder
output in run() only. check and killtest.py pair outputs with a previous level that has been permuted within block.
Window means, block-centring, the SD unit, the subject weighting and the group interval are those of the sealed
round 23 #1 code (experiments/false_alarm_late/run.py), imported unchanged.
"""
import hashlib, importlib.util, json, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEC = ROOT / "datasets" / "local" / "sergent2021_decoded"
OUT = HERE / "out"
MANIFEST = HERE / "inputs_manifest.txt"
SEALED_CODE = ROOT / "experiments" / "false_alarm_late" / "run.py"
FILES_SEALED = ["experiments/after_loud/DESIGN.md", "experiments/after_loud/run.py",
                "experiments/after_loud/killtest.py", "experiments/after_loud/out/killtest.json",
                "experiments/after_loud/inputs_manifest.txt"]

_spec = importlib.util.spec_from_file_location("false_alarm_late_run", SEALED_CODE)
FA = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(FA)        # definitions only; its modes run under __main__ and are never called here

KEY = "diag"                    # per-sample decoder output (no sound vs -5 dB, liblinear), 500 Hz
LATE = (250.0, 600.0)           # ms from sound onset, both ends inclusive: the primary window
BASE = (-400.0, -2.0)           # pre-stimulus window, -400 to just under 0 ms: the baseline-spill tag
NO_SOUND = 1                    # authors' level codes: 1 = no sound, 2..6 = -13, -11, -9, -7, -5 dB
TARGETS = (3, 4, 5)             # -11, -9, -7 dB
LOUD, QUIET = (5, 6), (1, 2)    # previous trial: -7 or -5 dB; no sound or -13 dB. Previous -11 or -9 dB: left out
COL_BLOCK, COL_LEVEL, COL_START, COL_END = 0, 1, 6, 11      # the only trialinfo columns read
ADJ_TOL = 10                    # a trial's predecessor is "true" if it starts within 10 timing samples of the last one's end
MIN_CELL = 40                   # a subject needs this many target trials after loud, and after quiet
FLOOR = 15                      # eligible subjects needed for any call
BOUND = 0.19                    # 25% of the planner's 0.76 mean target output, in no-sound SD units; fixed in the spec
SEED = 20261224


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def subject_files():
    return sorted((f for f in DEC.glob("S*.npz") if ".tmp" not in f.name), key=lambda p: int(p.stem[1:]))


def input_files():
    return [ROOT / "experiments" / "rules" / "evidence.py", SEALED_CODE] + subject_files()


def manifest_text():
    return "".join(f"{sha(f)}  {f.relative_to(ROOT).as_posix()}\n" for f in input_files())


def load():
    """Per subject, all trials in file order: block, level, adj (true predecessor in the same block), prev (the real
    previous level, 0 where there is no true predecessor; a stimulus code), pos (minutes into the block), and the
    late and baseline window means in units of the subject's within-block SD of the late output on no-sound trials.
    Reads level, block and two timing columns; no rating or answer column."""
    out = {}
    for f in subject_files():
        d = np.load(f)
        T = d["trialinfo"]
        block, level = T[:, COL_BLOCK].astype(int), T[:, COL_LEVEL].astype(int)
        start, end = T[:, COL_START].astype(float), T[:, COL_END].astype(float)
        if not (np.all(np.isfinite(start)) and np.all(np.isfinite(end))):
            raise RuntimeError(f"{f.stem}: non-finite timing")
        if level.min() < 1 or level.max() > 6:
            raise RuntimeError(f"{f.stem}: level code outside 1-6")
        if np.any(np.diff(start) <= 0) or np.any(np.diff(block) < 0):
            raise RuntimeError(f"{f.stem}: trials are not in time order")
        late, base = FA.window_mean(d[KEY], d["time"], LATE), FA.window_mean(d[KEY], d["time"], BASE)
        if not (np.all(np.isfinite(late)) and np.all(np.isfinite(base))):
            raise RuntimeError(f"{f.stem}: non-finite decoder output")
        ns = level == NO_SOUND
        if ns.sum() < 50:
            raise RuntimeError(f"{f.stem}: too few no-sound trials")
        unit = FA.unit_sd(late[ns], block[ns])
        if not unit > 0:
            raise RuntimeError(f"{f.stem}: SD unit is not positive")
        adj = np.r_[False, (block[1:] == block[:-1]) & (np.abs(start[1:] - end[:-1]) <= ADJ_TOL)]
        prev = np.r_[0, level[:-1]]
        prev[~adj] = 0
        pos = np.zeros(len(start))
        for b in np.unique(block):
            pos[block == b] = (start[block == b] - start[block == b].min()) / 60000.0
        out[f.stem] = dict(block=block, level=level, adj=adj, prev=prev, pos=pos, late=late / unit, base=base / unit,
                           unit=unit, n=int(len(level)))
    return out


def permuted_prev(S, rng):
    """Pseudo previous level: the real previous levels of a block's trials (those with a true predecessor) are
    shuffled among those trials. It keeps each block's mix and breaks every link to the trial's own output."""
    out = {}
    for s, x in S.items():
        p = x["prev"].copy()
        for b in np.unique(x["block"]):
            i = np.where(x["adj"] & (x["block"] == b))[0]
            p[i] = rng.permutation(p[i])
        out[s] = p
    return out


def select(x, prev, levels):
    """Trials at the given levels with a true predecessor that was loud or quiet; label 1 = after loud."""
    k = x["adj"] & np.isin(x["level"], levels) & (np.isin(prev, LOUD) | np.isin(prev, QUIET))
    return k, np.isin(prev[k], LOUD).astype(float)


def residual(v, X):
    return v - X @ np.linalg.lstsq(X, v, rcond=None)[0]


def subject_d(y, lab, block, level, pos):
    """Within-subject least squares: after-loud minus after-quiet, with block, level and position-in-block terms
    (output and label both have the terms removed). Weight = sum of squared residual labels: proportional to the
    inverse sampling variance, and a function of level codes, order and blocks only, never of outputs."""
    cols = [(block == b).astype(float) for b in np.unique(block)]
    cols += [(level == L).astype(float) for L in np.unique(level)[1:]]
    X = np.column_stack(cols + [pos - pos.mean()])
    yr, lr = residual(np.asarray(y, float), X), residual(np.asarray(lab, float), X)
    w = float((lr ** 2).sum())
    if w <= 1e-9:
        raise RuntimeError("the previous-level label does not vary once the terms are removed")
    return float((yr * lr).sum() / w), w


def contrast(S, prev, subs, levels=TARGETS, key="late"):
    per = {}
    for s in subs:
        x = S[s]
        k, lab = select(x, prev[s], levels)
        per[s] = subject_d(x[key][k], lab, x["block"][k], x["level"][k], x["pos"][k])
    return FA.group([per[s][0] for s in subs], [per[s][1] for s in subs]), per


def cell_counts(S):
    """Per subject, from level codes and order only: target trials after loud and after quiet, no-sound trials after
    loud and after quiet, and the estimator's weight on the real order (a function of codes, order and blocks)."""
    out = {}
    for s, x in S.items():
        k, lab = select(x, x["prev"], TARGETS)
        k0, lab0 = select(x, x["prev"], (NO_SOUND,))
        _, w = subject_d(np.zeros(int(k.sum())), lab, x["block"][k], x["level"][k], x["pos"][k])
        out[s] = dict(n=x["n"], n_true_pred=int(x["adj"].sum()), loud=int(lab.sum()), quiet=int((1 - lab).sum()),
                      ns_loud=int(lab0.sum()), ns_quiet=int((1 - lab0).sum()), weight=round(w, 6))
    return out


def eligible(counts):
    return [s for s, c in counts.items() if c["loud"] >= MIN_CELL and c["quiet"] >= MIN_CELL]


def flags(st):
    return dict(larger=bool(st["lo"] > 0), smaller=bool(st["hi"] < 0),
                within=bool(st["lo"] > -BOUND and st["hi"] < BOUND))


def call(st):
    """Each label states only what the interval shows. An interval inside (0, 0.19) is both above 0 and under the
    bound, and the label says both."""
    if st["n"] < FLOOR:
        return "INVALID"
    f = flags(st)
    d = "AFTER-LOUD-LARGER" if f["larger"] else "AFTER-LOUD-SMALLER" if f["smaller"] else ""
    if d and f["within"]:
        return d + "+WITHIN-25%"
    return d or ("FLAT-WITHIN-25%" if f["within"] else "INCONCLUSIVE")


def full(S, prev, subs):
    """Everything the run reports, for a given previous-level assignment. check feeds it a permuted order, run the
    real one; nothing else differs."""
    st, per = contrast(S, prev, subs)
    st_ns, _ = contrast(S, prev, subs, (NO_SOUND,))            # carry-over tag: the same contrast on no-sound trials
    st_b, _ = contrast(S, prev, subs, TARGETS, "base")         # baseline-spill tag: the target trials at -400 to 0 ms
    tags = []
    if st_ns["lo"] > 0 or st_ns["hi"] < 0:
        tags.append("CARRY-OVER-SEEN-ON-NO-SOUND-TRIALS")
    if st_b["lo"] > 0 or st_b["hi"] < 0:
        tags.append("BASELINE-DIFFERS-BEFORE-ONSET")
    return dict(verdict=call(st), tags=tags, D_late=st, bound=BOUND, window_ms=LATE,
                no_sound_contrast=st_ns, baseline_contrast_m400_0=st_b,
                per_subject={s: dict(D=per[s][0], weight=per[s][1]) for s in subs})


def check():
    S = load()
    C = cell_counts(S)
    subs = eligible(C)
    med = lambda k: int(np.median([c[k] for c in C.values()]))
    print(f"{len(S)} subjects; eligible (>= {MIN_CELL} target trials after loud and after quiet): {len(subs)}")
    print(f"   share of trials with a true predecessor in the same block: median {np.median([c['n_true_pred'] / c['n'] for c in C.values()]):.3f}")
    print(f"   target trials (-11 to -7 dB) after loud / after quiet: median {med('loud')} / {med('quiet')}, "
          f"minimum {min(c['loud'] for c in C.values())} / {min(c['quiet'] for c in C.values())}")
    print(f"   no-sound trials after loud / after quiet: median {med('ns_loud')} / {med('ns_quiet')}, "
          f"minimum {min(c['ns_loud'] for c in C.values())} / {min(c['ns_quiet'] for c in C.values())}")
    if len(subs) < FLOOR:
        raise RuntimeError("fewer eligible subjects than the floor")
    lv = [np.mean([S[s]["late"][S[s]["level"] == L].mean() - S[s]["late"][S[s]["level"] == NO_SOUND].mean() for s in S]) for L in range(1, 7)]
    print("   late output by level, minus no sound (level codes only):", [round(float(v), 2) for v in lv],
          f"| mean over the three target levels {np.mean(lv[2:5]):.2f} (the bound {BOUND} is 25% of the planner's 0.76)")
    rng = np.random.default_rng(SEED + 1)
    res = full(S, permuted_prev(S, rng), subs)
    for name, st in (("PERMUTED ORDER, targets 250-600 ms", res["D_late"]), ("PERMUTED ORDER, no-sound trials", res["no_sound_contrast"]),
                     ("PERMUTED ORDER, targets -400 to 0 ms", res["baseline_contrast_m400_0"])):
        print(f"   {name} (pipeline check only): D {st['mean']:+.3f}, SE {st['se']:.3f}, 95% [{st['lo']:+.3f}, {st['hi']:+.3f}], effective n {st['n_eff']:.1f}")
    print(f"   permuted-order label: {res['verdict']}, tags {res['tags']}")
    print(f"   estimator weight on the real order (codes and blocks only), summed over eligible subjects: {sum(C[s]['weight'] for s in subs):.0f}")
    if (OUT / "result.json").exists():
        raise RuntimeError("out/result.json already exists")
    print("inputs manifest:", "matches" if MANIFEST.exists() and MANIFEST.read_text() == manifest_text() else "MISSING OR STALE (python -I run.py manifest)")
    print("check OK: the real previous level was not paired with any decoder output; no rating was read")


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
    S = load()
    C = cell_counts(S)
    if C != K["cell_counts"]:
        raise RuntimeError("cell counts differ from those used in the kill test")
    subs = eligible(C)
    if subs != K["eligible"]:
        raise RuntimeError("eligible subjects differ from the kill test's")
    if len(subs) < FLOOR:
        raise RuntimeError("fewer eligible subjects than the floor")
    res = full(S, {s: S[s]["prev"] for s in S}, subs)        # the only place the real previous level meets an output
    for s in subs:
        res["per_subject"][s].update(C[s])
    res["n_eligible"] = len(subs)
    res["sha"] = {f: sha(ROOT / f) for f in FILES_SEALED}
    res["reading"] = ("Verdict = the call on D_late alone (DESIGN.md 5, 8). A directional label says the late output differs by the level of the "
                      "previous trial; it does not say why, and with a tag set it is not separated from carry-over of the previous trial's own "
                      "response. FLAT-WITHIN-25% says |D| < 0.19 no-sound SD units over one-trial history, not that D is 0. "
                      "An unset tag does not exclude carry-over below about 0.12.")
    OUT.mkdir(exist_ok=True)
    (OUT / "result.json").write_text(json.dumps(res, indent=1) + "\n")
    print(res["verdict"], res["tags"], {k: round(v, 3) for k, v in res["D_late"].items()})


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
