"""Round 21 #1 kill test (label-free; DRAFT, not sealed). Design: DESIGN.md section 6.

    python -I killtest.py smoke    # 6 runs, timing and effect sizes -> out/killtest_smoke.json
    python -I killtest.py          # full -> out/killtest.json
    python -I killtest.py ampnull  # reported, non-gating: AMP-NULL world only, 200 runs -> out/killtest_ampnull.json

No trial is ever paired with an answer. Pseudo-seen labels are drawn at random at each subject's real hit rate
(behaviour totals from ../ds006171_r/killtest.py `counts`), then the whole measurement pipeline of run.py runs:
4-cell-stratified CV, EOG regression, equal-cell common decoder, contrast matching, group statistics, calls.

Worlds (same pseudo-labels, folds and matchings in all four; the early window is untouched in all):
  EQUAL      nothing changed: the late code is the same in pseudo-seen and pseudo-unseen trials.
  SWAP       the late features (posterior EEG and EOG, together) of pseudo-unseen trials are permuted among the
             pseudo-unseen trials, whatever their side: each keeps a real late segment with real noise, but the late
             side code is exactly zero in pseudo-unseen trials. Pseudo-seen trials are untouched.
             REPORTED AS A FLOOR, NOT GATING: it deletes half of the observed code, so its all-trial late AUC falls
             below what the ocular gate measured (printed as `alltrial_late`). A real seen-only world must put the
             whole observed code into the seen trials.
  SEEN-ONLY  SWAP, plus the deleted code is given back to the pseudo-seen trials: +-(C/2)(n_unseen/n_seen) T is
             added to right/left pseudo-seen late EEG features. T is the leave-one-subject-out group mean
             right-minus-left late pattern (never the subject's own, so no own-trial noise is planted). C is ONE
             constant for all subjects, found by bisection so that the group-mean all-trial late AUC of this world
             equals that of the untouched data. GATING.
  HALF       the permutation on a random half of the pseudo-unseen trials, and C/2. Reported.
  AMP-NULL   (own mode, reported) data untouched, but the pseudo-labels are no longer random: a trial is pseudo-seen
             if W_CON z(log contrast) + W_AMP z(late posterior amplitude) + noise is in the subject's top hit-rate
             share. Amplitude = mean of the 37 posterior channels over the 4 late bins. Side is not used, so the two
             classes carry the same side code; any SEEN-ONLY call is false. W: correlation of each term with the score.
Gates (fixed before the full run): EQUAL "no difference" (not SEEN-ONLY) >= 0.95; SEEN-ONLY detection >= 0.80;
SEEN-ONLY world called PERSISTS <= 0.05.
"""
import importlib.util, json, sys, time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import run as R

_sp = importlib.util.spec_from_file_location("r_kt", ROOT / "experiments" / "ds006171_r" / "killtest.py")
RK = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(RK)          # counts(): behaviour totals only

NRUN, SEED, NCAL = 500, 20261208, 10
WORLDS = ("EQUAL", "SWAP", "SEEN-ONLY", "HALF")
NRUN_AMP, SEED_AMP, W_CON, W_AMP = 200, 20261210, 0.2, 0.3


