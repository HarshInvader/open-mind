"""Round 22 #4: does an unreported Gabor change detection at the same place on the next trial? DRAFT, not sealed.

    python -I run.py check    # label-free: staircase check from the contrast column (-> out/staircase.json), trial and
                              # pair counts from the side sequence, and the whole pipeline once on coin-flip answers.
                              # Reads NO answer (124/125 rows are merged and their code dropped).
    python -I run.py manifest # label-free, before sealing: writes inputs_manifest.txt (sha256 of every input file)
    python -I run.py run      # sealed only: reads the answers -> out/result.json (refuses to overwrite one)

Everything follows DESIGN.md. killtest.py imports the pipeline from this file, so the kill test and the real run
measure with the same code. Seeds fixed. Writes only to out/. Behaviour only: no EEG is read.

How the answer is kept out (it sits in the same file as the trial sequence):
  answers=None        the answer row's code is not kept: 124 and 125 are merged in one membership test.
  answers="shuffled"  kill test only. The answers are permuted within side x contrast bin inside load(), before it
                      returns; the real order never leaves the function.
  answers="real"      run() only, after the seal check.
`subjective_r`, `objective_r` and the 121/122 rows are never read.
"""
import csv, hashlib, importlib.util, json, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "datasets" / "local" / "r19_ds006171" / "files"
_sp = importlib.util.spec_from_file_location("r_kt", ROOT / "experiments" / "ds006171_r" / "killtest.py")
RK = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(RK)          # counts(): behaviour totals (polarity check)

SIDE = {11: 0, 12: 0, 21: 1, 22: 1}                # 0 = left, 1 = right
STIM = (11, 12, 21, 22, 31, 32)
RESP = (124, 125)                                  # 124 = seen, 125 = unseen
MAXGAP = 15.0                                      # s between the onsets of the two Gabors of a pair
CALIPER, NMATCH = 0.02, 10                         # ln contrast; random matchings averaged
KNULL, NMATCH_NULL = 50, 2                         # within-cell shuffles for the null centre of D; matchings per shuffle
NBIN = 4                                           # contrast bins (quantiles within subject x side) for the kill-test shuffle
MIN_PAIRS, MIN_SUBJ = 20, 24
BOUND = 0.03                                       # KEPT, NOT USED: 90% CI of D_unseen inside +-3 points
NPERM, NBOOT, SEED = 10000, 10000, 20261214
FILES_SEALED = ["experiments/next_trial_priming/DESIGN.md", "experiments/next_trial_priming/run.py",
                "experiments/next_trial_priming/killtest.py", "experiments/ds006171_r/killtest.py",
                "experiments/next_trial_priming/out/killtest.json", "experiments/next_trial_priming/inputs_manifest.txt"]
MANIFEST = HERE / "inputs_manifest.txt"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def input_files():
    return [ROOT / "experiments" / "rules" / "evidence.py"] + sorted(RAW.glob("sub-*/eeg/*_task-nocue_events.tsv"))


def manifest_text():
    return "".join(f"{sha(f)}  {f.relative_to(ROOT).as_posix()}\n" for f in input_files())


# ------------------------------------------------------------------ data
def subjects():
    return sorted(f.parent.parent.name for f in RAW.glob("sub-*/eeg/*_task-nocue_events.tsv"))


NCELL = 4 * NBIN


