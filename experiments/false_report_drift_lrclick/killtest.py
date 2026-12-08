"""Round 26 #2 kill test (label-free; DRAFT, not sealed). Design: DESIGN.md section 6.

    .venv/bin/python -I experiments/false_report_drift_lrclick/killtest.py smoke   # 20 studies: does the code run -> out/killtest_smoke.json
    .venv/bin/python -I experiments/false_report_drift_lrclick/killtest.py         # full, 1000 studies, ONCE -> out/killtest.json

No real no-sound answer is ever placed on its trial: run.read(labels=False) returns `heard` on the stimulus trials,
the positions of the no-sound trials and the TOTAL number of false reports. The real C is never computed, nor any
link between a real no-sound answer and the heard rate of its set. Every study runs run.py's measure (C) in both
set-rate variants, the 95% t-interval over the subjects and the call.

Worlds (1000 studies each):
  NULL        the spec's shuffle. Real ratings on stimuli. Each subject's real number of false reports is dealt at
              random over the 80 no-sound trials. C is linear in them, so the mean over deals is exactly 0 whatever
              the real pairing is. Truth 0.
  SENS        synthetic. A set state moves `heard` on stimuli; false reports stay flat. Truth 0.
  CRITERION   synthetic. The same state is a criterion shift: it moves false reports too. Truth = the bound.
  HALF        reported, gates nothing: no-sound trials get half of the shift.
  CARRY       rival e. No state; each rating moves the next trial's cut. Sized so that ALL of the real lag-1
              correlation of `heard` is carry-over (an upper limit). It decides the set-rate variant (below).
  CARRY_HALF  reported, gates nothing: half of that size.
Synthetic worlds are fitted to per-subject TOTALS (run.fit), use each subject's real trial order, and redraw the
subjects with replacement inside each dataset, so the spread of the group mean holds the between-subject variation.

The variant rule (spec, rival e; fixed before the run): if CARRY is called FALSE-REPORTS-FOLLOW (alone or joint) in
<= 0.07 of studies with the PLAIN set rate, PLAIN is the measure. Otherwise the measure is NO-NEIGHBOUR (the no-sound
trial's two neighbours are left out of its set rate). The gates are judged on the chosen variant only.
Gates (the spec's; fixed before the run). Detection gates count the label alone; false-call gates count alone or joint:
  G1  NULL called BELOW-CRITERION-SIZE >= 0.80          G2  SENS called BELOW-CRITERION-SIZE >= 0.80
  G3  CRITERION called FALSE-REPORTS-FOLLOW >= 0.80
  G4  NULL, G5 SENS: FALSE-REPORTS-FOLLOW (alone or joint) <= 0.07
  G6  CRITERION: BELOW-CRITERION-SIZE (alone or joint) <= 0.07
"""
import json, sys, time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as R

NRUN, NSMOKE, SEED = 1000, 20, 20261312
WORLDS = ("NULL", "SENS", "CRITERION", "HALF", "CARRY", "CARRY_HALF")
F, B, J, I = R.CALLS


