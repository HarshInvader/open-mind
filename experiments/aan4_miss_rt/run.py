"""Round 25 #1: does a missed threshold tone change how fast people press "not heard", against no-tone trials? DRAFT, not sealed.

    .venv/bin/python -I experiments/aan4_miss_rt/run.py check     # label-free: counts, polarity, pooled RT summaries, one pass on pseudo-labels
    .venv/bin/python -I experiments/aan4_miss_rt/run.py manifest  # label-free, before sealing: writes inputs_manifest.txt (sha256 of every input)
    .venv/bin/python -I experiments/aan4_miss_rt/run.py run       # sealed only: pairs times with trial types -> out/result.json (never overwrites)

Everything follows DESIGN.md. killtest.py imports the pipeline from this file, so the kill test and the real run measure
with the same code. Seeds fixed. Writes only to this folder. Behaviour only: no EEG is read. The data files are
untrusted: they are parsed as text (split on tabs, int() / float()), never executed or imported.

Data: Eklund, Gerdfeldter & Wiens 2019 ("AAN4"), figshare 10.17045/sthlmuni.8281406, CC BY 4.0 (DATA.md).
Log columns: fp, trial, block, cond (0 threshold tone, 1 clearly audible tone, 2 no tone), level, gonogo, pressed, RT, aware, trigger.
In the "press if not heard" blocks a response time exists only for a "not heard" press, so every timed trial there has
the same answer. What stays blind until `run` is which timed press belongs to which TRIAL TYPE:
  load(read_types=False)  reads trial, block, gonogo, pressed, RT. The cond column is never indexed.
  counts() / set_counts() read trial, block, cond, gonogo, pressed, aware. The RT column is never indexed.
"""
import hashlib, json, sys
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "datasets" / "local" / "r25_aan4_logs"
LOGS = DATA / "data" / "log"
HEADER = ["fp", "trial", "block", "cond", "level", "gonogo", "pressed", "RT", "aware", "trigger"]
NTRIAL, NBLOCK, PER_BLOCK, SET = 600, 6, 100, 10
EXCLUDED = {50: "authors' exclusion: stopped after half the experiment (AAN4_behavior.R; 52 subjects in the paper)"}
MISS, CR, CTRL = 0, 2, 1          # cond codes among timed presses in the "press if not heard" blocks
DROP_FIRST = 10                   # first 10 trials of every block dropped (rule slips after the instruction switch)
VALID = (0.15, 2.4)               # s; the response window closes at 2.4 s
CLIP = 3.0                        # log RT winsorised at the subject's median +- CLIP robust SDs (all usable presses, label-free)
MIN_BLOCK = 3                     # a block counts if it has >= 3 usable misses and >= 3 usable CRs
MIN_MISS, MIN_CR = 10, 10         # per subject, over the blocks that count
MIN_SETS = 10                     # secondary Ms: sets of 10 with a usable CR and >= 1 usable miss
FLOOR = 40                        # subjects with an M, else INCONCLUSIVE
BOUND = 4.0                       # EQUAL-WITHIN-4: 95% interval inside +-4 (units: 100 x log, about %)
SEED = 20261225
FILES_SEALED = ["experiments/aan4_miss_rt/DESIGN.md", "experiments/aan4_miss_rt/run.py", "experiments/aan4_miss_rt/killtest.py",
                "experiments/aan4_miss_rt/DATA.md", "experiments/aan4_miss_rt/out/killtest.json",
                "experiments/aan4_miss_rt/inputs_manifest.txt"]
MANIFEST = HERE / "inputs_manifest.txt"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def log_files():
    fs = sorted(LOGS.glob("fp*/AAN4_fp*.txt"))
    if len(fs) != 53:
        raise RuntimeError(f"expected 53 behaviour logs, found {len(fs)}")
    return fs


def input_files():
    return [ROOT / "experiments" / "rules" / "evidence.py", DATA / "AAN4_beh_data_and_R_scripts.zip"] + log_files()


def manifest_text():
    return "".join(f"{sha(f)}  {f.relative_to(ROOT).as_posix()}\n" for f in input_files())


