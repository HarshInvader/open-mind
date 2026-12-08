"""Round 25 #3 kill test (label-free; DRAFT, not sealed). Design: DESIGN.md section 6.

    nice -n 20 .venv/bin/python -I experiments/aan4_state_audit/killtest.py smoke   # 20 studies: timing only -> out/killtest_smoke.json
    nice -n 20 .venv/bin/python -I experiments/aan4_state_audit/killtest.py         # full, 1000 studies, ONCE -> out/killtest.json

No real answer is ever paired with its EEG trial. In every study each subject's own answer sequence over the 480
threshold tones is circularly shifted by k trials against the EEG, k drawn afresh from 50..430 (run.shifted refuses
any k closer than 50 to the real pairing). The real D_all, D_w and G are never computed. Every study runs run.py's
measure, 95% t-interval over subjects and call, unchanged.

What is planted (added to the real single-trial amplitudes; both worlds use the same shifts):
  WAVE     the group clearly-audible-minus-no-tone wave (stimulus codes only), scaled so that its 160-260 ms mean over
           the 15 electrodes is the published -1.53 uV. The measure reads only that window mean.
  TRIAL    (G = 0)      WAVE on every pseudo-heard trial. Truth: D_all = D_w = -1.53, G = 0.
  STATE    (G = 0.30)   a slow state S = the pseudo-answer sequence smoothed over the session (Gaussian, SD 40 threshold
                        tones, about 2.5 min; it is the local pseudo-heard rate). WAVE x t on every pseudo-heard trial
                        plus WAVE x b x (S - its mean) on EVERY trial of the stretch, heard or not. t and b are solved
                        (no simulation: the measure is linear, averaged over all 381 shifts and the subjects) so that
                        the planted G is 0.30 and the planted D_all is -1.53.
Gates (the spec's five; fixed before the run):
  G1  TRIAL called NO-STATE-PART-ABOVE-0.30 >= 0.80
  G2  STATE called STATE-PART >= 0.80
  G3  TRIAL called STATE-PART <= 0.07
  G4  STATE called NO-STATE-PART-ABOVE-0.30 <= 0.07
  G5  precondition met (interval of D_all beyond -0.75 uV) >= 0.80 in both worlds
"""
import json, sys, time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as R

NRUN, NSMOKE, SEED = 1000, 20, 20270101
SMOOTH_SD = 40.0                  # threshold tones
WORLDS = ("TRIAL", "STATE")
CALLS = ("STATE-PART", "NO-STATE-PART-ABOVE-0.30", "STATE-PART+BELOW-0.30", "INCONCLUSIVE", "NO-CONTRAST")
SHIFTS = np.arange(R.MIN_SHIFT, R.N_THR - R.MIN_SHIFT + 1)


_i = np.arange(R.N_THR)
_K = np.exp(-0.5 * ((_i[:, None] - _i[None, :]) / SMOOTH_SD) ** 2)
_K = _K / _K.sum(1, keepdims=True)


def smooth(h):
    """Planted slow state: Gaussian-smoothed pseudo-answer sequence (edge-normalised), centred."""
    s = _K @ h
    return s - s.mean()


