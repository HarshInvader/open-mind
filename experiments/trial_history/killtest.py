"""Round 21 #2 kill test (label-free; DRAFT, not sealed). Design: DESIGN.md section 6.

    python -I killtest.py smoke    # 20 runs -> out/killtest_smoke.json
    python -I killtest.py [NRUN]   # full (default 2000 runs) -> out/killtest.json

No trial is ever paired with an answer, and no contrast step is used (its sign would encode one). Pseudo-reports are
drawn at each subject's real counts (hits, misses, correct rejections, false alarms: behaviour totals from
../ds006171_r/killtest.py `counts`). The whole pipeline of run.py then runs: design, OLS, precision-weighted group
statistics, calls. A positivity of A uV (group mean; subject amplitudes spread log-normally, SD 40%) is added to
every pseudo-seen Gabor trial's Pz 320-600 ms mean.

Label families
  IID     pseudo-reports placed at random.
  SHIFT   a streaky sequence at the same counts: a trial is pseudo-seen if W_AMP z(its own late Pz amplitude) +
          W_AR (an AR(1) state, rho 0.9) + noise is in the subject's top hit-rate share; the Gabor sequence is then
          circularly shifted by >= 50 Gabor trials against the EEG (catch reports by the same fraction). The
          sequence keeps EEG-like streaks but not its alignment.
  AMP     the same sequence NOT shifted and with NO planted positivity: the labels themselves follow the real late
          amplitude, so the real trial-to-trial carry-over in the EEG is tied to pseudo-history. Reported, not gating.
Worlds (each at A = 3.2 and 2.4 uV)
  NULL        IID, no modulation.                                        gate: directional calls <= 0.05
  SHIFT-NULL  SHIFT, no modulation.                                      gate: directional calls <= 0.05
  CARRY-NULL  IID, no modulation, and EVERY trial (seen or not) is CARRY uV lower after a pseudo-seen report: a
              general carry-over that is not a change of the positivity.  gate: directional calls <= 0.05
  MOD+ / MOD- IID; the positivity is A(1 +- 0.125) after a "not seen" report and A(1 -+ 0.125) after "seen": the two
              history cells differ by 25% of A (0.8 and 0.6 uV), the reading the round 21 power estimate used.
                                                                         gate: correct directional call >= 0.80
  MID+        the cells differ by 37.5% of A (1.2 and 0.9 uV). Reported.
  WIDE+       the literal "+-25%": cells at A(1 + 0.25) and A(1 - 0.25), a difference of 50% of A. Reported.
Gates fixed before the full run. Also recorded per world: how often the history effect on seen trials ALONE would be
significant (the measure this design rejected), to show what the carry-over does to it.
"""
import importlib.util, json, sys, time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import run as R

_sp = importlib.util.spec_from_file_location("r_kt", ROOT / "experiments" / "ds006171_r" / "killtest.py")
RK = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(RK)          # counts(): behaviour totals only

NRUN, SEED = 2000, 20261212
AMPS, MOD, CARRY, AMP_SD = (3.2, 2.4), 0.25, 0.6, 0.4
W_AMP, W_AR, RHO = 0.27, 0.45, 0.9
CALLS = ("MORE-AFTER-NO", "MORE-AFTER-SEEN", "FIXED", "INCONCLUSIVE")
#          name         family   mod   carry
WORLDS = (("NULL",       "IID",   0.0,  0.0), ("SHIFT-NULL", "SHIFT", 0.0, 0.0), ("CARRY-NULL", "IID", 0.0, CARRY),
          ("MOD+",       "IID",   MOD,  0.0), ("MOD-",       "IID",  -MOD, 0.0), ("MID+",       "IID", 1.5 * MOD, 0.0),
          ("WIDE+",      "IID",   2 * MOD, 0.0))


def place(d, score_g, score_c):
    """Reports at the real counts: the h highest-scoring Gabor trials are pseudo-seen, the m next are unseen, the
    rest have none; among catch trials the fa highest are false alarms, the cr next are correct rejections."""
    h, m, cr, fa = d["cnt"]
    rep = np.full(d["N"], -1)
    g = np.where(d["gab"])[0][np.argsort(-score_g)]; rep[g[:h]] = 1; rep[g[h:h + m]] = 0
    c = np.where(~d["gab"])[0][np.argsort(-score_c)]; rep[c[:fa]] = 1; rep[c[fa:fa + cr]] = 0
    return rep


