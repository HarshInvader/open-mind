"""Round 24 #4: on no-sound trials, is a sound reported more often just after a loud trial? Behaviour only.
Design: DESIGN.md. Data: Sergent et al. 2021 trial info (CC BY 4.0), datasets/local/sergent2021_decoded.

    python -I run.py check      # no real contrast: structure, totals, order groups, SE arithmetic, one pseudo-report pass
    python -I run.py manifest   # writes inputs_manifest.txt (sha256 of every input file)
    python -I run.py run        # sealed only: pairs real reports with the previous level -> out/result.json (refuses to overwrite)

Only the trial-info array is read (block, level, rating and two timing columns); no decoder output or EEG.
The per-trial real report exists in run() only: load() returns it only when asked (reports=True), and run() is the
only caller that asks. check and killtest.py see ratings as per-subject, per-block totals, and draw pseudo-reports
from those totals. The true-predecessor rule, the level codes and the column numbers are those of the sealed
round 24 #3 code (experiments/after_loud/run.py), imported unchanged.
"""
import hashlib, importlib.util, json, sys
from pathlib import Path

import numpy as np
from scipy.stats import t as tdist

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEC = ROOT / "datasets" / "local" / "sergent2021_decoded"
OUT = HERE / "out"
MANIFEST = HERE / "inputs_manifest.txt"
R3_CODE = ROOT / "experiments" / "after_loud" / "run.py"
R3_KILL = ROOT / "experiments" / "after_loud" / "out" / "killtest.json"
FILES_SEALED = ["experiments/after_loud_fa/DESIGN.md", "experiments/after_loud_fa/run.py",
                "experiments/after_loud_fa/killtest.py", "experiments/after_loud_fa/out/killtest.json",
                "experiments/after_loud_fa/inputs_manifest.txt"]

_spec = importlib.util.spec_from_file_location("after_loud_run", R3_CODE)
R3 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R3)        # definitions only; its modes run under __main__ and are never called here

NO_SOUND = R3.NO_SOUND              # authors' level codes: 1 = no sound, 2..6 = -13, -11, -9, -7, -5 dB
COL_BLOCK, COL_LEVEL, COL_START, COL_END = R3.COL_BLOCK, R3.COL_LEVEL, R3.COL_START, R3.COL_END
ADJ_TOL = R3.ADJ_TOL                # true predecessor: starts within 10 timing samples of the last trial's end
COL_RATING = 5                      # audibility rating 0-10 (the column used by the sealed round 23 #1 code)
LOUD, OTHER = (4, 5, 6), (1, 2, 3)  # previous trial: -9, -7 or -5 dB; no sound, -13 or -11 dB (the spec's split)
CUT = 1                             # a false report = a no-sound trial rated >= 1
SAMPLES_PER_MIN = 30000.0           # timing columns are 500 Hz samples
MIN_CELL = 20                       # a subject needs this many usable no-sound trials after loud, and after other
FLOOR = 15                          # eligible subjects needed for any call
BOUND = 0.08                        # 8 points of share; fixed in the spec
SHARE_BLOCKS = 15                   # two subjects share the order if this many of their blocks agree
SEED = 20261244


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def subject_files():
    return sorted((f for f in DEC.glob("S*.npz") if ".tmp" not in f.name), key=lambda p: int(p.stem[1:]))


def input_files():
    return [ROOT / "experiments" / "rules" / "evidence.py", R3_CODE, R3_KILL] + subject_files()


def manifest_text():
    return "".join(f"{sha(f)}  {f.relative_to(ROOT).as_posix()}\n" for f in input_files())


def residual(v, X):
    return v - X @ np.linalg.lstsq(X, v, rcond=None)[0]


