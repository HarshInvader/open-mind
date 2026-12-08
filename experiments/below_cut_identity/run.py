"""Round 24 #1: among faint vowels rated below the "heard" cut, is the late decoder output higher when the vowel is
named correctly? Design: DESIGN.md. Data: Sergent et al. 2021 decoder outputs (CC BY 4.0), datasets/local/sergent2021_decoded.

    python -I run.py check      # label-free: structure, behaviour totals, behaviour-only factors, a pseudo-label pass
    python -I run.py manifest   # writes inputs_manifest.txt (sha256 of every input file)
    python -I run.py run        # sealed only: pairs answers with outputs -> out/result.json (refuses to overwrite one)

Ratings and vowel answers meet decoder outputs in run() only. behaviour() and behaviour_factors() load the trialinfo
array alone (ratings, answers, blocks, levels: behaviour with behaviour). load_outputs() reads the block, level and
vowel columns and the decoder output, never columns 3-5 (correct, response side, audibility).

Reused from the sealed round 23 #1 module (experiments/false_alarm_late/run.py), unchanged: file list, window mean,
block-centring, the no-sound SD unit, the weighted group interval, sha.
"""
import importlib.util, json, sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "out"
MANIFEST = HERE / "inputs_manifest.txt"
REUSED = ROOT / "experiments" / "false_alarm_late" / "run.py"
FILES_SEALED = ["experiments/below_cut_identity/DESIGN.md", "experiments/below_cut_identity/run.py",
                "experiments/below_cut_identity/killtest.py", "experiments/below_cut_identity/out/killtest.json",
                "experiments/below_cut_identity/inputs_manifest.txt", "experiments/false_alarm_late/run.py"]
CODE = ["experiments/below_cut_identity/run.py", "experiments/below_cut_identity/killtest.py",
        "experiments/false_alarm_late/run.py"]          # hashed into killtest.json; run() needs them unchanged


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


F = _load(REUSED, "false_alarm_late_run")
sha, subject_files, window_mean, centre, unit_sd, group = F.sha, F.subject_files, F.window_mean, F.centre, F.unit_sd, F.group
KEY, LATE, EARLY, NO_SOUND, LOUDEST = F.KEY, F.LATE, F.EARLY, F.NO_SOUND, F.LOUDEST

LEVELS = (2, 3, 4)              # authors' level codes for -13, -11, -9 dB
VOWELS = (1, 2)                 # 1 = A, 2 = E (authors' Params.m)
CUT = 3                         # the authors' "heard" criterion: audibility >= 3 of 10 (30%); below cut = rated < 3
MIN_COR, MIN_INC = 10, 10       # a subject needs this many below-cut correct, and incorrect, trials
FLOOR = 15                      # eligible subjects needed for any call
FULL_SIZE = 0.15                # the spec's bound: 0.20 (share of correct trials named beyond guessing) x 0.77
SEED = 20261224


def input_files():
    return [ROOT / "experiments" / "rules" / "evidence.py", REUSED] + subject_files()


def manifest_text():
    return "".join(f"{sha(f)}  {f.relative_to(ROOT).as_posix()}\n" for f in input_files())


def trialinfo(f):
    """Behaviour and codes only. np.load is lazy: the decoder output in the file is not read."""
    T = np.load(f)["trialinfo"]
    lev, vow, cor, aud = T[:, 1].astype(int), T[:, 2].astype(int), T[:, 3], T[:, 5]
    if not (np.all(np.isin(vow, VOWELS)) and np.all(np.isin(cor, (0, 1))) and np.all(np.isin(lev, range(1, 7)))):
        raise RuntimeError(f"{f.stem}: unexpected vowel, correct or level code")
    if not np.all(np.isfinite(aud)) or aud.min() < 0 or aud.max() > 10:
        raise RuntimeError(f"{f.stem}: audibility outside 0-10")
    return dict(block=T[:, 0].astype(int), level=lev, vowel=vow, correct=cor.astype(int), aud=aud)


def behaviour():
    """Per-subject behaviour totals. No decoder output is loaded. Cells are level x vowel at -13 to -9 dB:
    n = trials, n_bc = rated < 3, n_cor = rated < 3 and correct, n0 / n0_cor = the same for rated 0."""
    out = {}
    for f in subject_files():
        b = trialinfo(f)
        cells = {}
        for L in LEVELS:
            for V in VOWELS:
                m = (b["level"] == L) & (b["vowel"] == V)
                bc, z = m & (b["aud"] < CUT), m & (b["aud"] == 0)
                cells[f"L{L}V{V}"] = dict(n=int(m.sum()), n_bc=int(bc.sum()), n_cor=int(b["correct"][bc].sum()),
                                          n0=int(z.sum()), n0_cor=int(b["correct"][z].sum()))
        n_bc, n_cor = sum(c["n_bc"] for c in cells.values()), sum(c["n_cor"] for c in cells.values())
        out[f.stem] = dict(n_bc=n_bc, n_cor=n_cor, n_inc=n_bc - n_cor, cells=cells)
    return out


