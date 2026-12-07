"""Round 21 #4: is a miss slower than a correct rejection, and does the slowing grow with stimulus strength? DRAFT, not sealed.

    python -I run.py check    # label-free: loads every dataset WITHOUT answers, prints counts and RT summaries, checks the
                              # behaviour-count polarity, runs the pipeline once on pseudo-labels (levels permuted). Reads no trial's answer.
    python -I run.py manifest # label-free, before sealing: writes inputs_manifest.txt (sha256 of every input file)
    python -I run.py run      # sealed only: reads the answers -> out/result.json (refuses to overwrite one)

Everything follows DESIGN.md. killtest.py imports the pipeline from this file, so the kill test and the real run
measure with the same code. Seeds fixed. Writes only to out/. Behaviour only: no EEG is read.

How the label-free modes avoid the answer (the response time and the answer sit in the same file in all three sets):
  cohen     trials.csv is read by column index; the `resp` column is never indexed unless read_answers.
  ds006171  the response row's code (124 or 125) is the answer and its onset is the response time. The two codes are
            merged in one membership test (`k in RESP`) and the code is dropped; `subjective_r` / `objective_r` and the
            121/122 rows (asked only after some answers, so their presence is an answer proxy) are never read.
  sergent   trialinfo column 5 (audibility) is not indexed unless read_answers; counts() reads it with the SNR column
            only (behaviour totals, no timing column).
"""
import csv, hashlib, importlib.util, json, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COHEN = ROOT / "experiments" / "cohen_fixed_soa"
RAW = ROOT / "datasets" / "local" / "r19_ds006171" / "files"
SERG = ROOT / "datasets" / "local" / "sergent2021_decoded"
_sp = importlib.util.spec_from_file_location("r_kt", ROOT / "experiments" / "ds006171_r" / "killtest.py")
RK = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(RK)          # counts(): behaviour totals

DATASETS = ("cohen", "ds006171", "sergent")          # cohen is the primary; the other two cannot reach a primary M and are descriptive
PRIMARY = "cohen"
LEVELS = {"cohen": (17, 33, 50, 67, 83), "ds006171": (1,), "sergent": (1, 2, 3, 4, 5)}   # strength of each present level
VALID = {"cohen": (150.0, 2000.0), "ds006171": (0.45, 5.0), "sergent": (50.0, 5000.0)}   # ms from mask / s from Gabor / samples
FLOOR = {"cohen": 24, "ds006171": 24, "sergent": 12}
K = 10                       # "no" neighbours on each side for the local baseline
CLIP = 3.0                   # log RT winsorised at the subject's median +- CLIP robust SDs (all valid trials, label-free)
MIN_MISS, MIN_CR, MIN_LEVELS_DOSE = 10, 20, 3
BOUND = 0.015                # BOUND call: 90% CI of M inside +-1.5% (log units)
PRIMARY_RATE = 0.9           # M uses only a subject's levels whose "not seen" rate (behaviour counts) is >= this
NPERM, NBOOT, SEED = 10000, 10000, 20261211
RESP = (124, 125)
STIM_G, STIM_C = (11, 12, 21, 22), (31, 32)
COHEN_HOLD_ENDS = "2026-12-08T00:00"
FILES_SEALED = ["experiments/miss_slowing/DESIGN.md", "experiments/miss_slowing/run.py",
                "experiments/miss_slowing/killtest.py", "experiments/ds006171_r/killtest.py",
                "experiments/cohen_fixed_soa/count_trials.py", "experiments/miss_slowing/out/killtest.json",
                "experiments/miss_slowing/inputs_manifest.txt"]
MANIFEST = HERE / "inputs_manifest.txt"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def input_files():
    fs = [ROOT / "experiments" / "rules" / "evidence.py", COHEN / "trials.csv", COHEN / "trial_counts.csv"]
    fs += sorted(RAW.glob("sub-*/eeg/*_task-nocue_events.tsv"))
    fs += sorted(SERG.glob("S*.npz"))
    return fs


def manifest_text():
    return "".join(f"{sha(f)}  {f.relative_to(ROOT).as_posix()}\n" for f in input_files())