def load(reports=False):
    """Per subject, the usable no-sound trials (level = no sound, with a true predecessor in the same block), in file
    order: block, lab (1 = previous trial loud), pos (minutes into the block), frac (position as a share of the block),
    bidx (index arrays, one per block) and btot (reports per block: a total). Also the full level and block columns
    (for the order groups) and the estimator vectors a (adjusted) and a_raw (plain difference in share), which are
    functions of level codes, order and timing only. With reports=True (run() only) the per-trial report is added."""
    out = {}
    for f in subject_files():
        T = np.load(f)["trialinfo"]
        block, level = T[:, COL_BLOCK].astype(int), T[:, COL_LEVEL].astype(int)
        start, end, rating = T[:, COL_START].astype(float), T[:, COL_END].astype(float), T[:, COL_RATING].astype(float)
        if not (np.all(np.isfinite(start)) and np.all(np.isfinite(end))):
            raise RuntimeError(f"{f.stem}: non-finite timing")
        if level.min() < 1 or level.max() > 6:
            raise RuntimeError(f"{f.stem}: level code outside 1-6")
        if np.any(np.diff(start) <= 0) or np.any(np.diff(block) < 0):
            raise RuntimeError(f"{f.stem}: trials are not in time order")
        ns_all = level == NO_SOUND
        if not np.all(np.isfinite(rating[ns_all])) or rating[ns_all].min() < 0 or rating[ns_all].max() > 10:
            raise RuntimeError(f"{f.stem}: audibility outside 0-10 on a no-sound trial")
        adj = np.r_[False, (block[1:] == block[:-1]) & (np.abs(start[1:] - end[:-1]) <= ADJ_TOL)]
        prev = np.r_[0, level[:-1]]
        prev[~adj] = 0
        pos, frac = np.zeros(len(start)), np.zeros(len(start))
        for b in np.unique(block):
            i = block == b
            pos[i] = (start[i] - start[i].min()) / SAMPLES_PER_MIN
            frac[i] = pos[i] / max(pos[i].max(), 1e-9)
        k = ns_all & adj
        if not np.all(np.isin(prev[k], LOUD + OTHER)):
            raise RuntimeError(f"{f.stem}: a previous level is neither loud nor other")
        if k.sum() < 50:
            raise RuntimeError(f"{f.stem}: too few usable no-sound trials")
        lab, B, rep = np.isin(prev[k], LOUD).astype(float), block[k], (rating[k] >= CUT).astype(float)
        bidx = [np.where(B == b)[0] for b in np.unique(B)]
        x = dict(block=B, lab=lab, pos=pos[k], frac=frac[k], bidx=bidx, btot=[int(rep[i].sum()) for i in bidx],
                 level_all=level, block_all=block, n=int(len(level)), n_ns=int(ns_all.sum()), n_true_pred=int(adj.sum()),
                 n_rep_all_ns=int((rating[ns_all] >= CUT).sum()))
        n1, n0 = lab.sum(), (1 - lab).sum()
        if n1 < 1 or n0 < 1:
            raise RuntimeError(f"{f.stem}: an empty previous-level cell")
        X = np.column_stack([(B == b).astype(float) for b in np.unique(B)] + [x["pos"] - x["pos"].mean()])
        lr = residual(lab, X)
        w = float((lr ** 2).sum())
        if w <= 1e-9:
            raise RuntimeError(f"{f.stem}: the previous-level label does not vary once the terms are removed")
        x.update(a=lr / w, weight=w, a_raw=lab / n1 - (1 - lab) / n0)
        if reports:
            x["rep"] = rep
        out[f.stem] = x
    return out


def totals(S):
    """Per subject, totals only: trials, usable no-sound trials after loud and after other, false reports in all,
    and [trials, reports] per block. None of it splits a report by the previous level."""
    return {s: dict(n=x["n"], n_ns=x["n_ns"], n_true_pred=x["n_true_pred"], n_usable=int(len(x["lab"])),
                    loud=int(x["lab"].sum()), other=int((1 - x["lab"]).sum()), n_rep=int(sum(x["btot"])),
                    n_rep_all_ns=x["n_rep_all_ns"], per_block=[[int(len(i)), int(k)] for i, k in zip(x["bidx"], x["btot"])],
                    weight=round(x["weight"], 6)) for s, x in S.items()}


def eligible(C):
    return [s for s, c in C.items() if c["loud"] >= MIN_CELL and c["other"] >= MIN_CELL]


def _subseq(a, b):
    it = iter(b)
    return all(v in it for v in a)


def order_groups(S):
    """Level codes only. Two subjects share the order if, in at least SHARE_BLOCKS blocks, the level sequence of one is
    the other's with trials missing (rejected trials leave gaps). The main group is the subject with the most partners,
    plus those partners; everyone else is 'other orders'."""
    seq = {s: {b: tuple(x["level_all"][x["block_all"] == b]) for b in np.unique(x["block_all"])} for s, x in S.items()}

    def share(s, t):
        n = 0
        for b in set(seq[s]) & set(seq[t]):
            u, v = sorted((seq[s][b], seq[t][b]), key=len)
            n += _subseq(u, v)
        return n >= SHARE_BLOCKS

    partners = {s: [t for t in S if t != s and share(s, t)] for s in S}
    top = max(S, key=lambda s: len(partners[s]))
    main = [s for s in S if s == top or s in partners[top]]
    return dict(shared=main, other=[s for s in S if s not in main])


def group(d):
    """Unweighted mean over subjects and a two-sided 95% t-interval (n - 1 degrees of freedom)."""
    d = np.asarray(d, float)
    n = len(d)
    if n < 2:
        raise RuntimeError("an interval needs at least 2 subjects")
    m, se = float(d.mean()), float(d.std(ddof=1) / np.sqrt(n))
    h = float(tdist.ppf(0.975, n - 1)) * se
    return dict(mean=m, se=se, lo=m - h, hi=m + h, n=int(n))


