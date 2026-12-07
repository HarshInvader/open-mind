"""Round 21 #3, description only (see DESIGN.md). R = (miss - CR)/(hit - CR) at Pz, 320-600 ms, ds006171.

    python -I describe.py     # -> out/describe.json (refuses to overwrite)
"""
import csv, importlib.util, json, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
SRC = EXP / "tg_jitter_audit" / "out" / "prep"
RAW = EXP.parent / "datasets" / "local" / "r19_ds006171" / "files"
GAB, CATCH = (11, 12, 21, 22), (31, 32)
STIM = set(GAB) | set(CATCH)
WIN, SITE = (0.320, 0.600), "Pz"
MIN_CR, MIN_HM, NBOOT, SEED = 20, 30, 10000, 20261208

spec = importlib.util.spec_from_file_location("kt", EXP / "ds006171_r" / "killtest.py")
kt = importlib.util.module_from_spec(spec); spec.loader.exec_module(kt)


def answers(sub, code, con):
    rows = list(csv.DictReader(open(RAW / sub / "eeg" / f"{sub}_task-nocue_events.tsv"), delimiter="\t"))
    kinds = [int(r["trial_type"]) for r in rows]
    stim = [i for i, k in enumerate(kinds) if k in STIM]
    if not (len(stim) == len(code) and all(kinds[i] == c for i, c in zip(stim, code))):
        raise RuntimeError(f"{sub}: code sequence differs")
    for i, c in zip(stim, con):
        if np.isfinite(c) and abs(float(rows[i]["gabor_contrast"]) - c) > 1e-6:
            raise RuntimeError(f"{sub}: contrast differs at {i}")
    ans = np.full(len(stim), -1)
    for n, i in enumerate(stim):
        for k in kinds[i + 1:]:
            if k in STIM:
                break
            if k in (124, 125):
                ans[n] = 1 if k == 124 else 0
                break
    return ans


def ci(x, rng):
    b = x[rng.integers(0, len(x), (NBOOT, len(x)))].mean(1)
    return dict(mean=float(x.mean()), ci95=[float(v) for v in np.percentile(b, [2.5, 97.5])])


def main():
    out_f = HERE / "out" / "describe.json"
    if out_f.exists():
        raise SystemExit("out/describe.json exists; refusing to overwrite")
    rng = np.random.default_rng(SEED)
    per, skipped = {}, {}
    for f in sorted(SRC.glob("sub-*.npz")):
        sub = f.stem
        z = np.load(f)
        code, con, keep, t = z["code"], z["contrast"], z["keep"], z["times"]
        ans = answers(sub, code, con)
        g, c = np.isin(code, GAB), np.isin(code, CATCH)
        h, m, cr, fa = kt.counts(sub)
        if (int((g & (ans == 1)).sum()), int((g & (ans == 0)).sum()), int((c & (ans == 0)).sum())) != (h, m, cr):
            raise RuntimeError(f"{sub}: polarity/count assert failed")
        ch = list(z["ch"])
        if SITE not in ch:
            skipped[sub] = "no Pz"; continue
        w = (t >= WIN[0]) & (t < WIN[1])
        v = z["X"][:, ch.index(SITE), :][:, w].mean(1)
        H, M, C = keep & g & (ans == 1), keep & g & (ans == 0), keep & c & (ans == 0)
        n = dict(hit=int(H.sum()), miss=int(M.sum()), cr=int(C.sum()))
        if n["cr"] < MIN_CR or n["hit"] < MIN_HM or n["miss"] < MIN_HM:
            skipped[sub] = n; continue
        per[sub] = dict(n=n, hit=float(v[H].mean()), miss=float(v[M].mean()), cr=float(v[C].mean()))
        print(sub, n, flush=True)
    hc = np.array([p["hit"] - p["cr"] for p in per.values()])
    mc = np.array([p["miss"] - p["cr"] for p in per.values()])
    I = rng.integers(0, len(hc), (NBOOT, len(hc)))
    rb = mc[I].mean(1) / hc[I].mean(1)
    R = float(mc.mean() / hc.mean())
    res = dict(N=len(per), R=R, R_ci95=[float(v) for v in np.percentile(rb, [2.5, 97.5])],
               hit_minus_cr=ci(hc, rng), miss_minus_cr=ci(mc, rng), hit_minus_miss=ci(hc - mc, rng),
               median_n=dict((k, float(np.median([p["n"][k] for p in per.values()]))) for k in ("hit", "miss", "cr")),
               skipped=skipped, per_subject=per, note="DESCRIPTION ONLY: no call, no cut (coordinator ruling 2026-12-07).")
    out_f.parent.mkdir(exist_ok=True)
    json.dump(res, open(out_f, "w"), indent=1)
    print({k: v for k, v in res.items() if k not in ("per_subject", "skipped")})


if __name__ == "__main__":
    main()