# ------------------------------------------------------------------ loaders
# Each returns {subject: dict(rt, level, ans)}: trials in presentation order; rt in the dataset's unit (nan = no
# response); level 0 = stimulus absent, else the strength in LEVELS; ans 1 = "not seen", 0 = "seen", -1 = none
# (ans is None unless read_answers).
def load_cohen(read_answers=False):
    """Report block, faces (5 SOAs) and mask-only (S150). RT is taken from MASK onset: the SOA code for faces, S150 for
    mask-only. Marker check (label-free, 2026-12-08, all 40 files): S153 follows S150 by 50 samples in 6117 of 6163
    mask-only trials (49-51 in all) and follows the SOA code by 50 in 99.3% of face trials; no marker precedes S150. trials.csv stores response - face onset, which would add the SOA
    itself to every face trial. 500 Hz. resp: 1 = seen, 2 = unseen (count_trials.py)."""
    with open(COHEN / "trials.csv") as f:
        rd = csv.reader(f)
        h = next(rd)
        c = {k: h.index(k) for k in ("sub", "block", "kind", "soa", "onset", "mask", "rt_samples")}
        ci = h.index("resp") if read_answers else None
        rows = {}
        for r in rd:
            if r[c["block"]] != "report" or r[c["kind"]] not in ("face", "150"):
                continue
            face = r[c["kind"]] == "face"
            if face and (r[c["soa"]] == "" or r[c["mask"]] == ""):
                continue
            on = int(r[c["onset"]])
            lag = int(r[c["mask"]]) - on if face else 0
            rt = (int(r[c["rt_samples"]]) - lag) * 2.0 if r[c["rt_samples"]] != "" else np.nan
            a = ({"1": 0, "2": 1}.get(r[ci], -1),) if read_answers else ()
            rows.setdefault(r[c["sub"]], []).append((on, rt, int(r[c["soa"]]) if face else 0, rt + lag * 2.0) + a)
    out = {}
    for s, v in rows.items():
        v = np.array(sorted(v), float)
        out[s] = dict(rt=v[:, 1], level=v[:, 2].astype(int), rt_alt=v[:, 3],        # rt_alt: from FACE onset (S150 for mask-only)
                      ans=v[:, 4].astype(int) if read_answers else None)
    return out


def load_ds006171(read_answers=False):
    """RT = onset of the answer row (124 or 125, the first before the next stimulus) minus the stimulus code's onset.
    The yes/no screen appears 250-350 ms after the Gabor with randomised answer positions: a delayed, unspeeded answer."""
    out = {}
    for f in sorted(RAW.glob("sub-*/eeg/*_task-nocue_events.tsv")):
        rt, lev, ans, cur = [], [], [], None
        with open(f) as fh:
            rd = csv.reader(fh, delimiter="\t")
            h = next(rd)
            ik, io = h.index("trial_type"), h.index("onset")
            for r in rd:
                k = int(r[ik])
                if k in STIM_G or k in STIM_C:
                    if cur is not None:
                        rt.append(np.nan); lev.append(cur[0]); ans.append(-1)
                    cur = (1 if k in STIM_G else 0, float(r[io]))
                elif k in RESP and cur is not None:
                    rt.append(float(r[io]) - cur[1]); lev.append(cur[0])
                    ans.append((1 if k == 125 else 0) if read_answers else -1)
                    cur = None
        if cur is not None:
            rt.append(np.nan); lev.append(cur[0]); ans.append(-1)
        out[f.parent.parent.name] = dict(rt=np.array(rt), level=np.array(lev), ans=np.array(ans) if read_answers else None)
    return out


def load_sergent(read_answers=False):
    """trialinfo columns (authors' Params.m, 1-based 2, 6, 7, 8, 9): SNR level (1 = absent, checked from behaviour counts
    in check()), audibility 0-10, trial begin, question, response samples. The latency used is response - question of
    the FIRST question, asked 1.5-3 s (in samples of unverified rate) after trial begin: delayed. "Not heard" is the
    authors' bin, audibility 0-4, from the later rating."""
    out = {}
    for f in sorted(SERG.glob("S*.npz"), key=lambda p: int(p.stem[1:])):
        T = np.load(f)["trialinfo"]
        o = np.argsort(T[:, 6], kind="stable")
        out[f.stem] = dict(rt=(T[o, 8] - T[o, 7]).astype(float), level=T[o, 1].astype(int) - 1,
                           ans=(T[o, 5] <= 4).astype(int) if read_answers else None)
    return out


LOAD = {"cohen": load_cohen, "ds006171": load_ds006171, "sergent": load_sergent}


