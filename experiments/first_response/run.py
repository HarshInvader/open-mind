"""Round 23 #3: is a Gabor that will be seen already coded better at 100-162 ms, or only from 162 ms?
Design: DESIGN.md. Data: ds006171 (CC0), prep in ../tg_jitter_audit/out/prep_eog.

    python -I run.py check      # label-free: join, window, scorer and identity checks, anchors, one pseudo-label pass
    python -I run.py manifest   # label-free, before sealing: writes inputs_manifest.txt (sha256 of every input)
    python -I run.py run        # sealed only: reads the answers -> out/result.json (refuses to overwrite one)

The estimator is round 23 #2's (../slow_state_audit/run.py: strata, scores, evidence, gbar, strat_diff, measure,
eligible_plan, group), imported, not copied. Loaders, join, channels, EOG regression and decoder are round 21 #1's
(../late_location/run.py), reached through that module. The only new thing is the window: round 21 #1's two early
bins (100-162.5 and 162.5-225 ms) are measured one at a time, each with its own decoder.
Answers (124/125) are paired with EEG trials in run() only. killtest.py imports the measurement from this file.
"""
import hashlib, importlib.util, json, sys
from pathlib import Path

import numpy as np

if not __debug__:
    raise RuntimeError("do not run with -O: the reused round 21 #1 join guards are assert statements")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "out"
MANIFEST = HERE / "inputs_manifest.txt"
_sp = importlib.util.spec_from_file_location("slow_state_audit_run", ROOT / "experiments" / "slow_state_audit" / "run.py")
A = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(A)     # round 23 #2 estimator
R = A.R                                                                  # round 21 #1 pipeline

FILES_SEALED = ["experiments/first_response/DESIGN.md", "experiments/first_response/run.py",
                "experiments/first_response/killtest.py", "experiments/first_response/out/killtest.json",
                "experiments/first_response/inputs_manifest.txt",
                "experiments/slow_state_audit/run.py", "experiments/late_location/run.py",
                "experiments/ds006171_van/killtest.py", "experiments/ds006171_r/killtest.py",
                "experiments/tg_jitter_audit/prep_tg.py", "experiments/ds006171_van/prep.py"]

W0, W1, W2 = (0.0375, 0.100), (0.100, 0.1625), (0.1625, 0.225)   # control, first, second window (s); one 62.5 ms bin each
WINDOWS = ("w1", "w2")                    # primary windows; "w0" is the negative control
B_LO, B_HI = 0.03, 0.065                  # the spec's bounds on the seen - unseen side AUC
FIRST, BOUNDED, NOCALL = "FIRST-PASS", "FIRST-BOUNDED", "INCONCLUSIVE"   # FIRST-BOUNDED is the spec's "LATER-ONLY" rule
MIN_SUBJ = R.MIN_SUBJ                     # 24: floor for any call
SEED = 20261215
if R.EARLY != (0.100, 0.250) or R.BIN != 0.0625 or A.STRATUM != 16:
    raise RuntimeError("upstream windows or stratum size changed")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def manifest_text():
    return "".join(f"{sha(f)}  {f.relative_to(ROOT).as_posix()}\n" for f in R.input_files())


# ------------------------------------------------------------------ data
def onebin(x, t, win):
    b = R.bins(x, t, win)
    if b.shape[-1] != 1:
        raise RuntimeError(f"window {win} is not one bin")
    return b.reshape(len(x), -1)


def load(sub, read_answers=False):
    """Round 23 #2's load (round 21 #1's trials, features and join; plus trial positions and ln contrast), with the
    early features split by bin: F["w1"], F["w2"] = 37 posterior channels at 100-162.5 and 162.5-225 ms; E[...] =
    HEOG and VEOG of the same bin. Added: the control bin 37.5-100 ms ("w0") and side-signed HEOG summaries (H)."""
    d = A.load(sub, read_answers=read_answers)
    if "y" not in d:
        return d
    z = np.load(R.SRC / f"{sub}.npz")
    t, i = z["times"], d["idx"]
    X = z["X"][i][:, R.posterior(sub, list(z["ch"]))]
    eog = np.stack([z["heog"][i], z["veog"][i]], 1)          # float32, as in round 21 #1's load
    heog = z["heog"][i].astype(float)
    F = {"w1": d["FE"][:, 0::2], "w2": d["FE"][:, 1::2], "w0": onebin(X, t, W0)}
    E = {"w1": d["EE"][:, 0::2], "w2": d["EE"][:, 1::2], "w0": onebin(eog, t, W0)}
    for w, win in (("w1", W1), ("w2", W2)):                 # the slices are the windows they are said to be
        if not (np.array_equal(F[w], onebin(X, t, win)) and np.array_equal(E[w], onebin(eog, t, win))):
            raise RuntimeError(f"{sub}: {w} slice of the round 21 #1 early features is not the {win} bin")
    m = lambda a, b: heog[:, (t >= a) & (t < b)].mean(1)
    sgn = 2 * d["y"] - 1                                    # side-signed: + = HEOG1 - HEOG2 toward the right on right trials
    H = dict(pre_drift=sgn * (m(-0.100, 0.0) - m(-0.200, -0.100)), w0=sgn * m(*W0), w1=sgn * m(*W1), w2=sgn * m(*W2))
    d.update(F=F, E=E, H=H)
    return d