def eligible(C):
    return [s for s, c in C.items() if c["n_cor"] >= MIN_COR and c["n_inc"] >= MIN_INC]


def load_outputs():
    """Label-free. Per subject, every trial in file order: block, level, vowel, late and early window means; the
    no-sound within-block SD of each window (the unit); the -5 dB minus no-sound late mean (anchor and plant sign)."""
    out = {}
    for f in subject_files():
        d = np.load(f)
        T = d["trialinfo"][:, :3]                        # block, level, vowel: no answer or rating column
        block, level, vowel = T[:, 0].astype(int), T[:, 1].astype(int), T[:, 2].astype(int)
        late, early = window_mean(d[KEY], d["time"], LATE), window_mean(d[KEY], d["time"], EARLY)
        if not (np.all(np.isfinite(late)) and np.all(np.isfinite(early))):
            raise RuntimeError(f"{f.stem}: non-finite decoder output")
        ns, hi = level == NO_SOUND, level == LOUDEST
        if ns.sum() < 50 or hi.sum() < 50:
            raise RuntimeError(f"{f.stem}: too few no-sound or -5 dB trials")
        out[f.stem] = dict(block=block, level=level, vowel=vowel, late=late, early=early,
                           unit_late=unit_sd(late[ns], block[ns]), unit_early=unit_sd(early[ns], block[ns]),
                           wave_late=float(late[hi].mean() - late[ns].mean()))
    return out


def residual(M, terms):
    """Least-squares residual of each column of M on indicator terms (block, vowel x level, ...). With one term this is
    round 23 #1's block-centring."""
    Z = np.column_stack([(np.asarray(t)[:, None] == np.unique(t)[None, :]).astype(float) for t in terms])
    M = np.asarray(M, float)
    return M - Z @ np.linalg.lstsq(Z, M, rcond=None)[0]


def subject_d(y, terms, lab, unit):
    """Within-subject least-squares difference, label 1 minus label 0, with the indicator terms, in no-sound SD units;
    and its weight = sum of squared residual labels (inverse sampling variance up to a constant; labels and terms only)."""
    R = residual(np.column_stack([y, lab]), terms)
    w = float((R[:, 1] ** 2).sum())
    if w <= 1e-9:
        raise RuntimeError("labels do not vary once the terms are removed")
    return float((R[:, 0] * R[:, 1]).sum() / w / unit), w


def call(st):
    if st["n"] < FLOOR:
        return "INVALID"
    linked, below = st["lo"] > 0.0, st["hi"] < FULL_SIZE
    if linked and below:                    # a narrow interval inside (0, 0.15): above 0 and below full size
        return "INCONCLUSIVE"
    return "LINKED-BELOW-CUT" if linked else "BELOW-FULL-SIZE" if below else "INCONCLUSIVE"


def cell_code(level, vowel):
    return level * 10 + vowel


def pseudo_draw(rng, c, y):
    """Kill-test and check labels: in each level x vowel cell, a random subset of the cell's trials at the subject's real
    below-cut count, and pseudo-correct labels at the real correct count. Uses behaviour totals only."""
    sel, lab = [], []
    for L in LEVELS:
        for V in VOWELS:
            k = c["cells"][f"L{L}V{V}"]
            idx = np.flatnonzero((y["level"] == L) & (y["vowel"] == V))
            if len(idx) != k["n"]:
                raise RuntimeError("cell trial counts differ between behaviour and outputs")
            l = np.zeros(k["n_bc"], int)
            l[rng.choice(k["n_bc"], k["n_cor"], replace=False)] = 1
            sel.append(rng.choice(idx, k["n_bc"], replace=False)); lab.append(l)
    return np.concatenate(sel), np.concatenate(lab)


def pseudo_study(rng, C, Y, subs, D=0.0):
    """One simulated study. D x the subject's unit is added to pseudo-correct trials (the scaled -5 dB minus no-sound
    wave: the window mean is linear in the wave). The unit comes from no-sound trials, which are never planted."""
    d, w = [], []
    for s in subs:
        sel, lab = pseudo_draw(rng, C[s], Y[s])
        y = Y[s]["late"][sel] + lab * D * Y[s]["unit_late"]
        ds, ws = subject_d(y, [Y[s]["block"][sel], cell_code(Y[s]["level"][sel], Y[s]["vowel"][sel])], lab, Y[s]["unit_late"])
        d.append(ds); w.append(ws)
    return group(d, w), w