def no_rates(ds):
    """Behaviour totals only: {subject: {level: share of answered trials answered "not seen"}} (level 0 = absent)."""
    out = {}
    if ds == "cohen":
        for r in csv.DictReader(open(COHEN / "trial_counts.csv")):
            d = {L: (int(r[f"soa{L}_seen"]), int(r[f"soa{L}_unseen"])) for L in LEVELS[ds]}
            d[0] = (int(r["maskonly_seen"]), int(r["maskonly_unseen"]))
            out[r["sub"]] = {L: (u / (s + u) if s + u else 0.0) for L, (s, u) in d.items()}
    elif ds == "ds006171":
        for f in sorted(RAW.glob("sub-*/eeg/*_task-nocue_events.tsv")):
            s = f.parent.parent.name
            h, m, cr, fa = RK.counts(s)
            out[s] = {1: m / max(h + m, 1), 0: cr / max(cr + fa, 1)}
    else:
        for f in sorted(SERG.glob("S*.npz"), key=lambda p: int(p.stem[1:])):
            T = np.load(f)["trialinfo"][:, [1, 5]]
            out[f.stem] = {L: float((T[T[:, 0] == L + 1, 1] <= 4).mean()) for L in (0,) + LEVELS[ds]}
    return out


def primary_levels(ds, rates_s):
    """Label-free rule: the levels at which this subject answers "not seen" on >= PRIMARY_RATE of trials. Where nearly
    every trial is a miss, misses cannot gather in slow moments, whatever the time scale of those moments."""
    return tuple(L for L in LEVELS[ds] if rates_s[L] >= PRIMARY_RATE)


def polarity(ds, rates, subs):
    """Behaviour counts only. "Not seen" must be most common on absent trials and must not rise with strength; this is
    what fixes which answer code means "not seen" (and, for sergent, that SNR level 1 is the absent one)."""
    Ls = (0,) + LEVELS[ds]
    m = {L: float(np.mean([rates[s][L] for s in subs])) for L in Ls}
    v = [m[L] for L in Ls]
    if not (m[0] > 0.8 and all(m[0] > x - 0.02 for x in v[1:]) and all(a >= b - 0.02 for a, b in zip(v[1:-1], v[2:])) and v[-1] < m[0] - 0.2):
        raise RuntimeError(f"{ds}: 'not seen' rates by level do not have the expected polarity: {m}")
    return m


def winsor_log(rt, ok):
    out = np.full(len(rt), np.nan)
    x = np.log(rt[ok])
    med = np.median(x); sd = 1.4826 * np.median(np.abs(x - med)) + 1e-9
    out[ok] = np.clip(x, med - CLIP * sd, med + CLIP * sd)
    return out


def prepare(ds, d):
    """Label-free: validity window, log, winsorising. Adds `lrt` (nan = unusable), and `lrt_alt` for cohen (same trials)."""
    lo, hi = VALID[ds]
    rt = d["rt"]
    ok = np.isfinite(rt) & (rt >= lo) & (rt <= hi)
    d["lrt"] = winsor_log(rt, ok)
    if "rt_alt" in d:
        d["lrt_alt"] = winsor_log(d["rt_alt"], ok)
    return d


# ------------------------------------------------------------------ measurement
def resid(x, k=K):
    """x minus the mean of its k neighbours on each side in the same sequence (itself left out)."""
    n = len(x)
    cs = np.r_[0.0, np.cumsum(x)]
    i = np.arange(n)
    lo, hi = np.maximum(i - k, 0), np.minimum(i + k + 1, n)
    return x - (cs[hi] - cs[lo] - x) / (hi - lo - 1)


