"""Round 24 #2 kill test (label-free). Design: DESIGN.md section 6.

    python -I killtest.py            # 1,000 studies per world -> out/killtest.json (refuses to overwrite one)
    python -I killtest.py smoke      # 30 studies per world, another seed -> out/killtest_smoke.json (plumbing and SEs;
                                     # never a verdict)

No rating is paired with a decoder output. The only behaviour read is each subject's totals (trials and trials rated
>= 3 at each of the three levels; run.behaviour() loads no decoder output). The estimator, the group intervals and the
call rule are run.py's, unchanged.

Pseudo-ratings (run.pseudo_draw; the same draws in every world): a slow latent state, one value per block (smoothed
noise over the block sequence, kernel SD 3 blocks, standardised); score = 2.5 x state + logistic noise; at each level
the top trials, at the subject's real heard count, are pseudo-heard. So pseudo-heard trials come from "alert" blocks.

Plant (run.pseudo_study), in each subject's no-sound SD unit, as the scaled -5 dB minus no-sound wave:
  p on pseudo-heard trials (trial-specific part) + a x state on every target-level trial (drift part).
Then D_w = p exactly in expectation (the state is constant inside a level x block cell) and D_all = p + a x k, where
k is the label-and-state slope (run.state_slope; no decoder output). k is measured first, on 400 draws with another
seed, and each world's (p, a) is fixed from it before any study is simulated:

  NULL          p 0     a 0                    reported, not gated: heard = unheard everywhere
  TRIAL         p 1.1   a 0                    within-block effect; D_all = D_w = 1.1
  DRIFT         p 0     a 1.1 / k              pure between-block drift; D_all = 1.1, D_w = 0
  BOUND-0.37    p 0.37  a (1.1 - 0.37) / k     D_w on the lower bound, D_all = 1.1
  BOUND-0.73    p 0.73  a (1.1 - 0.73) / k     D_w on the upper bound, D_all = 1.1
The bound worlds carry a drift part so that D_all stays at 1.1: with p alone the NO-CONTRAST rule would answer for
them and the two false-call gates would test nothing.

The four gates, and only these:
  G1 TRIAL-SPECIFIC >= 0.80 in TRIAL          G2 SESSION-DRIFT >= 0.80 in DRIFT
  G3 TRIAL-SPECIFIC <= 0.07 in BOUND-0.37     G4 SESSION-DRIFT <= 0.07 in BOUND-0.73
"""
import importlib.util, json, sys, time
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("session_drift_audit_run", HERE / "run.py")
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)

WORLDS = ("NULL", "TRIAL", "DRIFT", "BOUND-0.37", "BOUND-0.73")
GATES = (("G1", "TRIAL", "TRIAL-SPECIFIC", ">=", 0.80), ("G2", "DRIFT", "SESSION-DRIFT", ">=", 0.80),
         ("G3", "BOUND-0.37", "TRIAL-SPECIFIC", "<=", 0.07), ("G4", "BOUND-0.73", "SESSION-DRIFT", "<=", 0.07))
CALLS = ("TRIAL-SPECIFIC", "SESSION-DRIFT", "INCONCLUSIVE", "NO-CONTRAST", "INVALID")
NCAL = 400
SEED = 20261225


def plants(k):
    return {"NULL": (0.0, 0.0), "TRIAL": (R.SIZE, 0.0), "DRIFT": (0.0, R.SIZE / k),
            "BOUND-0.37": (R.LO_BOUND, (R.SIZE - R.LO_BOUND) / k), "BOUND-0.73": (R.HI_BOUND, (R.SIZE - R.HI_BOUND) / k)}