def main(nrun, name):
    t0 = time.time()
    rng = np.random.default_rng(SEED)
    D = R.read(labels=False)
    if "fa" in D:
        raise RuntimeError("the kill test must not load the no-sound answers by trial")
    if R.BOUND is None:
        raise RuntimeError("the bound is not fixed")
    P = R.fit(D)
    A = {v: R.gate_arithmetic(D, P, R.BOUND, v) for v in R.VARIANTS}
    if not all(a["detection_gates_ok"] for a in A.values()):
        raise RuntimeError("a >= 0.80 gate is under 0.90 by arithmetic: stop and report, no simulation")
    strata = [np.flatnonzero(D["ds"] == ds) for ds in R.datasets()]
    allsub = np.arange(len(D["fp"]))
    T = {v: {w: dict(calls=dict.fromkeys(R.CALLS, 0), x=[], half=[]) for w in WORLDS} for v in R.VARIANTS}
    diag = {w: dict(nfa=[], setvar=[], lag1=[]) for w in WORLDS}
    for _ in range(nrun):
        for w in WORLDS:
            if w == "NULL":
                idx, hc, fa = allsub, D["hc"], R.deal(D["K"], rng)
            else:
                idx = np.concatenate([rng.choice(s, len(s), replace=True) for s in strata])
                hc, fa = R.synth(D, P, w, idx, rng)
            isclick, ci = D["isclick"][idx], D["ci"][idx]
            for v in R.VARIANTS:
                call, st = R.decide(R.measure(hc, isclick, ci, fa, v))
                t = T[v][w]
                t["calls"][call] += 1; t["x"].append(st["mean"]); t["half"].append((st["hi"] - st["lo"]) / 2)
            d = diag[w]
            d["nfa"].append(int(fa.sum())); d["setvar"].append(float((hc.reshape(len(idx), R.NSET, R.PER_SET).sum(2) / R.NSTIM).var(1, ddof=1).mean()))
            d["lag1"].append(float(R.lag1(dict(hc=hc, isclick=isclick)).mean()))
    out = dict(studies=nrun, seed=SEED, bound=R.BOUND, subjects=int(len(D["fp"])), datasets={ds: int((D["ds"] == ds).sum()) for ds in R.datasets()},
               carry_h={ds: float(P["carry"]["CARRY"]["h"][D["ds"] == ds][0]) for ds in R.datasets()},
               real_lag1={ds: float(P["lag1"][D["ds"] == ds].mean()) for ds in R.datasets()}, arithmetic=A, variants={})
    for v in R.VARIANTS:
        out["variants"][v] = {}
        for w in WORLDS:
            t, d = T[v][w], diag[w]
            o = {c: t["calls"][c] / nrun for c in R.CALLS}
            o.update(mean_C=float(np.mean(t["x"])), sd_of_group_mean=float(np.std(t["x"])), median_half_width=float(np.median(t["half"])),
                     mean_false_reports=float(np.mean(d["nfa"])), mean_set_variance=float(np.mean(d["setvar"])), mean_lag1=float(np.mean(d["lag1"])))
            out["variants"][v][w] = o
            print(f"{v:12s} {w:10s} FOLLOW {o[F]:.3f} BELOW {o[B]:.3f} JOINT {o[J]:.3f} INCONCL {o[I]:.3f} | C mean {o['mean_C']:+.5f} sd {o['sd_of_group_mean']:.5f} "
                  f"half-width {o['median_half_width']:.5f} | false reports {o['mean_false_reports']:.0f} set var {o['mean_set_variance']:.4f} lag-1 {o['mean_lag1']:.3f}", flush=True)
    carry_plain = out["variants"]["PLAIN"]["CARRY"][F] + out["variants"]["PLAIN"]["CARRY"][J]
    variant = "PLAIN" if carry_plain <= 0.07 else "NO-NEIGHBOUR"
    W = out["variants"][variant]
    g = {"G1 NULL BELOW >= 0.80": W["NULL"][B] >= 0.80,
         "G2 SENS BELOW >= 0.80": W["SENS"][B] >= 0.80,
         "G3 CRITERION FOLLOW >= 0.80": W["CRITERION"][F] >= 0.80,
         "G4 NULL FOLLOW (alone or joint) <= 0.07": W["NULL"][F] + W["NULL"][J] <= 0.07,
         "G5 SENS FOLLOW (alone or joint) <= 0.07": W["SENS"][F] + W["SENS"][J] <= 0.07,
         "G6 CRITERION BELOW (alone or joint) <= 0.07": W["CRITERION"][B] + W["CRITERION"][J] <= 0.07}
    full = nrun == NRUN
    out["carry_rule"] = dict(CARRY_follow_alone_or_joint_PLAIN=carry_plain, chosen=variant if full else None,
                             CARRY_follow_alone_or_joint_chosen=W["CARRY"][F] + W["CARRY"][J],
                             CARRY_HALF_follow_alone_or_joint_chosen=W["CARRY_HALF"][F] + W["CARRY_HALF"][J])
    out["variant"] = variant if full else None
    out["gates"] = {k: bool(x) for k, x in g.items()}
    out["PASS"] = bool(all(g.values())) if full else None
    out["seconds"] = time.time() - t0
    (HERE / "out").mkdir(exist_ok=True)
    json.dump(out, open(HERE / "out" / name, "x" if full else "w"), indent=1)
    print(f"bound {R.BOUND}; subjects {out['subjects']} {out['datasets']}; carry-over h {out['carry_h']} (real lag-1 {out['real_lag1']})")
    print(f"carry-over rule: CARRY called FOLLOW (alone or joint) with PLAIN in {carry_plain:.3f} -> measure uses the {variant} set rate" + ("" if full else " (smoke: not binding)"))
    print(f"   with {variant}: CARRY {out['carry_rule']['CARRY_follow_alone_or_joint_chosen']:.3f}, CARRY_HALF {out['carry_rule']['CARRY_HALF_follow_alone_or_joint_chosen']:.3f} (rival e; listed in the label text)")
    print("gates (on the chosen variant):", out["gates"])
    print("KILL TEST:", {True: "PASS", False: "FAIL", None: "smoke (no verdict)"}[out["PASS"]], f"{out['seconds']:.0f} s")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "smoke":
        main(NSMOKE, "killtest_smoke.json")
    elif len(sys.argv) > 1:
        raise SystemExit("usage: killtest.py [smoke]")
    else:
        if (HERE / "out" / "killtest.json").exists():
            raise RuntimeError("out/killtest.json exists: the full kill test runs once")
        main(NRUN, "killtest.json")
