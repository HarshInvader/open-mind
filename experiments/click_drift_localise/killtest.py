"""Round 26 #1 kill test (label-free; DRAFT, not sealed). Design: DESIGN.md section 6.

    .venv/bin/python -I experiments/click_drift_localise/killtest.py smoke   # 20 studies: does the code run -> out/killtest_smoke.json
    .venv/bin/python -I experiments/click_drift_localise/killtest.py         # full, 1000 studies, ONCE -> out/killtest.json

No real identification answer is ever placed on its trial: run.read(labels=False) returns the heard matrix and the
answers' TOTALS only. The real rho+ is never computed, nor any link between a real answer and a rating on another
trial. Every study runs run.py's measure (rho+), the 95% t-interval over the subjects and the call.

Worlds (1000 studies each):
  SHUFFLE    the spec's shuffle. Real ratings. Each subject's real number of correct answers is dealt at random over
             the 720 stimulus trials. rho+ is linear in `correct`, so the mean over deals is exactly 0 whatever the
             real pairing is; the spread depends on the ratings and the totals only. Truth 0.
  CRIT       synthetic. A set state moves the criterion only: `heard` drifts, accuracy does not. Truth -0.0005 (the
             centring term, DESIGN.md section 5).
  CRIT+HYST  CRIT plus carry-over: each rating moves the next stimulus trial's cut by 0.3 z. Truth near 0 for rho+.
  SENS       synthetic. The same heard-rate drift is a drift of d'; the identification d' moves in proportion.
             Truth = the bound.
  HALF       reported, gates nothing: half of the state is sensitivity.
Synthetic worlds are fitted to per-subject TOTALS (run.fit) and each synthetic study redraws its subjects with
replacement inside each dataset, so the spread of the group mean holds the between-subject variation.
Gates (the spec's; fixed before the run). Detection gates count the label alone; false-call gates count alone or joint:
  G1  SHUFFLE called BELOW-SENSITIVITY-SIZE >= 0.80        G2  CRIT called BELOW-SENSITIVITY-SIZE >= 0.80
  G3  SENS called ACCURACY-FOLLOWS >= 0.80
  G4  SHUFFLE, G5 CRIT, G6 CRIT+HYST: ACCURACY-FOLLOWS (alone or joint) <= 0.07
  G7  SENS: BELOW-SENSITIVITY-SIZE (alone or joint) <= 0.07
"""
import json, sys, time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as R

NRUN, NSMOKE, SEED = 1000, 20, 20261302
WORLDS = {"SHUFFLE": None, "CRIT": (0.0, 0.0), "CRIT+HYST": (0.0, R.HYST), "SENS": (1.0, 0.0), "HALF": (0.5, 0.0)}
F, B, J, I = R.CALLS


def main(nrun, name):
    t0 = time.time()
    rng = np.random.default_rng(SEED)
    D = R.read(labels=False)
    if "cr" in D:
        raise RuntimeError("the kill test must not load `correct` by trial")
    if R.BOUND is None:
        raise RuntimeError("the bound is not fixed")
    P = R.fit(D)
    A = R.gate_arithmetic(D, P, R.BOUND)
    if not A["detection_gates_ok"]:
        raise RuntimeError("a >= 0.80 gate is under 0.90 by arithmetic: stop and report, no simulation")
    strata = [np.flatnonzero(D["ds"] == ds) for ds in R.datasets()]
    T = {w: dict(calls=dict.fromkeys(R.CALLS, 0), x=[], half=[], minus=[], setvar=[], heard=[], acc=[]) for w in WORLDS}
    for _ in range(nrun):
        for w, spec in WORLDS.items():
            if spec is None:
                hd, cr = R.shuffle(D, rng)
            else:
                idx = np.concatenate([rng.choice(s, len(s), replace=True) for s in strata])
                hd, cr = R.synth(R.take(P, idx), spec[0], spec[1], rng)
            plus, minus = R.rho_pairs(hd, cr)
            call, st = R.decide(plus)
            t = T[w]
            t["calls"][call] += 1; t["x"].append(st["mean"]); t["half"].append((st["hi"] - st["lo"]) / 2)
            t["minus"].append(float(minus.mean())); t["setvar"].append(float(hd.mean(2).var(1, ddof=1).mean()))
            t["heard"].append(float(hd.mean())); t["acc"].append(float(cr.mean()))
    out = dict(studies=nrun, seed=SEED, bound=R.BOUND, subjects=int(len(D["fp"])), datasets={ds: int((D["ds"] == ds).sum()) for ds in R.datasets()},
               hysteresis_z=R.HYST, arithmetic=A, worlds={})
    for w in WORLDS:
        t = T[w]
        o = {c: t["calls"][c] / nrun for c in R.CALLS}
        o.update(mean_rho_plus=float(np.mean(t["x"])), sd_of_group_mean=float(np.std(t["x"])), median_half_width=float(np.median(t["half"])),
                 mean_rho_minus=float(np.mean(t["minus"])), mean_set_variance=float(np.mean(t["setvar"])),
                 mean_heard=float(np.mean(t["heard"])), mean_correct=float(np.mean(t["acc"])))
        out["worlds"][w] = o
        print(f"{w:10s} FOLLOWS {o[F]:.3f} BELOW {o[B]:.3f} JOINT {o[J]:.3f} INCONCL {o[I]:.3f} | rho+ mean {o['mean_rho_plus']:+.5f} sd {o['sd_of_group_mean']:.5f} "
              f"half-width {o['median_half_width']:.5f} | rho- {o['mean_rho_minus']:+.5f} set var {o['mean_set_variance']:.4f} heard {o['mean_heard']:.3f} correct {o['mean_correct']:.3f}", flush=True)
    W = out["worlds"]
    g = {"G1 SHUFFLE BELOW >= 0.80": W["SHUFFLE"][B] >= 0.80,
         "G2 CRIT BELOW >= 0.80": W["CRIT"][B] >= 0.80,
         "G3 SENS FOLLOWS >= 0.80": W["SENS"][F] >= 0.80,
         "G4 SHUFFLE FOLLOWS (alone or joint) <= 0.07": W["SHUFFLE"][F] + W["SHUFFLE"][J] <= 0.07,
         "G5 CRIT FOLLOWS (alone or joint) <= 0.07": W["CRIT"][F] + W["CRIT"][J] <= 0.07,
         "G6 CRIT+HYST FOLLOWS (alone or joint) <= 0.07": W["CRIT+HYST"][F] + W["CRIT+HYST"][J] <= 0.07,
         "G7 SENS BELOW (alone or joint) <= 0.07": W["SENS"][B] + W["SENS"][J] <= 0.07}
    out["gates"] = {k: bool(v) for k, v in g.items()}
    out["PASS"] = bool(all(g.values())) if nrun == NRUN else None
    out["seconds"] = time.time() - t0
    (HERE / "out").mkdir(exist_ok=True)
    json.dump(out, open(HERE / "out" / name, "x" if nrun == NRUN else "w"), indent=1)
    print(f"bound {R.BOUND}; subjects {out['subjects']} {out['datasets']}; exact shuffle SE {A['shuffle']['se']:.5f}")
    print("gates:", out["gates"])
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