def subjects_loaded(read_answers=False):
    return {s: load(s, read_answers=read_answers) for s in R.subjects()}


# ------------------------------------------------------------------ measurement
def measure(d, aware, P, windows=WINDOWS):
    """Round 23 #2's measure, once per window: D_w = seen - unseen side AUC inside 16-trial same-side strata, on that
    window's own common decoder, evidence residualised on ln contrast within strata. Keys: window -> A.measure output."""
    return {w: A.measure(d, d["F"][w], d["E"][w], aware, P) for w in windows}


def call(s1, s2):
    """s1, s2: A.group() of D1 (100-162 ms) and D2 (162-225 ms) over the same subjects.
    FIRST-PASS     D1's 95% lower bound > 0.03.
    FIRST-BOUNDED  D1's 95% upper bound < 0.065 AND D2's lower bound > 0.03 (the spec's LATER-ONLY rule, renamed:
                   it bounds the first-window difference, it does not show that it is zero).
    Both true (D1's interval wholly inside 0.03-0.065) or neither, or below the subject floor: INCONCLUSIVE."""
    if s1["n"] != s2["n"]:
        raise RuntimeError("D1 and D2 are not over the same subjects")
    if s1["n"] < MIN_SUBJ:
        return NOCALL
    fp, fb = s1["lo"] > B_LO, (s1["hi"] < B_HI and s2["lo"] > B_LO)
    if fp and fb:
        return NOCALL
    return FIRST if fp else BOUNDED if fb else NOCALL


def heog_diff(d, aware):
    """Seen - unseen side-signed HEOG (uV) inside the 16-trial same-side strata, mean of the two sides."""
    st = A.strata(d["idx"], d["y"], A.STRATUM)
    return {k: A.strat_diff(v, aware, st)[0] / 2 for k, v in d["H"].items()}