def measure(ds, lrt, level, no, plev):
    """One subject. `no`: boolean, trial answered "not seen". `plev`: the subject's primary levels (primary_levels).
    Among usable "no" trials, in order, each log RT has the local baseline (mean of the 10 "no" trials before and the
    10 after) removed. d_L = mean residual of misses at level L - mean residual of correct rejections.
      M   weighted mean of d_L over the primary levels only (THE tested measure); absent if none is usable
      Mp  the same over all usable levels (secondary)
      B   weighted slope of d_L on strength, times the strength range (descriptive)
    Weights 1 / (1/n_L + 1/n_CR). `raw_*`: the same without the local baseline."""
    use = no & np.isfinite(lrt)
    x, lev = lrt[use], level[use]
    cr = lev == 0
    if cr.sum() < MIN_CR or len(x) < 2 * K:
        return None
    r = resid(x)
    Ls = [L for L in LEVELS[ds] if (lev == L).sum() >= MIN_MISS]
    if not Ls:
        return None
    n = np.array([(lev == L).sum() for L in Ls], float)
    w = 1.0 / (1.0 / n + 1.0 / cr.sum())
    pm = np.array([L in plev for L in Ls])
    out = dict(n_cr=int(cr.sum()), n_miss={int(L): int(k) for L, k in zip(Ls, n)}, primary_levels=[int(L) for L in np.array(Ls)[pm]])
    for nm, v in (("", r), ("raw_", x)):
        d = np.array([v[lev == L].mean() for L in Ls]) - v[cr].mean()
        out[nm + "d"] = {int(L): float(k) for L, k in zip(Ls, d)}
        out[nm + "Mp"] = float((w * d).sum() / w.sum())
        if pm.any():
            out[nm + "M"] = float((w[pm] * d[pm]).sum() / w[pm].sum())
        if len(Ls) >= MIN_LEVELS_DOSE:
            xs = np.array(Ls, float); xm = (w * xs).sum() / w.sum()
            b = (w * (xs - xm) * (d - (w * d).sum() / w.sum())).sum() / (w * (xs - xm) ** 2).sum()
            out[nm + "B"] = float(b * (LEVELS[ds][-1] - LEVELS[ds][0]))
    return out


def group(x, rng):
    """Mean, one-sided sign-flip p for mean > 0 (`p`) and for mean < 0 (`p_neg`), bootstrap 95% and 90% CI over subjects."""
    x = np.asarray(x, float)
    if len(x) < 3:
        return dict(mean=float(x.mean()) if len(x) else None, p=1.0, p_neg=1.0, ci95=[-np.inf, np.inf], ci90=[-np.inf, np.inf], n=len(x))
    sf = (rng.choice([-1.0, 1.0], (NPERM, len(x))) * x).mean(1)
    p = (1 + int((sf >= x.mean()).sum())) / (1 + NPERM)
    pn = (1 + int((sf <= x.mean()).sum())) / (1 + NPERM)
    q = np.percentile(x[rng.integers(0, len(x), (NBOOT, len(x)))].mean(1), [2.5, 5, 95, 97.5])
    return dict(mean=float(x.mean()), p=p, p_neg=pn, ci95=[float(q[0]), float(q[3])], ci90=[float(q[1]), float(q[2])], n=len(x))


def decide(ds, res, rng, key="M"):
    """res: {subject: measure()}. The call rests on one measure (`key`), over the subjects that have it. DESIGN section 5."""
    st = group([v[key] for v in res.values() if key in v], rng)
    if st["n"] < FLOOR[ds]:
        return "INCONCLUSIVE", st
    if st["p"] < 0.05 and st["ci95"][0] > 0:
        return "SLOWING", st
    if st["p_neg"] < 0.05 and st["ci95"][1] < 0:          # tested before BOUND: a significantly negative M is never BOUND
        return "FASTER", st
    if -BOUND < st["ci90"][0] and st["ci90"][1] < BOUND:
        return "BOUND", st
    return "INCONCLUSIVE", st


def analyse(ds, D, labels, plev, rng):
    res, excl = {}, {}
    for s, d in D.items():
        m = measure(ds, d["lrt"], d["level"], labels[s], plev[s])
        if m is None:
            excl[s] = f"fewer than {MIN_CR} usable correct rejections, or no level with {MIN_MISS} usable misses"
        else:
            res[s] = m
            if "M" not in m:
                excl[s] = f"no level with a 'not seen' rate >= {PRIMARY_RATE} and {MIN_MISS} usable misses (pooled M only)"
    call, st = decide(ds, res, rng)
    out = dict(n_eligible=st["n"], excluded=excl, call=call, primary_M=st, tags=[])
    for nm, key in (("pooled_M_secondary", "Mp"), ("no_local_baseline_M", "raw_M"), ("no_local_baseline_pooled_M", "raw_Mp")):
        c, g = decide(ds, res, rng, key)
        out[nm] = dict(call=c, stats=g)
    out["B_descriptive"] = dict(stats=group([v["B"] for v in res.values() if "B" in v], rng),
                                note="never part of a call" + ("; NOT BLIND: the informal Gate 0 in cohen_fixed_soa/RESULTS.md "
                                                               "already looked at unseen RT by SOA" if ds == "cohen" else ""))
    out["by_level"] = {int(L): group([v["d"][L] for v in res.values() if L in v["d"]], rng) for L in LEVELS[ds]}
    if all("lrt_alt" in d for d in D.values()):           # cohen: the same measure timed from FACE onset (rival e's upper bracket)
        alt = {s: m for s, m in ((s, measure(ds, d["lrt_alt"], d["level"], labels[s], plev[s])) for s, d in D.items()) if m is not None}
        out["face_onset_secondary"] = {nm: dict(zip(("call", "stats"), decide(ds, alt, rng, key))) for nm, key in (("M", "M"), ("pooled_M", "Mp"))}
    raw = out["no_local_baseline_M"]["call"]
    if call == "SLOWING" and raw != "SLOWING":
        out["tags"].append("not present without the local baseline")
    if call != "SLOWING" and raw == "SLOWING":
        out["tags"].append("raw slowing removed by the local baseline (slow-state rival)")
    if out["pooled_M_secondary"]["call"] != call:
        out["tags"].append(f"pooled M (all levels, not lapse-protected) is called {out['pooled_M_secondary']['call']}")
    out["per_subject"] = res
    return out