def contrast(S, Y, subs, key="a"):
    """Y: {subject: 0/1 per usable no-sound trial}. D_s = after-loud minus after-other difference in share; with
    key 'a' it is the least-squares difference with block terms and one linear position-in-block term."""
    per = {s: float(S[s][key] @ Y[s]) for s in subs}
    return group([per[s] for s in subs]), per


def flags(st):
    return dict(more=bool(st["lo"] > 0), fewer=bool(st["hi"] < 0), within=bool(st["lo"] > -BOUND and st["hi"] < BOUND))


def call(st):
    """Each label states only what the interval shows. An interval inside (0, 0.08) is both above 0 and under the
    bound, and the label says both."""
    if st["n"] < FLOOR:
        return "INVALID"
    f = flags(st)
    d = "MORE-AFTER-LOUD" if f["more"] else "FEWER-AFTER-LOUD" if f["fewer"] else ""
    if d and f["within"]:
        return d + "+WITHIN-8"
    return d or ("FLAT-WITHIN-8" if f["within"] else "INCONCLUSIVE")


def sampling_se(S, subs):
    """Arithmetic, from per-block totals and level codes: the SD of D when each block's reports fall on its trials
    at random (the kill test's no-effect world). Var of sum(a_i y_i) in a block of n trials with k reports is
    k (n - k) / (n (n - 1)) x sum((a_i - mean a)^2)."""
    v = 0.0
    for s in subs:
        x = S[s]
        for i, k in zip(x["bidx"], x["btot"]):
            n = len(i)
            if n > 1:
                v += k * (n - k) / (n * (n - 1)) * float(((x["a"][i] - x["a"][i].mean()) ** 2).sum())
    return float(np.sqrt(v) / len(subs))


def pseudo(x, rng, D=0.0, drift=0.0):
    """Pseudo-reports for one subject: each block keeps its real total, placed on that block's usable no-sound trials
    at random (drift = 0), or with odds that rise by a factor exp(drift) from block start to block end. Neither
    depends on the previous level. A plant D then changes the share by D between after-loud and after-other trials
    inside every block: where the block's rate is <= 0.5, non-reports in the group that should be higher are turned
    into reports with probability |D| / (1 - rate); otherwise reports in the other group are removed with probability
    |D| / rate. The expected difference in share is D in each block."""
    y = np.zeros(len(x["lab"]))
    for i, k in zip(x["bidx"], x["btot"]):
        n = len(i)
        if drift:
            pick = i[np.argsort(-(drift * x["frac"][i] + rng.gumbel(size=n)))[:k]]
        else:
            pick = rng.permutation(i)[:k]
        y[pick] = 1.0
        if D:
            p = k / n
            high = x["lab"][i] == (1.0 if D > 0 else 0.0)
            if p <= 0.5:
                flip = high & (y[i] == 0) & (rng.random(n) < abs(D) / (1 - p))
                y[i[flip]] = 1.0
            else:
                flip = ~high & (y[i] == 1) & (rng.random(n) < abs(D) / p)
                y[i[flip]] = 0.0
    return y


def full(S, Y, subs, groups):
    """Everything the run reports, for given 0/1 reports. check feeds it pseudo-reports, run the real ones."""
    st, per = contrast(S, Y, subs)
    st_raw, per_raw = contrast(S, Y, subs, "a_raw")
    res = dict(verdict=call(st), D=st, bound=BOUND, D_plain_difference_no_terms=st_raw,
               per_subject={s: dict(D=per[s], D_plain=per_raw[s]) for s in subs})
    for name in ("shared", "other"):
        g = [s for s in groups[name] if s in subs]
        res[f"D_{name}_order_subjects"] = group([per[s] for s in g]) if len(g) >= 3 else None
    return res