# ------------------------------------------------------------------ reading (text only)
def rows(f, cols):
    """Yield tuples of the named columns (strings) for the 600 trial rows. Only the named columns are indexed."""
    L = f.read_text(encoding="ascii", errors="strict").splitlines()
    if [x.strip() for x in L[6].split("\t")] != HEADER:
        raise RuntimeError(f"{f.name}: unexpected header")
    body = [l.split("\t") for l in L[7:] if l.strip()]
    if len(body) != NTRIAL or any(len(r) != len(HEADER) for r in body):
        raise RuntimeError(f"{f.name}: expected {NTRIAL} rows of {len(HEADER)} fields")
    ix = [HEADER.index(c) for c in cols]
    for r in body:
        yield tuple(r[i].strip() for i in ix)


def subject_id(f):
    return int(f.stem.split("fp")[1])


def structure(trial, block):
    """Trial numbers 1..600 in order, six blocks of 100. Returns position in block (0..99)."""
    if list(trial) != list(range(1, NTRIAL + 1)) or list(block) != [1 + i // PER_BLOCK for i in range(NTRIAL)]:
        raise RuntimeError("trial / block columns are not 1..600 in six blocks of 100")
    return np.arange(NTRIAL) % PER_BLOCK


def counts():
    """Behaviour totals only (no RT). {subject: dict(rate=..., nh_blocks=..., n=...)}.
    rate[(instr, cond)] = share of trials with a press, instr 'heard' / 'notheard' decided by polarity().
    n[block][cond] = number of presses in a "press if not heard" block after the first DROP_FIRST trials."""
    out = {}
    for f in log_files():
        s = subject_id(f)
        if s in EXCLUDED:
            continue
        R = np.array([[int(x) for x in r] for r in rows(f, ("trial", "block", "cond", "gonogo", "pressed", "aware"))])
        pos = structure(R[:, 0], R[:, 1])
        blk, cond, go, pr, aw = R[:, 1], R[:, 2], R[:, 3], R[:, 4], R[:, 5]
        if not (set(cond) <= {0, 1, 2} and set(go) <= {0, 1} and set(pr) <= {0, 1} and set(aw) <= {0, 1}):
            raise RuntimeError(f"fp{s}: unexpected codes")
        for b in range(1, NBLOCK + 1):
            if len(set(go[blk == b])) != 1:
                raise RuntimeError(f"fp{s}: the instruction changes inside block {b}")
            for k in range(PER_BLOCK // SET):
                c = cond[(blk == b) & (pos // SET == k)]
                if ((c == 0).sum(), (c == 1).sum(), (c == 2).sum()) != (8, 1, 1):
                    raise RuntimeError(f"fp{s}: a set of 10 is not 8 threshold, 1 audible, 1 no-tone")
        d = dict(press={(g, c): float(pr[(go == g) & (cond == c)].mean()) for g in (0, 1) for c in (0, 1, 2)},
                 aware_is_press={g: bool((aw[go == g] == pr[go == g]).all()) for g in (0, 1)},
                 aware_is_nopress={g: bool((aw[go == g] == 1 - pr[go == g]).all()) for g in (0, 1)},
                 blocks={g: sorted(set(blk[go == g])) for g in (0, 1)}, n={}, sets={})
        keep = pos >= DROP_FIRST
        for g in (0, 1):
            for b in d["blocks"][g]:
                m = (blk == b) & keep & (pr == 1)
                d["n"][int(b)] = {c: int((m & (cond == c)).sum()) for c in (0, 1, 2)}
                d["sets"][int(b)] = {int(k): tuple(int((m & (pos // SET == k) & (cond == c)).sum()) for c in (0, 1, 2))
                                     for k in range(1, PER_BLOCK // SET)}
        out[s] = d
    return out


def polarity(C):
    """Behaviour counts only: fixes which gonogo code is "press if NOT heard" and checks the answers make sense.
    Returns that code. Checks, on group means and per subject where stated:
      - `aware` equals `pressed` in one instruction and 1 - pressed in the other, in every row of every subject;
      - no-tone trials: "heard" reports (false alarms) are rarer than "not heard" (correct rejections), in both instructions;
      - "heard" is reported more often at the threshold tone than on no-tone trials (hits > false alarms), and more
        often still at the clearly audible tone."""
    cand = [g for g in (0, 1) if all(c["aware_is_nopress"][g] and c["aware_is_press"][1 - g] for c in C.values())]
    if len(cand) != 1:
        raise RuntimeError("cannot fix the instruction code: `aware` is not press / no-press by instruction in every row")
    nh = cand[0]
    heard = {}
    for g in (0, 1):
        for c in (0, 1, 2):
            p = float(np.mean([v["press"][(g, c)] for v in C.values()]))
            heard[(g, c)] = 1 - p if g == nh else p
    for g in (0, 1):
        fa, hit, ctl = heard[(g, 2)], heard[(g, 0)], heard[(g, 1)]
        if not (fa < 1 - fa and fa < 0.25 and hit > fa + 0.1 and ctl > 0.85 and ctl > hit + 0.1):
            raise RuntimeError(f"'heard' rates do not have the expected polarity (instruction code {g}): no tone {fa:.3f}, threshold {hit:.3f}, audible {ctl:.3f}")
    for s, v in C.items():
        if len(v["blocks"][nh]) != 3 or len(v["blocks"][1 - nh]) != 3:
            raise RuntimeError(f"fp{s}: not three blocks per instruction")
    return nh, heard


def load(nh, read_types=False):
    """{subject: dict(rt, blk, setid, pos[, cond])}: the timed presses of the "press if not heard" blocks after the first
    DROP_FIRST trials of each block, in order. rt in s. blk 0..2. cond only if read_types (the real run)."""
    cols = ("trial", "block", "gonogo", "pressed", "RT") + (("cond",) if read_types else ())
    out = {}
    for f in log_files():
        s = subject_id(f)
        if s in EXCLUDED:
            continue
        R = list(rows(f, cols))
        pos = structure([int(r[0]) for r in R], [int(r[1]) for r in R])
        blocks = sorted({int(r[1]) for r in R if int(r[2]) == nh})
        rt, blk, st, cond, bno = [], [], [], [], []
        for i, r in enumerate(R):
            pressed = int(r[3])
            if (r[4] == "no") != (pressed == 0):
                raise RuntimeError(f"fp{s}: RT and pressed disagree")
            if int(r[2]) != nh or pos[i] < DROP_FIRST or not pressed:
                continue
            rt.append(float(r[4])); blk.append(blocks.index(int(r[1]))); st.append(pos[i] // SET); bno.append(int(r[1]))
            if read_types:
                cond.append(int(r[5]))
        out[s] = dict(rt=np.array(rt), blk=np.array(blk), setid=np.array(blk) * 100 + np.array(st), st=np.array(st), bno=np.array(bno),
                      cond=np.array(cond) if read_types else None)
    return out


def prepare(d):
    """Label-free: validity window, log, winsorising over all usable presses. Adds `lrt` (nan = unusable)."""
    rt = d["rt"]
    ok = np.isfinite(rt) & (rt >= VALID[0]) & (rt <= VALID[1])
    x = np.log(rt[ok])
    med = np.median(x); sd = 1.4826 * np.median(np.abs(x - med)) + 1e-9
    d["lrt"] = np.full(len(rt), np.nan)
    d["lrt"][ok] = np.clip(x, med - CLIP * sd, med + CLIP * sd)
    return d


# ------------------------------------------------------------------ measurement
def measure(lrt, blk, setid, lab):
    """One subject. lab: MISS / CR / CTRL for each timed press (real in `run`, pseudo elsewhere).
      M   (THE tested measure) miss - CR difference of mean log time inside each block, combined over blocks with weights
          1 / (1/n_miss + 1/n_CR): the least-squares estimate with a term for every block. x 100.
      Ms  (secondary, interval only) mean over sets of 10 of [mean log time of the set's misses - its CR]. x 100.
    Returns None if the subject has no M."""
    ok = np.isfinite(lrt)
    num = den = 0.0
    nm = nc = 0
    for b in range(3):
        m = ok & (blk == b) & (lab == MISS); c = ok & (blk == b) & (lab == CR)
        a, k = int(m.sum()), int(c.sum())
        if a < MIN_BLOCK or k < MIN_BLOCK:
            continue
        w = 1.0 / (1.0 / a + 1.0 / k)
        num += w * (lrt[m].mean() - lrt[c].mean()); den += w; nm += a; nc += k
    if den == 0 or nm < MIN_MISS or nc < MIN_CR:
        return None
    out = dict(M=100.0 * num / den, n_miss=nm, n_cr=nc)
    m = ok & (lab == MISS); c = ok & (lab == CR)
    cs, cx = setid[c], lrt[c]
    u, inv = np.unique(setid[m], return_inverse=True)
    mm = np.bincount(inv, lrt[m]) / np.bincount(inv)
    j = np.searchsorted(u, cs)
    hit = (j < len(u)) & (u[np.minimum(j, len(u) - 1)] == cs) if len(u) else np.zeros(len(cs), bool)
    if hit.sum() >= MIN_SETS:
        out["Ms"] = 100.0 * float((mm[j[hit]] - cx[hit]).mean()); out["n_sets"] = int(hit.sum())
    return out


def tint(x):
    """Two-sided 95% t-interval over subjects."""
    x = np.asarray(x, float)
    n = len(x)
    if n < 3:
        return dict(mean=float(x.mean()) if n else None, sd=None, lo=-np.inf, hi=np.inf, n=n)
    h = stats.t.ppf(0.975, n - 1) * x.std(ddof=1) / np.sqrt(n)
    return dict(mean=float(x.mean()), sd=float(x.std(ddof=1)), lo=float(x.mean() - h), hi=float(x.mean() + h), n=n)


def decide(vals):
    """vals: per-subject M. Each label says only what the interval shows (DESIGN.md section 5)."""
    st = tint(vals)
    if st["n"] < FLOOR:
        return "INCONCLUSIVE", st
    if st["lo"] > 0:
        return "SLOWER", st
    if st["hi"] < 0:
        return "FASTER", st
    if -BOUND < st["lo"] and st["hi"] < BOUND:
        return "EQUAL-WITHIN-4", st
    return "INCONCLUSIVE", st


def pseudo(d, n, rng):
    """Label-free null labels for one subject: inside each block the real numbers of timed misses, CRs and audible-tone
    presses (behaviour counts) are dealt at random over that block's timed presses. The times stay in place."""
    lab = np.empty(len(d["rt"]), int)
    for b in np.unique(d["bno"]):
        i = np.where(d["bno"] == b)[0]
        k = n[int(b)]
        if k[0] + k[1] + k[2] != len(i):
            raise RuntimeError("behaviour counts and timed presses disagree")
        lab[i] = rng.permutation(np.r_[np.full(k[0], MISS), np.full(k[1], CTRL), np.full(k[2], CR)])
    return lab


def analyse(D, labels):
    res = {s: measure(d["lrt"], d["blk"], d["setid"], labels[s]) for s, d in D.items()}
    excl = {s: f"fewer than {MIN_MISS} usable misses or {MIN_CR} usable correct rejections in blocks with >= {MIN_BLOCK} of each" for s, r in res.items() if r is None}
    res = {s: r for s, r in res.items() if r is not None}
    call, st = decide([r["M"] for r in res.values()])
    return dict(call=call, M=st, n_with_M=st["n"], excluded=excl,
                Ms_secondary_interval_only=tint([r["Ms"] for r in res.values() if "Ms" in r]), per_subject=res)


# ------------------------------------------------------------------ modes
def setup():
    C = counts()
    nh, heard = polarity(C)
    D = {s: prepare(d) for s, d in load(nh, read_types=False).items()}
    if any(d["cond"] is not None for d in D.values()):
        raise RuntimeError("label-free modes must not load trial types with the times")
    return C, nh, heard, D


def check():
    rng = np.random.default_rng(SEED + 1)
    C, nh, heard, D = setup()
    print(f"{len(D)} subjects ({len(EXCLUDED)} excluded: {EXCLUDED}); 'press if not heard' is gonogo == {nh}")
    print("mean 'heard' rate (behaviour counts) by instruction and trial type:",
          {("press-if-not-heard" if g == nh else "press-if-heard", {0: "threshold", 1: "audible", 2: "no tone"}[c]): round(v, 3) for (g, c), v in heard.items()})
    tot = {s: np.sum([[v[c] for c in (0, 1, 2)] for b, v in C[s]["n"].items() if b in C[s]["blocks"][nh]], axis=0) for s in D}
    for nm, i in (("missed threshold tones", 0), ("no-tone 'not heard' (CR)", 2), ("audible tones pressed 'not heard'", 1)):
        v = [t[i] for t in tot.values()]
        print(f"   timed presses per subject, {nm}: median {np.median(v):.0f} (min {min(v)}, max {max(v)})")
    use = [float(np.isfinite(d["lrt"]).mean()) for d in D.values()]
    med = [float(np.exp(np.nanmedian(d["lrt"]))) for d in D.values()]
    sdw = [float(np.mean([np.nanstd(d["lrt"][d["blk"] == b]) for b in range(3)])) for d in D.values()]
    print(f"   pooled over trial types: usable share {np.mean(use):.4f} (min {min(use):.3f}); median RT {np.median(med):.3f} s; within-block SD of log RT {np.median(sdw):.3f} ({min(sdw):.2f}-{max(sdw):.2f})")
    for k in (1, 2, 10):
        r = []
        for d in D.values():
            for b in range(3):
                x = d["lrt"][(d["blk"] == b) & np.isfinite(d["lrt"])]
                if len(x) > 2 * k + 2:
                    nb = neighbour_mean(x, k)
                    r.append(np.corrcoef(x, nb)[0, 1])
        print(f"   correlation of a press's log RT with the mean of its {k} neighbours each side (within block, all types): {np.mean(r):.3f}")
    labels = {s: pseudo(d, C[s]["n"], rng) for s, d in D.items()}
    out = analyse(D, labels)
    f = lambda v: None if v["mean"] is None else (round(v["mean"], 2), [round(v["lo"], 2), round(v["hi"], 2)], v["n"])
    print(f"   PSEUDO-LABELS (pipeline check only, no meaning): {out['call']}; M {f(out['M'])}; Ms {f(out['Ms_secondary_interval_only'])}; excluded {list(out['excluded'])}")
    if (HERE / "out" / "result.json").exists():
        raise RuntimeError("out/result.json already exists")
    print("inputs manifest:", "matches" if MANIFEST.exists() and MANIFEST.read_text() == manifest_text() else "MISSING OR STALE (run.py manifest)")
    print("check OK: no response time was paired with its trial type")


def neighbour_mean(x, k):
    n = len(x)
    cs = np.r_[0.0, np.cumsum(x)]
    i = np.arange(n)
    lo, hi = np.maximum(i - k, 0), np.minimum(i + k + 1, n)
    return (cs[hi] - cs[lo] - x) / (hi - lo - 1)


def run():
    sys.path.insert(0, str(ROOT / "experiments" / "rules"))
    from evidence import require_sealed
    for f in FILES_SEALED:
        require_sealed(str(ROOT / f))
    if json.load(open(HERE / "out" / "killtest.json")).get("PASS") is not True:
        raise RuntimeError("kill test did not pass: no run")
    if (HERE / "out" / "result.json").exists():
        raise RuntimeError("out/result.json exists: refusing to overwrite")
    if not MANIFEST.exists() or manifest_text() != MANIFEST.read_text():
        raise RuntimeError("an input file differs from the sealed inputs_manifest.txt")
    C = counts()
    nh, heard = polarity(C)                           # which code is "press if not heard", from behaviour counts
    D = {s: prepare(d) for s, d in load(nh, read_types=True).items()}
    labels = {}
    for s, d in D.items():
        if not set(d["cond"]) <= {MISS, CR, CTRL}:
            raise RuntimeError(f"fp{s}: unexpected trial type")
        for b in np.unique(d["bno"]):                 # the loader's types must reproduce the counts made without times
            got = {c: int(((d["bno"] == b) & (d["cond"] == c)).sum()) for c in (0, 1, 2)}
            if got != C[s]["n"][int(b)]:
                raise RuntimeError(f"fp{s} block {b}: trial types differ from the behaviour counts")
        labels[s] = d["cond"]
    out = analyse(D, labels)
    out["verdict"] = out["call"]
    out["bound"] = BOUND
    out["heard_rates"] = {f"{g}_{c}": v for (g, c), v in heard.items()}
    out["sha"] = {f: sha(ROOT / f) for f in FILES_SEALED}
    out["reading"] = ("M = miss - CR difference of mean log press time in the 'press if not heard' blocks, block terms, x 100. "
                      "SLOWER / FASTER: the 95% interval excludes 0, nothing more; neither shows a trace of the tone by itself "
                      "(lapses and fast guesses add presses to the misses: DESIGN.md sections 2, 8). EQUAL-WITHIN-4: |M| < 4 only. "
                      "Ms is an interval, never a call.")
    json.dump(out, open(HERE / "out" / "result.json", "x"), indent=1, default=float)
    print(out["verdict"], "M", out["M"], "| Ms", out["Ms_secondary_interval_only"])


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode not in ("check", "manifest", "run"):
        raise SystemExit("usage: run.py check | manifest | run")
    {"check": check, "run": run, "manifest": lambda: (MANIFEST.write_text(manifest_text()), print("wrote", MANIFEST.name, sha(MANIFEST)))}[mode]()