# ------------------------------------------------------------------ modes
def check():
    rng = np.random.default_rng(SEED + 1)
    D = subjects_loaded(False)                             # join and window slices asserted inside; reads NO answer
    res, excl, at = {}, {}, {w: [] for w in ("w0", "w1", "w2")}
    for s, d in D.items():
        if "y" not in d:
            excl[s] = f"kept Gabor trials {d['n_kept_gabor']} < {R.MIN_TRIALS}"
            continue
        h, m, _, _ = R.RK.counts(s)                        # behaviour totals only
        aw = np.zeros(d["n"], int); aw[rng.choice(d["n"], int(round(d["n"] * h / (h + m))), replace=False)] = 1
        P, why = A.eligible_plan(d, aw, rng)
        if P is None:
            excl[s] = why
            continue
        st16 = A.strata(d["idx"], d["y"], A.STRATUM)
        for w in ("w0", "w1", "w2"):
            sc = A.scores(d["F"][w], d["E"][w], d["y"], aw, P["folds"])
            ref = R.window_auc(d["F"][w], d["E"][w], d["y"], aw, P)
            mine = [np.mean([R.auc(sc[r][X[1]], sc[r][X[0]]) for r in range(R.NREP) for X in (M[k] for M in P["matches"])]) for k in (0, 1)]
            if abs(mine[0] - ref["seen"]) > 1e-9 or abs(mine[1] - ref["unseen"]) > 1e-9:
                raise RuntimeError(f"{s} {w}: scores() does not reproduce round 21 #1's window_auc")
            for r in range(R.NREP):                        # identity: unstratified gbar difference = AUC difference
                e = A.evidence(sc[r], d["y"], d["lnc"], st16)
                a = [R.auc(e[(d["y"] == 1) & (aw == k)], -e[(d["y"] == 0) & (aw == k)]) for k in (1, 0)]
                if abs(A.strat_diff(A.gbar(e, d["y"], aw), aw, d["y"])[0] - (a[0] - a[1])) > 1e-9:
                    raise RuntimeError(f"{s} {w}: gbar identity fails")
            at[w].append(R.pooled_auc(d["F"][w], d["E"][w], d["y"], rng.permutation(d["n"]) % R.KFOLD))
        res[s] = measure(d, aw, P, ("w0", "w1", "w2"))
        res[s]["heog"] = heog_diff(d, aw)
        print(f"{s}: join ok; kept {d['n']} of {d['n_stim']} stimulus trials; info per side "
              f"{[round(v, 1) for v in res[s]['w1']['info']]}", flush=True)
    S = list(res)
    print(f"{len(S)} eligible; excluded {excl}")
    print("all-trial side AUC, EOG regressed (label-free; planner anchors 0.497, 0.587, 0.597): "
          + ", ".join(f"{w} {np.mean(at[w]):.3f} (SD over subjects {np.std(at[w], ddof=1):.3f})" for w in ("w0", "w1", "w2")))
    g = {w: A.group([res[s][w]["D_w"] for s in S]) for w in ("w0", "w1", "w2")}
    for w in ("w0", "w1", "w2"):
        print(f"   PSEUDO-LABELS (pipeline check only) D_w {w}: {g[w]['mean']:+.4f}, SE {g[w]['se']:.4f}, 95% [{g[w]['lo']:+.4f}, {g[w]['hi']:+.4f}]")
    gi = A.group([res[s]["w2"]["D_w"] - res[s]["w1"]["D_w"] for s in S])
    print(f"   PSEUDO-LABELS D2 - D1: {gi['mean']:+.4f}, SE {gi['se']:.4f}; call -> {call(g['w1'], g['w2'])}")
    for k in ("pre_drift", "w0", "w1", "w2"):
        gh = A.group([res[s]["heog"][k] for s in S])
        print(f"   PSEUDO-LABELS side-signed HEOG seen - unseen, {k}: {gh['mean']:+.3f} uV, SE {gh['se']:.3f}")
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
        if len(aw) != d["n"] or set(np.unique(aw)) - {0, 1}:
            raise RuntimeError(f"{s}: answer outside 0/1 or of the wrong length")
        P, why = A.eligible_plan(d, aw, rng)
        if P is None:
            excl[s] = why
            continue
        r = measure(d, aw, P, ("w0", "w1", "w2"))
        for w in ("w0", "w1", "w2"):                       # secondary (rival d): within-class decoders, round 21 #1's estimator
            wa = R.window_auc(d["F"][w], d["E"][w], d["y"], aw, P)
            r[w]["D_within_class_matched"] = wa["w_seen"] - wa["w_unseen"]
        r.update(heog=heog_diff(d, aw), n_seen=int(aw.sum()), n_unseen=int((1 - aw).sum()))
        res[s] = r
        print(s, {w: round(r[w]["D_w"], 3) for w in ("w0", "w1", "w2")}, flush=True)
    S = list(res)
    out = dict(n_eligible=len(S), excluded=excl, bounds=[B_LO, B_HI], stratum_trials=A.STRATUM,
               windows_s=dict(w0=W0, w1=W1, w2=W2))
    if len(S) < MIN_SUBJ:
        out.update(verdict=NOCALL, reason=f"fewer than {MIN_SUBJ} eligible subjects")
    else:
        g = lambda f: A.group([f(res[s]) for s in S])
        s1, s2 = g(lambda r: r["w1"]["D_w"]), g(lambda r: r["w2"]["D_w"])
        out.update(verdict=call(s1, s2), D1=s1, D2=s2,
                   # everything below: intervals only, no call
                   D2_minus_D1=g(lambda r: r["w2"]["D_w"] - r["w1"]["D_w"]),
                   D0_control_37_100ms=g(lambda r: r["w0"]["D_w"]),
                   secondary={w: {k: g(lambda r, w=w, k=k: r[w][k]) for k in ("D_8", "D_32", "D_match", "D_within_class_matched")}
                              for w in ("w0", "w1", "w2")},
                   heog_side_signed_seen_minus_unseen_uV={k: g(lambda r, k=k: r["heog"][k]) for k in ("pre_drift", "w0", "w1", "w2")},
                   median_pair_information=float(np.median([sum(res[s]["w1"]["info"]) for s in S])))
    out["per_subject"] = res
    out["sha"] = {f: sha(ROOT / f) for f in FILES_SEALED}
    out["reading"] = ("Verdict = the call on D1 and D2 (DESIGN.md 5, 8). FIRST-PASS: the seen - unseen side-code difference at "
                      "100-162 ms is above 0.03 AUC inside 39 s same-side strata; it does not show a feedforward origin or that "
                      "awareness causes it. FIRST-BOUNDED: that difference is below 0.065 while the 162-225 ms difference is above "
                      "0.03; it does not show the first-window difference is zero or that the difference starts at 162 ms: read "
                      "D2_minus_D1 and D1's own interval for that. INCONCLUSIVE: no claim. Not blind to round 21 #1 and round 23 #2 "
                      "(100-250 ms window); blind to the two sub-windows.")
    OUT.mkdir(exist_ok=True)
    if (OUT / "result.json").exists():
        raise RuntimeError("out/result.json exists: refusing to overwrite")
    (OUT / "result.json").write_text(json.dumps(out, indent=1) + "\n")
    print(out["verdict"], {k: {a: round(b, 4) for a, b in out[k].items()} for k in ("D1", "D2") if k in out})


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