def check():
    S = load()
    C = totals(S)
    subs = eligible(C)
    G = order_groups(S)
    med = lambda k: int(np.median([c[k] for c in C.values()]))
    print(f"{len(S)} subjects; eligible (>= {MIN_CELL} usable no-sound trials after loud and after other): {len(subs)}")
    print(f"   usable no-sound trials: median {med('n_usable')}; after loud / after other: median {med('loud')} / {med('other')}, "
          f"minimum {min(c['loud'] for c in C.values())} / {min(c['other'] for c in C.values())}")
    rate = [c["n_rep"] / c["n_usable"] for c in C.values()]
    print(f"   false-report rate (totals, usable no-sound trials): mean {np.mean(rate):.3f}, range {min(rate):.2f}-{max(rate):.2f}")
    print(f"   order groups (level codes only): {len(G['shared'])} subjects share one order; other orders: {G['other']}")
    R3K = json.loads(R3_KILL.read_text())["cell_counts"]
    if {s: c["n_true_pred"] for s, c in C.items()} != {s: c["n_true_pred"] for s, c in R3K.items()}:
        raise RuntimeError("true-predecessor counts differ from the sealed round 24 #3 kill test")
    print("   true-predecessor counts equal those of the sealed round 24 #3 kill test")
    if len(subs) < FLOOR:
        raise RuntimeError("fewer eligible subjects than the floor")
    r = [float(np.corrcoef(S[s]["lab"], S[s]["frac"])[0, 1]) for s in subs]
    print(f"   after-loud label vs position in block (codes and timing): mean r {np.mean(r):+.3f}, range {min(r):+.3f} to {max(r):+.3f}")
    se = sampling_se(S, subs)
    print(f"   sampling SE of D from per-block totals (arithmetic): {se:.4f}; t {tdist.ppf(0.975, len(subs) - 1):.3f}; "
          f"half-width {tdist.ppf(0.975, len(subs) - 1) * se:.4f}")
    rng = np.random.default_rng(SEED + 1)
    res = full(S, {s: pseudo(S[s], rng) for s in subs}, subs, G)
    for name in ("D", "D_plain_difference_no_terms", "D_shared_order_subjects", "D_other_order_subjects"):
        st = res[name]
        if st is not None:
            print(f"   PSEUDO-REPORTS, {name} (pipeline check only): {st['mean']:+.3f}, SE {st['se']:.3f}, "
                  f"95% [{st['lo']:+.3f}, {st['hi']:+.3f}], n {st['n']}")
    print(f"   pseudo-report label: {res['verdict']}")
    print("out/result.json:", "EXISTS" if (OUT / "result.json").exists() else "absent")
    print("inputs manifest:", "matches" if MANIFEST.exists() and MANIFEST.read_text() == manifest_text() else "MISSING OR STALE (python -I run.py manifest)")
    print("check OK: no real report was paired with a previous level; no decoder output was read")


def run():
    sys.path.insert(0, str(ROOT / "experiments" / "rules"))
    from evidence import require_sealed
    for f in FILES_SEALED:
        require_sealed(str(ROOT / f))
    K = json.loads((OUT / "killtest.json").read_text())
    if K.get("PASS") is not True or K.get("n_studies", 0) < 1000:
        raise RuntimeError("kill test did not pass: no run")
    if (OUT / "result.json").exists():
        raise RuntimeError("out/result.json exists: refusing to overwrite")
    if manifest_text() != MANIFEST.read_text():
        raise RuntimeError("an input file differs from the sealed inputs_manifest.txt")
    S = load(reports=True)      # the only call that returns per-trial real reports
    C = totals(S)
    if C != K["totals"]:
        raise RuntimeError("totals differ from those used in the kill test")
    subs = eligible(C)
    if subs != K["eligible"]:
        raise RuntimeError("eligible subjects differ from the kill test's")
    G = order_groups(S)
    if G != K["order_groups"]:
        raise RuntimeError("order groups differ from the kill test's")
    if len(subs) < FLOOR:
        raise RuntimeError("fewer eligible subjects than the floor")
    res = full(S, {s: S[s]["rep"] for s in subs}, subs, G)     # the only place a real report meets the previous level
    for s in subs:
        x = S[s]
        r1, r0 = int((x["rep"] * x["lab"]).sum()), int((x["rep"] * (1 - x["lab"])).sum())
        if r1 + r0 != C[s]["n_rep"] or C[s]["loud"] + C[s]["other"] != C[s]["n_usable"]:
            raise RuntimeError(f"{s}: reports after loud and after other do not add up to the subject's total")
        if abs(res["per_subject"][s]["D_plain"] - (r1 / C[s]["loud"] - r0 / C[s]["other"])) > 1e-9:
            raise RuntimeError(f"{s}: the plain difference in share does not match its counts")
        res["per_subject"][s].update(loud=C[s]["loud"], other=C[s]["other"], reports_after_loud=r1, reports_after_other=r0,
                                     order="shared" if s in G["shared"] else "other")
    res["n_eligible"] = len(subs)
    res["order_groups"] = G
    res["sha"] = {f: sha(ROOT / f) for f in FILES_SEALED}
    res["reading"] = ("Verdict = the call on D alone (DESIGN.md 4, 8). A directional label says the share of no-sound trials rated >= 1 "
                      "differs by the level of the trial before, under the one trial order most subjects got; it does not say why "
                      "(lingering percept, a repeated response and a shifted criterion are not separated). FLAT-WITHIN-8 says |D| < 0.08, "
                      "not that D is 0. The interval is over subjects, not over trial orders.")
    OUT.mkdir(exist_ok=True)
    (OUT / "result.json").write_text(json.dumps(res, indent=1) + "\n")
    print(res["verdict"], {k: round(v, 4) for k, v in res["D"].items()})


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