def behaviour_factors(subs):
    """Behaviour only (trialinfo): how much of an answer effect or a rating effect the primary estimator would pass on.
    For the residual label lr of the primary model: weight = lr.lr; answer factor = lr.(answered E) / weight;
    rating factor = lr.(rated 1-2) / weight. Group values are weight-pooled."""
    w = a = r = 0.0
    per = {}
    for f in subject_files():
        if f.stem not in subs:
            continue
        b = trialinfo(f)
        m = np.isin(b["level"], LEVELS) & (b["aud"] < CUT)
        ans_e = np.where(b["correct"] == 1, b["vowel"], 3 - b["vowel"])[m] == 2
        lr = residual(b["correct"][m][:, None], [b["block"][m], cell_code(b["level"][m], b["vowel"][m])])[:, 0]
        per[f.stem] = float((lr ** 2).sum())
        w += per[f.stem]; a += float((lr * ans_e).sum()); r += float((lr * (b["aud"][m] >= 1)).sum())
    return dict(weight=per, weight_sum=w, answer_factor=a / w, rating_factor=r / w)


def check():
    C, Y = behaviour(), load_outputs()
    subs = eligible(C)
    print(f"{len(C)} subjects; eligible (>= {MIN_COR} correct and >= {MIN_INC} incorrect below-cut trials at -13 to -9 dB): {len(subs)}")
    if len(subs) < FLOOR:
        raise RuntimeError("fewer eligible subjects than the floor")
    nb, nc = np.array([C[s]["n_bc"] for s in subs]), np.array([C[s]["n_cor"] for s in subs])
    n0 = np.array([sum(c["n0"] for c in C[s]["cells"].values()) for s in subs])
    n0c = np.array([sum(c["n0_cor"] for c in C[s]["cells"].values()) for s in subs])
    print(f"   below-cut trials: median {int(np.median(nb))} (min {nb.min()}); share correct, mean over subjects {np.mean(nc / nb):.3f} "
          f"(SE {np.std(nc / nb, ddof=1) / np.sqrt(len(subs)):.3f}); rated 0 only: median {int(np.median(n0))}, share correct {np.mean(n0c / n0):.3f}")
    for s in subs:
        if Y[s]["wave_late"] <= 0:
            raise RuntimeError(f"{s}: the -5 dB minus no-sound late output is not positive")
    lv = [[(Y[s]["late"][Y[s]["level"] == L].mean() - Y[s]["late"][Y[s]["level"] == NO_SOUND].mean()) / Y[s]["unit_late"] for L in range(1, 7)] for s in Y]
    print("   late output by level code (no-sound SD units, label-free):", np.round(np.mean(lv, 0), 2))
    B = behaviour_factors(subs)
    rng = np.random.default_rng(SEED + 1)
    st, w = pseudo_study(rng, C, Y, subs)
    print(f"   real weight sum (answers, blocks, cells only) {B['weight_sum']:.0f} vs one pseudo draw {sum(w):.0f} "
          f"-> real sampling SE about x {np.sqrt(sum(w) / B['weight_sum']):.3f} of the kill test's")
    print(f"   behaviour-only factors: an 'answered E' effect of size d adds {B['answer_factor']:+.3f} x d to D; "
          f"a 'rated 1-2 vs 0' effect of size d adds {B['rating_factor']:+.3f} x d")
    print(f"   PSEUDO-LABELS (pipeline check only): D {st['mean']:+.3f}, SE {st['se']:.3f}, 95% [{st['lo']:+.3f}, {st['hi']:+.3f}], "
          f"effective n {st['n_eff']:.1f} -> {call(st)}")
    if (OUT / "result.json").exists():
        raise RuntimeError("out/result.json already exists")
    print("inputs manifest:", "matches" if MANIFEST.exists() and MANIFEST.read_text() == manifest_text() else "MISSING OR STALE (python -I run.py manifest)")
    if (OUT / "killtest.json").exists():
        K = json.loads((OUT / "killtest.json").read_text())
        print("kill test:", "PASS" if K.get("PASS") is True else "NOT PASSED", "| code hashes", "match" if K.get("sha") == {f: sha(ROOT / f) for f in CODE} else "DIFFER",
              "| behaviour totals", "match" if K.get("behaviour_counts") == C else "DIFFER")
    print("check OK: no rating or vowel answer was paired with a decoder output")


