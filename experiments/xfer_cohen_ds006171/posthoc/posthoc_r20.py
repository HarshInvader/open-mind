"""Round 20 #1 POST-HOC appendix (exploratory, not preregistered; Cohen hold). Reuses run.py functions unchanged.
    python -I posthoc_r20.py <xfer dir>  -> <xfer dir>/out/posthoc_appendix.json
Checks (Fable 2026-11-27): present vs catch; FA vs CR; seen vs CR; RT-matched seen/unseen pairs; paired L-R;
ds006171 within-dataset LOSO ceiling (same features, same matched-pair test)."""
import sys, json
import numpy as np
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis as LDA
from sklearn.metrics import roc_auc_score

sys.path.insert(0, sys.argv[1]); import run as R
KM, VK, WIN = R.KM, R.VK, R.WIN
NM = 20
rng = np.random.default_rng(7)
mz = np.load(KM.MONT); cpos = mz["cohen_pos"][mz["covered"]]; groups = KM.sym_pairs(cpos); ALL = list(range(len(groups)))
D, excl = R.load_ds(groups, read_answers=True)
dec = R.cohen_decoders(groups, ALL)


def rt(sub, idx):
    rows = R.stim_rows(sub); out = np.full(len(idx), np.nan)
    for n, i in enumerate(idx):
        if i < 0: continue
        t0 = float(rows[i]["onset"])
        for r in rows[i + 1:]:
            k = int(r["trial_type"])
            if k in (11, 12, 21, 22, 31, 32): break
            if k in (124, 125): out[n] = float(r["onset"]) - t0; break
    return out


def auc(a, b):
    return float(roc_auc_score(np.r_[np.ones(len(a)), np.zeros(len(b))], np.r_[a, b]))


def match2(con_h, con_m, rt_h, rt_m, cal_rt):
    """Greedy 1:1 match: |ln c diff| < 0.01 (as VK.match uses on its input) and |RT diff| < cal_rt s, random order."""
    used, pr = set(), []
    for i in rng.permutation(len(con_h)):
        ok = [j for j in range(len(con_m)) if j not in used and abs(con_h[i] - con_m[j]) < 0.01 and abs(rt_h[i] - rt_m[j]) < cal_rt]
        if ok:
            j = min(ok, key=lambda j: abs(con_h[i] - con_m[j]) + abs(rt_h[i] - rt_m[j]) / 10); used.add(j); pr.append((i, j))
    return pr


subs = list(D)
per = {w: {k: [] for k in ("pres_vs_catch", "fa_vs_cr", "seen_vs_cr", "rt_matched", "rt_unmatched_same_subj", "hemi_diff",
                           "ceiling", "pairs_rt", "dRT_matched")} for w in WIN}
nfa = []
# within-ds006171 LOSO ceiling decoders (seen vs unseen, kept Gabor, z-scored per subject on kept Gabor)
def flat(dd, w):
    X = dd["X"][:, :, WIN[w]].reshape(len(dd["code"]), -1); m, sd = R.zs_fit(X[dd["gab"]]); return (X - m) / sd
for s in subs:
    dd = D[s]; r_t = rt(s, dd["idx"])
    g = dd["gab"] & np.isfinite(dd["con"]) & (dd["ans"] >= 0)
    fa = dd["cat"] & (dd["ans"] == 1); cr = dd["cat"] & (dd["ans"] == 0); seen = dd["gab"] & (dd["ans"] == 1)
    nfa.append(int(fa.sum()))
    # matchings: contrast only (as sealed) and contrast + RT (0.1 s)
    mc, mr = [], []
    for _ in range(NM):
        p1, p2 = {}, {}
        for hemi in ("L", "R"):
            hh = np.where(g & (dd["ans"] == 1) & (dd["side"] == hemi))[0]; mm = np.where(g & (dd["ans"] == 0) & (dd["side"] == hemi))[0]
            p1[hemi] = [(hh[i], mm[j]) for i, j in VK.match(dd["con"][hh], dd["con"][mm], rng)]
            ok_h, ok_m = hh[np.isfinite(r_t[hh])], mm[np.isfinite(r_t[mm])]
            p2[hemi] = [(ok_h[i], ok_m[j]) for i, j in match2(np.log(dd["con"][ok_h]), np.log(dd["con"][ok_m]), r_t[ok_h], r_t[ok_m], 0.1)]
        mc.append(p1); mr.append(p2)
    for w in WIN:
        sc = R.scores(dec, dd, ALL, w); P = per[w]
        P["pres_vs_catch"].append(auc(sc[dd["gab"]], sc[dd["cat"]]))
        P["fa_vs_cr"].append(auc(sc[fa], sc[cr]) if fa.sum() >= 5 and cr.sum() >= 5 else np.nan)
        P["seen_vs_cr"].append(auc(sc[seen], sc[cr]) if cr.sum() >= 5 else np.nan)
        prs = [p["L"] + p["R"] for p in mr]
        P["pairs_rt"].append(float(np.median([len(p) for p in prs])))
        P["rt_matched"].append(np.mean([R.auc_pairs(sc, p) for p in prs]) if np.median([len(p) for p in prs]) >= 20 else np.nan)
        P["dRT_matched"].append(float(np.mean([np.mean([r_t[i] - r_t[j] for i, j in p]) for p in prs if p])))
        P["rt_unmatched_same_subj"].append(np.mean([R.auc_pairs(sc, p["L"] + p["R"]) for p in mc]))
        hl = [R.auc_pairs(sc, p["L"]) for p in mc if len(p["L"]) > 5]; hr = [R.auc_pairs(sc, p["R"]) for p in mc if len(p["R"]) > 5]
        P["hemi_diff"].append(np.mean(hl) - np.mean(hr) if hl and hr else np.nan)
        # ceiling: LOSO within ds006171
        Xtr = np.vstack([flat(D[t], w)[D[t]["gab"] & (D[t]["ans"] >= 0)] for t in subs if t != s])
        ytr = np.concatenate([D[t]["ans"][D[t]["gab"] & (D[t]["ans"] >= 0)] for t in subs if t != s])
        cs = LDA(solver="lsqr", shrinkage="auto").fit(Xtr, ytr).decision_function(flat(dd, w))
        P["ceiling"].append(np.mean([R.auc_pairs(cs, p["L"] + p["R"]) for p in mc]))
    print(s, "done", flush=True)


def grp(x):
    x = np.asarray([v for v in x if np.isfinite(v)])
    I = rng.integers(0, len(x), (10000, len(x)))
    return dict(n=len(x), mean=float(x.mean()), ci95=np.percentile(x[I].mean(axis=1), [2.5, 97.5]).tolist())


out = dict(label="POST-HOC, exploratory, not preregistered (Cohen hold to 2026-12-08)", n=len(subs), excluded=excl,
           median_fa=float(np.median(nfa)), n_fa_ge5=int(sum(n >= 5 for n in nfa)), nmatch=NM)
for w in WIN:
    out[w] = {k: grp(v) for k, v in per[w].items()}
    d = np.array(per[w]["rt_matched"]) - np.array(per[w]["rt_unmatched_same_subj"])
    out[w]["rt_matched_minus_contrast_only"] = grp(d)
json.dump(out, open(R.HERE / "out" / "posthoc_appendix.json", "w"), indent=1)
for w in WIN:
    print(w, {k: (round(v["mean"], 3), [round(c, 3) for c in v["ci95"]], v["n"]) for k, v in out[w].items()})
print("median FA", out["median_fa"], "subjects with >=5 FA", out["n_fa_ge5"])