def main(nrun, name):
    t0 = time.time()
    if name == "killtest.json" and (HERE / "out" / name).exists():
        raise RuntimeError("out/killtest.json exists: the kill test is run once")
    rng = np.random.default_rng(SEED)
    D = {s: R.load(s) for s in R.P.SUBJECTS}                           # EEG + stimulus codes
    H = {s: R.answers(s)[D[s]["thr"]].astype(float) for s in R.P.SUBJECTS}   # answers alone; reach EEG only through R.shifted
    # the planted wave: group clearly-audible-minus-no-tone, scaled to the published window mean
    W = np.mean([d["wave_aud"] - d["wave_no"] for d in D.values()], 0)
    t = next(iter(D.values()))["times"]
    w = float(W[(t > R.P.WIN[0]) & (t < R.P.WIN[1])].mean())
    if not w < -0.5:
        raise RuntimeError(f"the audible-minus-no-tone wave is not a negativity in the window ({w:+.2f} uV): the plant cannot be scaled")
    scale = R.ANCHOR / w
    wave_amp = scale * w                                               # = ANCHOR: window mean of the scaled wave
    # calibration of the STATE world (exact, linear; pseudo-answers and a planted state only, no EEG)
    gS, dS = [], []
    for s, d in D.items():
        for k in SHIFTS:
            h = R.shifted(H[s], k)
            m = R.measure(smooth(h), h, d["go"], d["pos"], d["keep"])
            if m is not None:
                gS.append(m["G"]); dS.append(m["D_all"])
    gS, dS = float(np.mean(gS)), float(np.mean(dS))                    # per unit of state
    b_uv = R.G_BOUND / gS                                              # uV per unit of local heard rate (negative)
    t_uv = R.ANCHOR - b_uv * dS                                        # uV on a pseudo-heard trial
    sd_state = float(np.mean([np.std(smooth(H[s])) for s in H]))
    print(f"wave: audible - no tone = {w:+.3f} uV in the window; plant scale {scale:.3f}", flush=True)
    print(f"STATE world: {b_uv:+.2f} uV per unit of local heard rate (state SD {sd_state:.3f} -> {abs(b_uv) * 2 * sd_state:.2f} uV across +-1 SD); "
          f"trial part {t_uv:+.3f} uV; per unit state: G {gS:+.4f}, D_all {dS:+.4f}", flush=True)
    T = {wd: dict(calls=dict.fromkeys(CALLS, 0), G=[], half=[], Dall=[], Dw=[], pre=0, n=[], seG=[], seD=[]) for wd in WORLDS}
    for _ in range(nrun):
        per = {wd: [] for wd in WORLDS}
        for s, d in D.items():
            h = R.shifted(H[s], rng.choice(SHIFTS))
            amp = {"TRIAL": d["amp"] + wave_amp * h,
                   "STATE": d["amp"] + (t_uv / R.ANCHOR) * wave_amp * h + (b_uv / R.ANCHOR) * wave_amp * smooth(h)}
            for wd in WORLDS:
                m = R.measure(amp[wd], h, d["go"], d["pos"], d["keep"])
                if m is not None:
                    per[wd].append(m)
        for wd in WORLDS:
            call, sd, sg = R.decide([m["D_all"] for m in per[wd]], [m["G"] for m in per[wd]])
            q = T[wd]
            q["calls"][call] += 1; q["G"].append(sg["mean"]); q["half"].append((sg["hi"] - sg["lo"]) / 2); q["seG"].append(sg["se"])
            q["Dall"].append(sd["mean"]); q["seD"].append(sd["se"]); q["Dw"].append(float(np.mean([m["D_w"] for m in per[wd]])))
            q["pre"] += int(sd["hi"] < -R.PRECOND and sg["n"] >= R.FLOOR); q["n"].append(sg["n"])
    out = dict(studies=nrun, seed=SEED, subjects=len(D), anchor=R.ANCHOR, precondition=R.PRECOND, G_bound=R.G_BOUND,
               stratum_tones=R.STRATUM, smooth_sd_tones=SMOOTH_SD, shifts=[int(SHIFTS[0]), int(SHIFTS[-1])],
               wave_window_mean_uv=w, plant_scale=scale,
               state_world=dict(uv_per_unit_heard_rate=b_uv, trial_part_uv=t_uv, state_sd=sd_state, G_per_unit=gS, D_all_per_unit=dS),
               behaviour_counts={str(s): [int(H[s].sum()), int(len(H[s]) - H[s].sum())] for s in H}, worlds={})
    for wd in WORLDS:
        q = T[wd]
        o = {c: q["calls"][c] / nrun for c in CALLS}
        o.update(precondition_met=q["pre"] / nrun, mean_G=float(np.mean(q["G"])), sd_G=float(np.std(q["G"])),
                 median_half_width=float(np.median(q["half"])), median_interval_se_G=float(np.median(q["seG"])),
                 mean_D_all=float(np.mean(q["Dall"])), sd_D_all=float(np.std(q["Dall"])), median_interval_se_D_all=float(np.median(q["seD"])),
                 mean_D_w=float(np.mean(q["Dw"])), min_subjects=int(np.min(q["n"])))
        out["worlds"][wd] = o
        print(f"{wd:6s} STATE-PART {o['STATE-PART']:.3f} NO-STATE-PART {o['NO-STATE-PART-ABOVE-0.30']:.3f} JOINT {o['STATE-PART+BELOW-0.30']:.3f} INCONCL {o['INCONCLUSIVE']:.3f} NO-CONTRAST {o['NO-CONTRAST']:.3f} | "
              f"precond {o['precondition_met']:.3f} | G mean {o['mean_G']:+.4f} sd {o['sd_G']:.4f} half-width {o['median_half_width']:.4f} | "
              f"D_all {o['mean_D_all']:+.3f} sd {o['sd_D_all']:.3f} D_w {o['mean_D_w']:+.3f} | min n {o['min_subjects']}", flush=True)
    Wd = out["worlds"]
    g = {"G1 TRIAL (G = 0) called NO-STATE-PART-ABOVE-0.30 >= 0.80": (Wd["TRIAL"]["NO-STATE-PART-ABOVE-0.30"], Wd["TRIAL"]["NO-STATE-PART-ABOVE-0.30"] >= 0.80),
         "G2 STATE (G = 0.30) called STATE-PART >= 0.80": (Wd["STATE"]["STATE-PART"], Wd["STATE"]["STATE-PART"] >= 0.80),
         # the joint label claims both, so it counts as a wrong call in G3 and in G4 (coordinator ruling, 2026-12-08)
         "G3 TRIAL (G = 0) called STATE-PART or joint <= 0.07": (Wd["TRIAL"]["STATE-PART"] + Wd["TRIAL"]["STATE-PART+BELOW-0.30"], Wd["TRIAL"]["STATE-PART"] + Wd["TRIAL"]["STATE-PART+BELOW-0.30"] <= 0.07),
         "G4 STATE (G = 0.30) called NO-STATE-PART or joint <= 0.07": (Wd["STATE"]["NO-STATE-PART-ABOVE-0.30"] + Wd["STATE"]["STATE-PART+BELOW-0.30"], Wd["STATE"]["NO-STATE-PART-ABOVE-0.30"] + Wd["STATE"]["STATE-PART+BELOW-0.30"] <= 0.07),
         "G5 precondition met >= 0.80 in both": (min(Wd[x]["precondition_met"] for x in WORLDS), min(Wd[x]["precondition_met"] for x in WORLDS) >= 0.80)}
    out["gates"] = {k: dict(value=float(v), passed=bool(p)) for k, (v, p) in g.items()}
    out["PASS"] = bool(all(p for _, p in g.values())) if name == "killtest.json" else None
    out["seconds"] = round(time.time() - t0, 1)
    for k, (v, p) in g.items():
        print(f"{k}: {v:.3f} {'PASS' if p else 'FAIL'}")
    print("KILL TEST:", "PASS" if all(p for _, p in g.values()) else "FAIL", "(smoke: not a result)" if name != "killtest.json" else "", f"{out['seconds']} s")
    f = HERE / "out" / name
    if name == "killtest.json" and f.exists():
        raise RuntimeError("out/killtest.json exists: the kill test is run once")
    f.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    if sys.argv[1:] == ["smoke"]:
        main(NSMOKE, "killtest_smoke.json")
    elif not sys.argv[1:]:
        main(NRUN, "killtest.json")
    else:
        raise SystemExit(__doc__)