def iid(d, rng):
    return place(d, rng.random(int(d["gab"].sum())), rng.random(int((~d["gab"]).sum())))


def streaky(d, rng):
    N = d["N"]
    ar = np.zeros(N); e = rng.standard_normal(N) * np.sqrt(1 - RHO ** 2); ar[0] = rng.standard_normal()
    for i in range(1, N):
        ar[i] = RHO * ar[i - 1] + e[i]
    sc = W_AMP * d["zy"] + W_AR * ar + np.sqrt(1 - W_AMP ** 2 - W_AR ** 2) * rng.standard_normal(N)
    # trials without a report are the lowest scores of a separate random draw, not of the streaky score
    h, m, cr, fa = d["cnt"]
    g = np.where(d["gab"])[0]
    rep = np.full(N, -1)
    has = rng.permutation(g)[:h + m]
    rep[has] = 0; rep[has[np.argsort(-sc[has])[:h]]] = 1
    c = rng.permutation(np.where(~d["gab"])[0]); rep[c[:fa]] = 1; rep[c[fa:fa + cr]] = 0
    return rep


def main(smoke, nrun):
    rng = np.random.default_rng(SEED)
    D = {}
    for s in R.subjects():
        d = R.load(s, read_answers=False)
        if "y" in d:
            d["cnt"] = tuple(int(v) for v in RK.counts(s))
            zy = np.where(d["use"], d["y"], np.nan); zy = (zy - np.nanmean(zy)) / np.nanstd(zy)
            d["zy"] = np.nan_to_num(zy)                  # unkept and catch trials: 0 (no amplitude information)
            D[s] = d
    print(f"{len(D)} subjects with >= {R.MIN_TRIALS} kept Gabor trials; mean hit rate "
          f"{np.mean([d['cnt'][0] / (d['cnt'][0] + d['cnt'][1]) for d in D.values()]):.3f}", flush=True)
    keys = [(w[0], a) for w in WORLDS for a in AMPS] + [("AMP-LINKED", 0.0)]
    calls = {k: [] for k in keys}; seen_alone = {k: [] for k in keys}
    eff = {k: dict(di=[], pos=[], se=[], ratio=[], n=[], d_unseen=[]) for k in keys}
    autoc, gapamp, t0 = [], [], time.time()
    for it in range(nrun):
        res = {k: [] for k in keys}
        for s, d in D.items():
            f = float(np.exp(AMP_SD * rng.standard_normal() - AMP_SD ** 2 / 2))     # subject amplitude factor, mean ~1
            lab = dict(IID=iid(d, rng))
            st = streaky(d, rng)
            lab["SHIFT"] = R.shift_reports(d, st, int(rng.integers(R.MIN_SHIFT, int(d["gab"].sum()) - R.MIN_SHIFT + 1)))
            g = st[d["gab"]]; g = g[g >= 0]
            autoc.append(np.corrcoef(g[:-1], g[1:])[0, 1])
            gapamp.append(d["y"][d["use"] & (st == 1)].mean() - d["y"][d["use"] & (st == 0)].mean())
            r = R.measure(d, st)                          # AMP-LINKED: nothing planted
            if r["ok"]:
                res[("AMP-LINKED", 0.0)].append(r)
            for fam in ("IID", "SHIFT"):
                rep = lab[fam]
                ok, j, _, _ = R.neighbours(d, rep, -1)
                seen = d["gab"] & (rep == 1)
                h = np.where(ok, 0.5 - rep[j], 0.0)       # +0.5 after "not seen", -0.5 after "seen", 0 without history
                for name, wf, mod, carry in WORLDS:
                    if wf != fam:
                        continue
                    for a in AMPS:
                        y = d["y"] + a * f * seen * (1 + mod * h) - carry * (h < 0)
                        r = R.measure(d, rep, y=y)
                        if r["ok"]:
                            res[(name, a)].append(r)
        for k in keys:
            c, stt = R.decide(res[k], rng)
            calls[k].append(c)
            L = res[k]
            sa = R.wgroup([r["d_seen"] for r in L], [r["se_seen"] for r in L], rng)
            seen_alone[k].append(R.sig(sa))
            eff[k]["di"].append(stt["di"]["mean"]); eff[k]["pos"].append(stt["pos"]["mean"]); eff[k]["se"].append(stt["di"]["se"])
            eff[k]["ratio"].append(stt["di"]["ratio"]); eff[k]["n"].append(len(L))
            w = 1 / np.array([r["se_unseen"] for r in L]) ** 2
            eff[k]["d_unseen"].append(float((w * np.array([r["d_unseen"] for r in L])).sum() / w.sum()))
        if smoke or (it + 1) % 25 == 0:
            print(it + 1, {f"{k[0]}@{k[1]}": calls[k].count("MORE-AFTER-NO") + calls[k].count("MORE-AFTER-SEEN") for k in keys},
                  f"{time.time() - t0:.0f}s", flush=True)
    rate = lambda L, c: L.count(c) / len(L)
    out = dict(nrun=nrun, n_subjects=len(D), mod=MOD, carry=CARRY, amp_sd=AMP_SD, seconds=time.time() - t0,
               streaky=dict(w_amp=W_AMP, w_ar=W_AR, rho=RHO, lag1_autocorr_of_reports=float(np.mean(autoc)),
                            amp_gap_uV=float(np.mean(gapamp))), worlds={})
    for k in keys:
        W = dict(**{c: rate(calls[k], c) for c in CALLS}, n_subjects_min=int(min(eff[k]["n"])),
                 mean_di=float(np.mean(eff[k]["di"])), sd_di_over_runs=float(np.std(eff[k]["di"], ddof=1)),
                 mean_bootstrap_se=float(np.mean(eff[k]["se"])), mean_positivity=float(np.mean(eff[k]["pos"])),
                 mean_ratio=float(np.mean(eff[k]["ratio"])), mean_d_unseen=float(np.mean(eff[k]["d_unseen"])),
                 seen_trials_alone_significant=float(np.mean(seen_alone[k])))
        W["directional"] = W["MORE-AFTER-NO"] + W["MORE-AFTER-SEEN"]
        out["worlds"][f"{k[0]}@{k[1]}"] = W
        print(f"{k[0]}@{k[1]}", {a: (round(b, 3) if isinstance(b, float) else b) for a, b in W.items()}, flush=True)
    W = out["worlds"]
    out["gates"] = dict(
        false_calls={f"{n}@{a}": W[f"{n}@{a}"]["directional"] for n in ("NULL", "SHIFT-NULL", "CARRY-NULL") for a in AMPS},
        detection={f"{n}@{a}": W[f"{n}@{a}"]["MORE-AFTER-NO" if n == "MOD+" else "MORE-AFTER-SEEN"] for n in ("MOD+", "MOD-") for a in AMPS})
    out["reported"] = dict(wide_detection={f"{n}@{a}": W[f"{n}@{a}"]["MORE-AFTER-NO"] for n in ("MID+", "WIDE+") for a in AMPS},
                           amp_linked_directional=W["AMP-LINKED@0.0"]["directional"],
                           null_called_fixed={f"NULL@{a}": W[f"NULL@{a}"]["FIXED"] for a in AMPS},
                           mod_called_fixed={f"{n}@{a}": W[f"{n}@{a}"]["FIXED"] for n in ("MOD+", "MOD-") for a in AMPS})
    out["PASS_by_amplitude"] = {str(a): bool(all(W[f"{n}@{a}"]["directional"] <= 0.05 for n in ("NULL", "SHIFT-NULL", "CARRY-NULL"))
                                             and all(v >= 0.80 for k, v in out["gates"]["detection"].items() if k.endswith(f"@{a}")))
                                for a in AMPS}
    out["PASS"] = bool(all(out["PASS_by_amplitude"].values()))
    print("KILLTEST", "PASS" if out["PASS"] else "FAIL", out["PASS_by_amplitude"], out["gates"], out["reported"])
    (HERE / "out").mkdir(exist_ok=True)
    json.dump(out, open(HERE / "out" / ("killtest_smoke.json" if smoke else "killtest.json"), "w"), indent=1)


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a == ["smoke"], 20 if a == ["smoke"] else (int(a[0]) if a else NRUN))