def pseudo(d, rates, rng):
    """Label-free pseudo-data for one subject. The stimulus levels are permuted over the trials (the RT sequence stays
    in place), then at each level a random set of usable trials, of the size the behaviour rate gives, is called
    "not seen". Without the permutation the pseudo-misses would not be null: present trials of all answers differ in
    RT from absent ones. Returns (permuted level, no)."""
    level = rng.permutation(d["level"])
    no = np.zeros(len(level), bool)
    ok = np.isfinite(d["lrt"])
    for L, p in rates.items():
        i = np.where(ok & (level == L))[0]
        no[rng.permutation(i)[:int(round(len(i) * p))]] = True
    return level, no


# ------------------------------------------------------------------ modes
def pct(v):
    return None if v["mean"] is None else (round(100 * v["mean"], 2), [round(100 * c, 2) for c in v["ci95"]], v["n"])


def check():
    rng = np.random.default_rng(SEED + 1)
    for ds in DATASETS:
        D = {s: prepare(ds, d) for s, d in LOAD[ds](read_answers=False).items()}
        if any(d["ans"] is not None for d in D.values()):
            raise RuntimeError("check must not load answers")
        rates = no_rates(ds)
        if not set(rates) >= set(D):
            raise RuntimeError(f"{ds}: a subject has no behaviour counts")
        mean_no = polarity(ds, rates, list(D))
        plev = {s: primary_levels(ds, rates[s]) for s in D}
        ntr = [len(d["rt"]) for d in D.values()]
        usable = float(np.mean([np.isfinite(d["lrt"]).mean() for d in D.values()]))
        sd = float(np.mean([np.nanstd(d["lrt"]) for d in D.values()]))
        ac = float(np.mean([np.corrcoef(x[:-1], x[1:])[0, 1] for x in (d["lrt"][np.isfinite(d["lrt"])] for d in D.values())]))
        med = float(np.median([np.exp(np.nanmedian(d["lrt"])) for d in D.values()]))
        print(f"{ds}: {len(D)} subjects, trials/subject {min(ntr)}-{max(ntr)}, usable RT share {usable:.3f}, median RT {med:.3g} "
              f"({'ms from mask' if ds == 'cohen' else 's from Gabor' if ds == 'ds006171' else 'samples from question'}), "
              f"log-RT SD {sd:.3f}, lag-1 autocorrelation {ac:.3f}")
        print("   mean 'not seen' rate by level (behaviour counts):", {L: round(v, 3) for L, v in mean_no.items()})
        print(f"   subjects per primary level (own 'not seen' rate >= {PRIMARY_RATE}):", {L: sum(L in p for p in plev.values()) for L in LEVELS[ds]},
              "| with none:", sum(not p for p in plev.values()))
        labels = {}
        for s, d in D.items():                        # the permuted levels replace the real ones for this pipeline check
            d["level"], labels[s] = pseudo(d, rates[s], rng)
        out = analyse(ds, D, labels, plev, rng)
        print(f"   PSEUDO-LABELS (pipeline check only): {out['call']}, with a primary M {out['n_eligible']}; M % {pct(out['primary_M'])}; "
              f"pooled M % {pct(out['pooled_M_secondary']['stats'])}; B % {pct(out['B_descriptive']['stats'])}"
              + (f"; face-onset M % {pct(out['face_onset_secondary']['M']['stats'])}" if "face_onset_secondary" in out else ""))
        print("   median usable pseudo-misses per level:", {L: int(np.median([v["n_miss"].get(L, 0) for v in out["per_subject"].values()])) for L in LEVELS[ds]},
              "median pseudo-CR:", int(np.median([v["n_cr"] for v in out["per_subject"].values()])))
    if (HERE / "out" / "result.json").exists():
        raise RuntimeError("result.json already exists")
    print("inputs manifest:", "matches" if MANIFEST.exists() and MANIFEST.read_text() == manifest_text() else "MISSING OR STALE (python -I run.py manifest)")
    print("check OK: no trial's answer was read")