def main(nrun, name, seed):
    f = R.OUT / name
    if f.exists():
        raise RuntimeError(f"{f.name} exists: refusing to overwrite")
    C, Y = R.behaviour(), R.load_outputs()
    subs = R.eligible(C)
    if len(subs) < R.FLOOR:
        raise RuntimeError("fewer eligible subjects than the floor")
    R.check_polarity(C, subs)
    for s in subs:
        if Y[s]["wave_late"] <= 0:
            raise RuntimeError(f"{s}: the -5 dB minus no-sound wave is not positive in the late window")
    t0 = time.time()
    rng = np.random.default_rng([seed, 0])
    ks = [R.state_slope({s: R.pseudo_draw(rng, C[s], Y[s]) for s in subs}, Y, subs) for _ in range(NCAL)]
    k = float(np.mean(ks))
    if not k > 0.5:
        raise RuntimeError(f"state slope {k:.3f}: the drift world is not buildable at a sane amplitude")
    P = plants(k)
    print(f"state slope k {k:.3f} (SD over draws {np.std(ks, ddof=1):.3f}); plants (p, a): "
          + ", ".join(f"{w} ({P[w][0]:.2f}, {P[w][1]:.3f})" for w in WORLDS), flush=True)
    rec = {w: dict(call=[], D_w=[], se_w=[], D_all=[], se_all=[], gap=[], se_gap=[], gap_above_0=[], kept=[]) for w in WORLDS}
    rng = np.random.default_rng([seed, 1])
    for it in range(nrun):
        draws = {s: R.pseudo_draw(rng, C[s], Y[s]) for s in subs}
        for w in WORLDS:
            S, per = R.pseudo_study(draws, Y, subs, *P[w])
            r = rec[w]
            r["call"].append(R.call(S)); r["D_w"].append(S["D_w"]["mean"]); r["se_w"].append(S["D_w"]["se"])
            r["D_all"].append(S["D_all"]["mean"]); r["se_all"].append(S["D_all"]["se"])
            r["gap"].append(S["gap"]["mean"]); r["se_gap"].append(S["gap"]["se"]); r["gap_above_0"].append(S["gap"]["lo"] > 0)
            r["kept"].append(sum(p["w_w"] for p in per) / sum(p["w_all"] for p in per))
        if (it + 1) % 100 == 0:
            print(it + 1, {w: (rec[w]["call"].count("TRIAL-SPECIFIC"), rec[w]["call"].count("SESSION-DRIFT")) for w in WORLDS},
                  f"{time.time() - t0:.0f} s", flush=True)
    out = dict(n_studies=nrun, seed=seed, eligible=subs, behaviour_counts=C, sha={c: R.sha(R.ROOT / c) for c in R.CODE},
               state_slope=k, state_slope_sd=float(np.std(ks, ddof=1)), sigma_blocks=R.SIGMA_BLOCKS, b_state=R.B_STATE,
               bounds=[R.LO_BOUND, R.HI_BOUND], plants={w: dict(p=P[w][0], a=P[w][1]) for w in WORLDS}, worlds={})
    for w in WORLDS:
        r = rec[w]
        out["worlds"][w] = dict(
            rates={c: r["call"].count(c) / nrun for c in CALLS},
            mean_D_w=float(np.mean(r["D_w"])), sd_D_w=float(np.std(r["D_w"], ddof=1)), mean_se_D_w=float(np.mean(r["se_w"])),
            mean_D_all=float(np.mean(r["D_all"])), sd_D_all=float(np.std(r["D_all"], ddof=1)), mean_se_D_all=float(np.mean(r["se_all"])),
            mean_gap=float(np.mean(r["gap"])), sd_gap=float(np.std(r["gap"], ddof=1)), mean_se_gap=float(np.mean(r["se_gap"])),
            gap_interval_above_0=float(np.mean(r["gap_above_0"])), information_kept=float(np.mean(r["kept"])))
        o = out["worlds"][w]
        print(f"{w}: D_w {o['mean_D_w']:+.3f} (SD {o['sd_D_w']:.3f}, SE {o['mean_se_D_w']:.3f}) D_all {o['mean_D_all']:+.3f} "
              f"(SD {o['sd_D_all']:.3f}, SE {o['mean_se_D_all']:.3f}) gap {o['mean_gap']:+.3f} (SE {o['mean_se_gap']:.3f}, above 0 "
              f"{o['gap_interval_above_0']:.3f}) {o['rates']}", flush=True)
    out["gates"] = {}
    for g, w, c, op, thr in GATES:
        v = out["worlds"][w]["rates"][c]
        ok = v >= thr if op == ">=" else v <= thr
        out["gates"][g] = dict(world=w, call=c, rule=f"{op} {thr}", rate=v, PASS=bool(ok))
        print(f"{g}: {c} in {w}: {v:.3f} ({op} {thr}) -> {'PASS' if ok else 'FAIL'}", flush=True)
    out["PASS"] = bool(all(g["PASS"] for g in out["gates"].values())) and nrun >= 1000
    print("KILL TEST", "PASS" if out["PASS"] else ("FAIL" if nrun >= 1000 else "smoke run: no verdict"), f"[{time.time() - t0:.0f} s]", flush=True)
    R.OUT.mkdir(exist_ok=True)
    f.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "smoke":
        main(30, "killtest_smoke.json", SEED + 7)
    elif len(sys.argv) == 1:
        main(1000, "killtest.json", SEED)
    else:
        raise SystemExit(__doc__)