def bins_of(side, lnc):
    """Shuffle cell: side x contrast bin (NBIN quantile bins of ln contrast within side) x parity of the trial's
    order within its side. The parity split keeps the two trials of a same-side pair in different cells: a
    permutation inside one cell is without replacement, so an unseen answer on one trial would raise the chance of
    "seen" on its cell-mate by about rate / (n - 1), a same-side bias of about +1 point that other-side pairs never get."""
    cell = np.zeros(len(side), int)
    for sd in (0, 1):
        i = np.where(side == sd)[0]
        if len(i):
            r = np.argsort(np.argsort(lnc[i], kind="stable"), kind="stable")
            cell[i] = 2 * (sd * NBIN + (r * NBIN) // len(i)) + np.arange(len(i)) % 2
    return cell


def load(sub, answers=None, rng=None):
    """Gabor trials in file order: side, ln contrast, onset, answered (bool), cell (bins_of).
    `ans` (1 seen, 0 unseen, -1 none) only if answers is "real" or "shuffled"; see the module docstring."""
    assert answers in (None, "real", "shuffled")
    side, lnc, on, ans, cur = [], [], [], [], False
    with open(RAW / sub / "eeg" / f"{sub}_task-nocue_events.tsv") as fh:
        rd = csv.reader(fh, delimiter="\t")
        h = next(rd)
        ik, io, ic = h.index("trial_type"), h.index("onset"), h.index("gabor_contrast")
        for r in rd:
            k = int(r[ik])
            if k in STIM:
                cur = k in SIDE
                if cur:
                    side.append(SIDE[k]); lnc.append(np.log(float(r[ic]))); on.append(float(r[io])); ans.append(-1)
            elif k in RESP and cur:
                ans[-1] = 2 if answers is None else (1 if k == 124 else 0)      # 2 = answered, code dropped
                cur = False
    side, lnc, on, ans = np.array(side), np.array(lnc), np.array(on), np.array(ans)
    assert np.isfinite(lnc).all(), (sub, "a Gabor trial has no contrast")
    d = dict(sub=sub, side=side, lnc=lnc, onset=on, answered=ans >= 0, cell=bins_of(side, lnc))
    if answers == "real":
        d["ans"] = ans
    elif answers == "shuffled":
        d["ans"] = shuffle(d, ans, rng)
    return d


def shuffle(d, ans, rng):
    """Permute the answers among the answered trials of each cell (bins_of) of one subject."""
    out = ans.copy()
    for c in range(NCELL):
        i = np.where(d["answered"] & (d["cell"] == c))[0]
        out[i] = ans[rng.permutation(i)]
    return out


def pairs(d):
    """Label-free part of the pairing: for each Gabor trial, is it paired with the Gabor before it (both answered,
    onsets within MAXGAP), and is that Gabor on the same side?"""
    n = len(d["side"])
    ok = np.zeros(n, bool); same = np.zeros(n, bool)
    ok[1:] = d["answered"][1:] & d["answered"][:-1] & (np.diff(d["onset"]) <= MAXGAP)
    same[1:] = d["side"][1:] == d["side"][:-1]
    return ok, same


# ------------------------------------------------------------------ measurement
def match(la, lb, rng):
    """1:1 nearest ln contrast within CALIPER, random processing order; returns index arrays into la and lb."""
    free = np.ones(len(lb), bool)
    ia, ib = [], []
    for i in rng.permutation(len(la)):
        dd = np.abs(lb - la[i])
        dd[~free] = np.inf
        j = int(dd.argmin())
        if dd[j] <= CALIPER:
            free[j] = False
            ia.append(i); ib.append(j)
    return np.array(ia, int), np.array(ib, int)


def slopes(d, ans):
    """OLS slope of the answer (0/1) on ln contrast, per side, over the answered trials."""
    b = np.zeros(2)
    for sd in (0, 1):
        i = d["answered"] & (d["side"] == sd)
        x = d["lnc"][i] - d["lnc"][i].mean()
        if i.sum() > 2 and (x ** 2).sum() > 0:
            b[sd] = float((x * ans[i]).sum() / (x ** 2).sum())
    return b


def raw(d, ans, rng, classes, nmatch):
    """For each class of the EARLIER trial's answer (0 unseen, 1 seen): share seen among matched same-side trials -
    share seen among matched other-side trials. Contrast matched within current side (1:1, CALIPER); what difference
    in ln contrast is left inside a pair is removed with the side's slope. Both sides pooled, mean over matchings."""
    ok, same = pairs(d)
    prev = np.r_[-1, ans[:-1]]
    b = slopes(d, ans)
    out = {}
    for c in classes:
        num, npair, dl = 0.0, 0, 0.0
        for sd in (0, 1):
            A = np.where(ok & (prev == c) & same & (d["side"] == sd))[0]
            B = np.where(ok & (prev == c) & ~same & (d["side"] == sd))[0]
            if not len(A) or not len(B):
                continue
            la, lb, ya, yb = d["lnc"][A], d["lnc"][B], ans[A], ans[B]
            for _ in range(nmatch):
                ia, ib = match(la, lb, rng)
                x = float((la[ia] - lb[ib]).sum())
                num += float(ya[ia].sum() - yb[ib].sum()) - b[sd] * x; npair += len(ia); dl += x
        out[c] = (num / npair if npair else np.nan, npair / nmatch, dl / npair if npair else np.nan)
    return out


def measure(d, ans, rng, classes=(0, 1)):
    """One subject. D_unseen (tested) and D_seen (positive control): raw() on the answers, minus the mean of raw() over
    KNULL shuffles of the same answers within the shuffle cells (bins_of).
    Why the subtraction: raw() is not centred on zero when answers are independent of the trial before. Which trials
    enter a cell depends on answers, and neighbours on one side have neighbouring contrasts (staircase), so a trial's
    own answer changes who competes with it for a matching partner. Coin-flip answers gave +1.1 points after "unseen"
    and -1.5 after "seen" (label-free check, 40 repeats, SE 0.2). The shuffle has exactly this artefact and no link
    between an answer and the trial before it, so the difference is centred on zero under that null."""
    obs = raw(d, ans, rng, classes, NMATCH)
    null = {c: [] for c in classes}
    for _ in range(KNULL):
        r = raw(d, shuffle(d, ans, rng), rng, classes, NMATCH_NULL)
        for c in classes:
            null[c].append(r[c][0])
    out = {}
    for c in classes:
        k = "unseen" if c == 0 else "seen"
        out[f"pairs_{k}"] = obs[c][1]
        nl = np.array(null[c], float)
        if obs[c][1] >= MIN_PAIRS and np.isfinite(nl).sum() >= KNULL // 2:
            out[f"D_{k}"] = obs[c][0] - float(np.nanmean(nl)); out[f"raw_{k}"] = obs[c][0]
            out[f"null_{k}"] = float(np.nanmean(nl)); out[f"dlnc_{k}"] = obs[c][2]
    return out


# ------------------------------------------------------------------ group statistics and calls
def group(x, rng):
    """Mean, two-sided sign-flip p, bootstrap 95% and 90% CI over subjects."""
    x = np.asarray(x, float)
    sf = rng.choice([-1.0, 1.0], (NPERM, len(x)))
    p = (1 + int((np.abs((sf * x).mean(1)) >= abs(x.mean())).sum())) / (1 + NPERM)
    q = np.percentile(x[rng.integers(0, len(x), (NBOOT, len(x)))].mean(1), [2.5, 5, 95, 97.5])
    return dict(mean=float(x.mean()), p=p, ci95=[float(q[0]), float(q[3])], ci90=[float(q[1]), float(q[2])], n=len(x))


def sig(s):
    return s["p"] < 0.05 and (s["ci95"][0] > 0 or s["ci95"][1] < 0)


def decide(res, rng, control=True):
    """res: {subject: measure() output}. Calls as in DESIGN section 5. control=False (kill test) skips the positive
    control, so KEPT, NOT USED cannot be called there; `inside_bound` is still reported."""
    du = [v["D_unseen"] for v in res.values() if "D_unseen" in v]
    st = dict(n_unseen=len(du))
    if len(du) < MIN_SUBJ:
        return "INCONCLUSIVE", st
    u = group(du, rng)
    st.update(unseen=u, inside_bound=bool(-BOUND < u["ci90"][0] and u["ci90"][1] < BOUND))
    ds = [v["D_seen"] for v in res.values() if "D_seen" in v]
    if control and len(ds) >= MIN_SUBJ:
        st["seen"] = group(ds, rng)
    if sig(u):
        return ("SAME-SIDE HELPS" if u["mean"] > 0 else "SAME-SIDE HURTS"), st
    if st["inside_bound"] and "seen" in st and sig(st["seen"]):
        return "KEPT, NOT USED", st
    return "INCONCLUSIVE", st


# ------------------------------------------------------------------ staircase check (rival d), label-free
def staircase():
    """From the contrast column and the side codes only (DESIGN section 4)."""
    per = {}
    for s in subjects():
        d = load(s)
        own, oth, last = [], [], {}
        for sd, l in zip(d["side"], d["lnc"]):
            if sd in last:
                own.append(l - last[sd])
            if 1 - sd in last:
                oth.append(l - last[1 - sd])
            last[sd] = l
        own, oth = np.array(own), np.array(oth)
        per[s] = dict(n_left=int((d["side"] == 0).sum()), n_right=int((d["side"] == 1).sum()),
                      own_nonzero=float((own != 0).mean()), own_up=float((own > 0).mean()),
                      med_abs_own=float(np.median(np.abs(own))), med_abs_other=float(np.median(np.abs(oth))),
                      med_up=float(np.median(own[own > 0])) if (own > 0).any() else None,
                      med_down=float(np.median(-own[own < 0])) if (own < 0).any() else None,
                      sd_lnc_within_side=float(np.mean([d["lnc"][d["side"] == k].std() for k in (0, 1)])))
    hit = [v["own_nonzero"] > 0.5 and v["med_abs_own"] < v["med_abs_other"] for v in per.values()]
    g = lambda k: float(np.median([v[k] for v in per.values() if v[k] is not None]))
    out = dict(n_subjects=len(per), share_subjects_per_side=float(np.mean(hit)),
               verdict="PER-SIDE STAIRCASE" if np.mean(hit) >= 0.9 else "NO PER-SIDE STAIRCASE",
               median=dict(own_nonzero=g("own_nonzero"), own_up=g("own_up"), med_abs_own=g("med_abs_own"),
                           med_abs_other=g("med_abs_other"), med_up=g("med_up"), med_down=g("med_down"),
                           sd_lnc_within_side=g("sd_lnc_within_side")),
               per_subject=per)
    (HERE / "out").mkdir(exist_ok=True)
    json.dump(out, open(HERE / "out" / "staircase.json", "w"), indent=1)
    print("staircase check:", out["verdict"], f"({100 * out['share_subjects_per_side']:.0f}% of {len(per)} subjects)",
          {k: round(v, 4) for k, v in out["median"].items()})
    return out


# ------------------------------------------------------------------ modes
def check():
    staircase()
    rng = np.random.default_rng(SEED + 1)
    res, tot = {}, dict(gabor=0, answered=0, paired=0, same=0)
    for s in subjects():
        d = load(s)                                   # no answer code kept
        assert "ans" not in d
        ok, same = pairs(d)
        tot["gabor"] += len(ok); tot["answered"] += int(d["answered"].sum()); tot["paired"] += int(ok.sum()); tot["same"] += int((ok & same).sum())
        coin = np.where(d["answered"], rng.integers(0, 2, len(ok)), -1)     # coin flip: NOT an answer
        res[s] = measure(d, coin, rng)
    n = len(res)
    print(f"{n} subjects; per subject: Gabor {tot['gabor'] / n:.0f}, answered {tot['answered'] / n:.0f}, paired {tot['paired'] / n:.0f}, "
          f"of which same side {tot['same'] / n:.0f}")
    call, st = decide(res, rng)
    print("COIN-FLIP ANSWERS (pipeline check only):", call, "median pairs after pseudo-unseen",
          float(np.median([v["pairs_unseen"] for v in res.values()])),
          {k: (round(st[k]["mean"], 4), [round(c, 4) for c in st[k]["ci95"]]) for k in ("unseen", "seen") if k in st})
    assert not (HERE / "out" / "result.json").exists(), "result.json already exists"
    print("inputs manifest:", "matches" if MANIFEST.exists() and MANIFEST.read_text() == manifest_text() else "MISSING OR STALE (python -I run.py manifest)")
    print("check OK: no answer was read")


def run():
    sys.path.insert(0, str(ROOT / "experiments" / "rules"))
    from evidence import require_sealed
    for f in FILES_SEALED:
        require_sealed(str(ROOT / f))
    assert not (HERE / "out" / "result.json").exists(), "out/result.json exists: refusing to overwrite"
    assert manifest_text() == MANIFEST.read_text(), "an input file differs from the sealed inputs_manifest.txt"
    assert json.load(open(HERE / "out" / "killtest.json"))["PASS"] is True, "the kill test did not pass: the study is dropped"
    rng = np.random.default_rng(SEED)
    res = {}
    for s in subjects():
        d = load(s, answers="real")
        h, m, _, _ = RK.counts(s)                     # answer polarity: 124 = seen = hit, 125 = unseen = miss. Assert only.
        assert (int((d["ans"] == 1).sum()), int((d["ans"] == 0).sum())) == (h, m), (s, "seen/unseen totals differ from counts()")
        res[s] = measure(d, d["ans"], rng)
    call, st = decide(res, rng)
    out = dict(verdict=call, stats=st, bound=BOUND, caliper=CALIPER, per_subject=res,
               staircase=json.load(open(HERE / "out" / "staircase.json"))["verdict"],
               sha={f: sha(ROOT / f) for f in FILES_SEALED}, inputs_manifest_sha=sha(MANIFEST),
               reading="Behaviour only. A negative D is not proof of inhibition (per-side threshold drift), a positive D "
                       "is not proof of a trace beyond attention to the last side. See DESIGN.md section 8.")
    (HERE / "out").mkdir(exist_ok=True)
    json.dump(out, open(HERE / "out" / "result.json", "w"), indent=1)
    print(call, {k: (round(st[k]["mean"], 4), [round(c, 4) for c in st[k]["ci95"]], st[k]["p"]) for k in ("unseen", "seen") if k in st})


if __name__ == "__main__":
    {"check": check, "run": run, "manifest": lambda: (MANIFEST.write_text(manifest_text()), print("wrote", MANIFEST, sha(MANIFEST)))}[sys.argv[1]]()
