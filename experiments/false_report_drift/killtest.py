"""Round 25 #2 kill test (label-free; DRAFT, not sealed). Design: DESIGN.md section 6.

    .venv/bin/python -I experiments/false_report_drift/killtest.py smoke   # 20 studies: timing only -> out/killtest_smoke.json
    .venv/bin/python -I experiments/false_report_drift/killtest.py         # full, 1000 studies, ONCE -> out/killtest.json

No real no-tone answer is ever paired with its block: run.read(fa_by_block=False) sums no-tone answers over the three
blocks of an instruction only. The real C is never computed, nor any link between real false reports and the real
heard rate of a block. Every study runs run.py's measure (C), the 95% t-interval over the 52 subjects and the call.

Worlds (1000 studies each):
  NULL       the spec's null. Real heard rates per block. Each subject's real false reports are dealt at random over
             the 30 no-tone trials of their instruction (10 per block). Truth: C = 0.
  CRITERION  the spec's criterion world. All answers synthetic, equal-variance detection, one criterion per block:
             c_b = c + d_b, d_b ~ N(0, sigma). Heard ~ Binomial(80, Phi(zH + d_b)), false reports ~ Binomial(10,
             Phi(zF + d_b)); zH, zF set per subject and instruction so that the expected rates are the real totals
             (a subject with no false reports has none). One sigma for all, solved (no simulation) so that the
             expected heard-rate drift equals the real one (run.py check: 0.0406 in all, 0.0296 above binomial; the
             spec's 0.029).
  SENS       reported, gates nothing: the CRITERION world's heard answers, false reports ~ Binomial(10, F) with no
             block term (rival b with synthetic answers). Truth: C = 0.
Gates (the spec's four; fixed before the run):
  G1  NULL called BELOW-CRITERION-SIZE >= 0.80
  G2  CRITERION called FALSE-REPORTS-FOLLOW >= 0.80
  G3  NULL called FALSE-REPORTS-FOLLOW <= 0.07
  G4  CRITERION called BELOW-CRITERION-SIZE <= 0.07
"""
import json, sys, time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as R

NRUN, NSMOKE, SEED = 1000, 20, 20261228
WORLDS = ("NULL", "CRITERION", "SENS")
CALLS = ("FALSE-REPORTS-FOLLOW", "BELOW-CRITERION-SIZE", "INCONCLUSIVE")


def main(nrun, name):
    t0 = time.time()
    rng = np.random.default_rng(SEED)
    D = R.read(fa_by_block=False)
    if "fa" in D:
        raise RuntimeError("the kill test must not load false reports by block")
    h, K = D["h"], D["K"]
    real_drift = float(R.drift(h).mean())
    sigma = R.calibrate(D, real_drift)
    _, _, zH, zF = R.criterion_rates(D, sigma)
    F = K / 30.0
    edr, eC, etrue = R.criterion_expect(D, sigma)
    T = {w: dict(calls=dict.fromkeys(CALLS, 0), C=[], half=[], drift=[], nfa=[]) for w in WORLDS}
    for _ in range(nrun):
        d = rng.normal(0.0, sigma, h.shape)
        hs = rng.binomial(R.N_THR, R.stats.norm.cdf(zH[..., None] + d)) / R.N_THR
        sims = {"NULL": (h, R.deal(K, rng)),
                "CRITERION": (hs, rng.binomial(R.N_NOTONE, R.stats.norm.cdf(zF[..., None] + d))),
                "SENS": (hs, rng.binomial(R.N_NOTONE, np.broadcast_to(F[..., None], h.shape)))}
        for w, (hh, fa) in sims.items():
            call, st = R.decide(R.measure(hh, fa))
            t = T[w]
            t["calls"][call] += 1; t["C"].append(st["mean"]); t["half"].append((st["hi"] - st["lo"]) / 2)
            t["drift"].append(float(R.drift(hh).mean())); t["nfa"].append(int(fa.sum()))
    out = dict(studies=nrun, seed=SEED, bound=R.BOUND, subjects=int(len(D["subj"])), real_heard_rate_drift=real_drift,
               sigma_criterion=sigma, criterion_world_expected=dict(drift=float(edr.mean()), drift_from_criterion=float(etrue.mean()), C=float(eC.mean())),
               null_se_exact=R.null_se(h, K)[0], worlds={})
    for w in WORLDS:
        t = T[w]
        o = {c: t["calls"][c] / nrun for c in CALLS}
        o.update(mean_C=float(np.mean(t["C"])), sd_C=float(np.std(t["C"])), median_half_width=float(np.median(t["half"])),
                 mean_drift=float(np.mean(t["drift"])), mean_false_reports=float(np.mean(t["nfa"])))
        out["worlds"][w] = o
        print(f"{w:10s} FOLLOW {o['FALSE-REPORTS-FOLLOW']:.3f} BELOW {o['BELOW-CRITERION-SIZE']:.3f} INCONCL {o['INCONCLUSIVE']:.3f} | "
              f"C mean {o['mean_C']:+.5f} sd {o['sd_C']:.5f} half-width {o['median_half_width']:.5f} | drift {o['mean_drift']:.4f} false reports {o['mean_false_reports']:.0f}", flush=True)
    W = out["worlds"]
    g = {"G1 NULL BELOW >= 0.80": W["NULL"]["BELOW-CRITERION-SIZE"] >= 0.80,
         "G2 CRITERION FOLLOW >= 0.80": W["CRITERION"]["FALSE-REPORTS-FOLLOW"] >= 0.80,
         "G3 NULL FOLLOW <= 0.07": W["NULL"]["FALSE-REPORTS-FOLLOW"] <= 0.07,
         "G4 CRITERION BELOW <= 0.07": W["CRITERION"]["BELOW-CRITERION-SIZE"] <= 0.07}
    out["gates"] = {k: bool(v) for k, v in g.items()}
    out["PASS"] = bool(all(g.values())) if nrun == NRUN else None
    out["seconds"] = time.time() - t0
    (HERE / "out").mkdir(exist_ok=True)
    json.dump(out, open(HERE / "out" / name, "x" if nrun == NRUN else "w"), indent=1)
    print(f"sigma {sigma:.4f}; real drift {real_drift:.4f}; criterion world expected C {eC.mean():.5f}; exact null SE {out['null_se_exact']:.5f}")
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