def run():
    import datetime as dt
    sys.path.insert(0, str(ROOT / "experiments" / "rules"))
    from evidence import require_sealed
    for f in FILES_SEALED:
        require_sealed(str(ROOT / f))
    if not json.load(open(HERE / "out" / "killtest.json"))["PASS"]:
        raise RuntimeError("kill test did not pass: no run")
    if (HERE / "out" / "result.json").exists():
        raise RuntimeError("out/result.json exists: refusing to overwrite")
    if manifest_text() != MANIFEST.read_text():
        raise RuntimeError("an input file differs from the sealed inputs_manifest.txt")
    if dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M") < COHEN_HOLD_ENDS:
        raise RuntimeError("Cohen hold has not ended")
    rng = np.random.default_rng(SEED)
    out = dict(bound=BOUND, primary_rate=PRIMARY_RATE, datasets={})
    for ds in DATASETS:
        D = {s: prepare(ds, d) for s, d in LOAD[ds](read_answers=True).items()}
        rates = no_rates(ds)
        polarity(ds, rates, list(D))                  # which code means "not seen": from behaviour counts
        if ds != "sergent":                           # the loader's answers must reproduce counts made by other code or files
            for s, d in D.items():                    # (cohen: trial_counts.csv; ds006171: ds006171_r counts()). sergent has one
                for L in (0,) + LEVELS[ds]:           # source only, so equality would be a tautology: polarity() is its check.
                    a = d["ans"][(d["level"] == L) & (d["ans"] >= 0)]
                    if len(a) and abs(a.mean() - rates[s][L]) > 1e-9:
                        raise RuntimeError(f"{ds} {s} level {L}: answer totals differ from the behaviour counts")
        labels = {s: d["ans"] == 1 for s, d in D.items()}
        plev = {s: primary_levels(ds, rates[s]) for s in D}
        out["datasets"][ds] = analyse(ds, D, labels, plev, rng)
    p = out["datasets"][PRIMARY]
    out["verdict"], out["tags"] = p["call"], p["tags"]
    out["secondary_support"] = {ds: out["datasets"][ds]["call"] == "SLOWING" for ds in DATASETS if ds != PRIMARY}
    out["sha"] = {f: sha(ROOT / f) for f in FILES_SEALED}
    out["inputs_manifest_sha"] = sha(MANIFEST)
    out["reading"] = ("Verdict = the Cohen call, which rests on M alone: miss - CR at the levels a subject almost never sees "
                      "(not-seen rate >= 0.9), timed from mask onset. SLOWING does not show decision evidence by itself (face+mask "
                      "differs physically from mask-only). BOUND bounds the mask-timed difference only; BOUND, FASTER and "
                      "INCONCLUSIVE do not support all-or-none. Pooled M, face-onset M and B are secondary; B is not blind on Cohen. "
                      "ds006171 and Sergent answers are delayed and count only if SLOWING. Cohen: derived statistics only. DESIGN.md 5, 8.")
    (HERE / "out").mkdir(exist_ok=True)
    json.dump(out, open(HERE / "out" / "result.json", "w"), indent=1)
    for ds in DATASETS:
        o = out["datasets"][ds]
        print(ds, o["call"], o["tags"], "M %", pct(o["primary_M"]), "p", o["primary_M"]["p"], "| pooled M %", pct(o["pooled_M_secondary"]["stats"]))


if __name__ == "__main__":
    {"check": check, "run": run, "manifest": lambda: (MANIFEST.write_text(manifest_text()), print("wrote", MANIFEST, sha(MANIFEST)))}[sys.argv[1]]()