def secondary(Y, B, subs, mask_fn, label_fn, terms_fn, key="late", min_each=10):
    """Interval only, never a call. Subjects with at least min_each trials in each label class."""
    d, w, used = [], [], []
    for s in subs:
        m = mask_fn(B[s])
        lab = label_fn(B[s])[m].astype(int)
        if min(int(lab.sum()), int((1 - lab).sum())) < min_each:
            continue
        ds, ws = subject_d(Y[s][key][m], [t[m] for t in terms_fn(B[s])], lab, Y[s]["unit_" + key])
        d.append(ds); w.append(ws); used.append(s)
    if len(used) < 3:
        return dict(skipped="fewer than 3 subjects")
    return dict(group(d, w), subjects=used)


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
    if K.get("sha") != {f: sha(ROOT / f) for f in CODE}:
        raise RuntimeError("run.py, killtest.py or the reused module changed since the kill test")
    C, Y = behaviour(), load_outputs()
    if C != K["behaviour_counts"]:
        raise RuntimeError("behaviour totals differ from those used in the kill test")
    subs = eligible(C)
    if subs != K["eligible"]:
        raise RuntimeError("eligible subjects differ from the kill test's")
    if len(subs) < FLOOR:
        raise RuntimeError("fewer eligible subjects than the floor")
    B = {}
    for f in subject_files():                           # behaviour per trial, handed to compute() below
        s = f.stem
        b = trialinfo(f)
        if len(b["aud"]) != len(Y[s]["late"]) or not (np.array_equal(b["level"], Y[s]["level"]) and np.array_equal(b["block"], Y[s]["block"])):
            raise RuntimeError(f"{s}: behaviour and output trials do not line up")
        m = np.isin(b["level"], LEVELS) & (b["aud"] < CUT)
        if int(m.sum()) != K["behaviour_counts"][s]["n_bc"] or int(b["correct"][m].sum()) != K["behaviour_counts"][s]["n_cor"]:
            raise RuntimeError(f"{s}: answer totals differ from the behaviour totals used in the kill test")
        b["cell"] = cell_code(b["level"], b["vowel"])
        b["ans_cell"] = cell_code(b["level"], np.where(b["correct"] == 1, b["vowel"], 3 - b["vowel"]))
        B[s] = b
    res = compute(C, Y, B, subs)
    res["sha"] = {f: sha(ROOT / f) for f in FILES_SEALED}
    OUT.mkdir(exist_ok=True)
    (OUT / "result.json").write_text(json.dumps(res, indent=1) + "\n")
    print(res["verdict"], {k: round(v, 3) for k, v in res["D_late"].items()})


def compute(C, Y, B, subs):
    """The only place an answer or a rating meets a decoder output. Called by run() alone (after its guards)."""
    below = lambda b: np.isin(b["level"], LEVELS) & (b["aud"] < CUT)
    correct = lambda b: b["correct"]
    terms = lambda b: [b["block"], b["cell"]]
    per = {}
    for s in subs:
        m = below(B[s])
        per[s] = subject_d(Y[s]["late"][m], [t[m] for t in terms(B[s])], B[s]["correct"][m], Y[s]["unit_late"])
    st = group([per[s][0] for s in subs], [per[s][1] for s in subs])
    res = dict(verdict=call(st), D_late=st, full_size_bound=FULL_SIZE, window_ms=LATE, n_eligible=len(subs),
               per_subject={s: dict(D=per[s][0], weight=per[s][1], n_bc=C[s]["n_bc"], n_cor=C[s]["n_cor"]) for s in subs})
    res["secondaries_interval_only_no_call"] = dict(
        early_100_250=secondary(Y, B, subs, below, correct, terms, key="early"),
        rated0_only=secondary(Y, B, subs, lambda b: np.isin(b["level"], LEVELS) & (b["aud"] == 0), correct, terms),
        answer_terms_added=secondary(Y, B, subs, below, correct, lambda b: [b["block"], b["cell"], b["ans_cell"]]),
        rated12_vs_0_at_m13_m11=secondary(Y, B, subs, lambda b: np.isin(b["level"], (2, 3)) & (b["aud"] < CUT),
                                          lambda b: b["aud"] >= 1, terms),
        no_sound_nominal_vowel=secondary(Y, B, subs, lambda b: (b["level"] == NO_SOUND) & (b["aud"] < CUT), correct,
                                         lambda b: [b["block"], b["vowel"]]))
    res["behaviour_factors"] = {k: v for k, v in behaviour_factors(subs).items() if k != "weight"}
    res["reading"] = ("Verdict = the call on D_late alone (DESIGN.md 5, 8). LINKED-BELOW-CUT: among trials rated < 3, the late output is "
                      "higher on correctly named vowels; it does not say those trials were unheard (trials rated 1-2 are in the set; see "
                      "rated0_only) or that the late pattern causes identification. BELOW-FULL-SIZE: D is below 0.15, the size expected if "
                      "the trials named beyond guessing carried a heard-size pattern; a smaller link is not excluded. Secondaries are "
                      "intervals only.")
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