def world(d, aw, w, C, rng):
    """Late EEG and EOG features of one subject in world w."""
    if w == "EQUAL":
        return d["FL"], d["EL"]
    un = np.where(aw == 0)[0]
    src = rng.permutation(un)[:len(un) // 2] if w == "HALF" else un
    dst = rng.permutation(src)
    FL, EL = d["FL"].copy(), d["EL"].copy()
    FL[src], EL[src] = d["FL"][dst], d["EL"][dst]
    if w != "SWAP":
        c = C * (0.5 if w == "HALF" else 1.0) * (len(un) / aw.sum())
        seen = aw == 1
        FL[seen] += (d["y"][seen, None] - 0.5) * c * d["T"][None, :]
    return FL, EL


def labels(d, hit, rng):
    aw = np.zeros(d["n"], int); aw[rng.choice(d["n"], int(round(d["n"] * hit)), replace=False)] = 1
    return aw


def alltrial(D, hit, w, C, seed):
    """Group-mean all-trial late AUC of world w (pooled decoder, label-free), NCAL label draws with fixed seeds."""
    rng = np.random.default_rng(seed)
    a = []
    for s, d in D.items():
        for _ in range(NCAL):
            aw = labels(d, hit[s], rng)
            fold = rng.permutation(d["n"]) % R.KFOLD
            a.append(R.pooled_auc(*world(d, aw, w, C, rng), d["y"], fold))
    return float(np.mean(a))


def ampnull():
    rng = np.random.default_rng(SEED_AMP)
    zs = lambda x: (x - x.mean()) / (x.std() + 1e-12)
    D, hit = {}, {}
    for s in R.subjects():
        d = R.load(s, read_answers=False)
        if "y" in d:
            h, m, _, _ = RK.counts(s)
            D[s], hit[s] = d, h / (h + m)
            d["drive"] = W_CON * zs(np.log(d["con"])) + W_AMP * zs(d["FL"].mean(1))
    calls, wcalls, nsub, t0 = [], [], [], time.time()
    eff = {k: [] for k in ("interaction", "d_late", "d_early", "seen_late", "unseen_late")}
    gap = dict(dlnc=[], amp_uV=[])
    for it in range(NRUN_AMP):
        early, late = [], []
        for s, d in D.items():
            sc = d["drive"] + np.sqrt(1 - W_CON ** 2 - W_AMP ** 2) * rng.standard_normal(d["n"])
            aw = np.zeros(d["n"], int); aw[np.argsort(-sc)[:int(round(d["n"] * hit[s]))]] = 1
            gap["dlnc"].append(np.log(d["con"][aw == 1]).mean() - np.log(d["con"][aw == 0]).mean())
            gap["amp_uV"].append(d["FL"][aw == 1].mean() - d["FL"][aw == 0].mean())
            P = R.plan(d["y"], aw, d["con"], rng)
            if not P["ok"]:
                continue
            early.append(R.window_auc(d["FE"], d["EE"], d["y"], aw, P))
            late.append(R.window_auc(d["FL"], d["EL"], d["y"], aw, P))
        nsub.append(len(early))
        c, st = R.decide(early, late, rng)
        calls.append(c); wcalls.append(R.decide(early, late, rng, key=("w_seen", "w_unseen"))[0])
        for k in eff:
            eff[k].append(st[k]["mean"])
        if (it + 1) % 20 == 0:
            print(it + 1, calls.count("SEEN-ONLY"), f"{time.time() - t0:.0f}s", flush=True)
    out = dict(nrun=NRUN_AMP, w_con=W_CON, w_amp=W_AMP, n_subjects_min=int(min(nsub)),
               **{c: calls.count(c) / NRUN_AMP for c in ("SEEN-ONLY", "PERSISTS", "INCONCLUSIVE")},
               within_class_SEEN_ONLY=wcalls.count("SEEN-ONLY") / NRUN_AMP,
               mean={k: float(np.mean(v)) for k, v in eff.items()},
               sd_over_runs={k: float(np.std(v, ddof=1)) for k, v in eff.items()},
               label_gap={k: float(np.mean(v)) for k, v in gap.items()}, gating=False)
    print("AMP-NULL", out)
    json.dump(out, open(HERE / "out" / "killtest_ampnull.json", "w"), indent=1)


def main(smoke):
    rng = np.random.default_rng(SEED)
    nrun = 6 if smoke else NRUN
    D, hit = {}, {}
    for s in R.subjects():
        d = R.load(s, read_answers=False)
        if "y" in d:
            h, m, _, _ = RK.counts(s)
            D[s], hit[s] = d, h / (h + m)
    dif = {s: d["FL"][d["y"] == 1].mean(0) - d["FL"][d["y"] == 0].mean(0) for s, d in D.items()}
    for s, d in D.items():
        d["T"] = np.mean([v for k, v in dif.items() if k != s], axis=0)
    print(f"{len(D)} subjects with >= {R.MIN_TRIALS} kept Gabor trials; mean hit rate {np.mean(list(hit.values())):.3f}", flush=True)
    # calibration of C (label-free): the SEEN-ONLY world must reproduce the untouched data's all-trial late AUC
    target = alltrial(D, hit, "EQUAL", 0.0, SEED + 1)
    lo, hi = 0.0, 16.0
    assert alltrial(D, hit, "SEEN-ONLY", hi, SEED + 1) > target
    for _ in range(12):
        C = (lo + hi) / 2
        lo, hi = (C, hi) if alltrial(D, hit, "SEEN-ONLY", C, SEED + 1) < target else (lo, C)
    C = (lo + hi) / 2
    at = {w: alltrial(D, hit, w, C, SEED + 2) for w in WORLDS}       # fresh seed: not the calibration draws
    print(f"C = {C:.3f}; all-trial late AUC: target {target:.4f}; worlds {at}", flush=True)
    calls, wcalls = {w: [] for w in WORLDS}, {w: [] for w in WORLDS}
    eff = {w: {k: [] for k in ("interaction", "d_late", "d_early", "seen_late", "unseen_late")} for w in WORLDS}
    nsub, pairs, t0 = [], [], time.time()
    for it in range(nrun):
        early, late = [], {w: [] for w in WORLDS}
        for s, d in D.items():
            aw = labels(d, hit[s], rng)
            P = R.plan(d["y"], aw, d["con"], rng)
            if not P["ok"]:
                continue
            pairs.append(P["pairs"])
            early.append(R.window_auc(d["FE"], d["EE"], d["y"], aw, P))
            for w in WORLDS:
                late[w].append(R.window_auc(*world(d, aw, w, C, rng), d["y"], aw, P))
        nsub.append(len(early))
        for w in WORLDS:
            c, st = R.decide(early, late[w], rng)
            calls[w].append(c)
            wcalls[w].append(R.decide(early, late[w], rng, key=("w_seen", "w_unseen"))[0])
            for k in eff[w]:
                eff[w][k].append(st[k]["mean"])
        if smoke or (it + 1) % 10 == 0:
            print(it + 1, {w: calls[w].count("SEEN-ONLY") for w in WORLDS}, f"{time.time() - t0:.0f}s", flush=True)
    rate = lambda L, c: L.count(c) / len(L)
    out = dict(nrun=nrun, n_subjects_median=float(np.median(nsub)), n_subjects_min=int(min(nsub)),
               median_pairs=float(np.median(pairs)), delta=R.DELTA, C=C, alltrial_late_target=target, alltrial_late=at,
               seconds=time.time() - t0, worlds={})
    for w in WORLDS:
        out["worlds"][w] = dict(**{c: rate(calls[w], c) for c in ("SEEN-ONLY", "PERSISTS", "INCONCLUSIVE")},
                                within_class_SEEN_ONLY=rate(wcalls[w], "SEEN-ONLY"),
                                mean={k: float(np.mean(v)) for k, v in eff[w].items()},
                                sd_over_runs={k: float(np.std(v, ddof=1)) for k, v in eff[w].items()})
        print(w, out["worlds"][w], flush=True)
    W = out["worlds"]
    out["gates"] = dict(equal_no_difference=1 - W["EQUAL"]["SEEN-ONLY"], seen_only_detection=W["SEEN-ONLY"]["SEEN-ONLY"],
                        seen_only_called_persists=W["SEEN-ONLY"]["PERSISTS"])
    out["reported"] = dict(half_detection=W["HALF"]["SEEN-ONLY"], half_called_persists=W["HALF"]["PERSISTS"],
                           swap_floor_detection=W["SWAP"]["SEEN-ONLY"], equal_called_persists=W["EQUAL"]["PERSISTS"])
    out["PASS"] = bool(out["gates"]["equal_no_difference"] >= 0.95 and out["gates"]["seen_only_detection"] >= 0.80
                       and out["gates"]["seen_only_called_persists"] <= 0.05)
    print("KILLTEST", "PASS" if out["PASS"] else "FAIL", out["gates"], out["reported"])
    (HERE / "out").mkdir(exist_ok=True)
    json.dump(out, open(HERE / "out" / ("killtest_smoke.json" if smoke else "killtest.json"), "w"), indent=1)


if __name__ == "__main__":
    ampnull() if sys.argv[1:] == ["ampnull"] else main(sys.argv[1:] == ["smoke"])
