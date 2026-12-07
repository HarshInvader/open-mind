"""Round 21 #5 kill test (label-free; DRAFT, not sealed). Design: DESIGN.md section 6.

    python -I killtest.py smoke    # 40 runs, timing and effect sizes -> out/killtest_smoke.json
    python -I killtest.py          # full, 2000 runs -> out/killtest.json (runs once)

No trial's decoder output is ever paired with its audibility rating.
Noise: each subject's real decoder outputs, every trial minus the mean wave of its own SNR level (run.pool).
Pseudo-labels: "heard at level L with rating r" at the subject's real behaviour counts, drawn without replacement.
Planted response: the group's label-free template G(t) (top level - no sound, all trials), scaled per subject by that
subject's own template amplitude. The whole measurement of run.py then runs (rating-matched waves, the two flank
times, jackknife, call).

Worlds with no latency shift (a LATER call is false; ALL GATING):
  NULL    the same response at every level.
  AMP     the whole response is smaller at weaker levels (x 0.85, 0.7, 0.55, 0.4 for codes 5..2), with trial-to-trial
          amplitude spread 0.5.
  MIX     a share of the weak "heard" trials are guesses with no response (0.1, 0.25, 0.4, 0.5 for codes 5..2), binomial.
  EARLY   only the part before about 250 ms shrinks at weaker levels (AMP's factors); the late part is the same.
          This is Sergent's own claim, and the composition artefact for any latency measure.
  SEL     labels are not random. Every trial of a level carries the response x that level's heard rate; the "heard"
          trials are those with the highest score = 0.6 z(own mean output in 300-600 ms) + 0.8 noise, and the highest
          scores get the highest ratings. Heard trials are then selected noise on top of a graded response.
Worlds with a shift (weak levels delayed by d x m, m ~ N(1, 0.5) per subject):
  B40, B20   BRAIN shift: the per-time decoder's gain stays in place, the response moves: sqrt(G)(t) sqrt(G)(t - d).
             The decoder output then moves by about d / 2 (DESIGN 4). B40 is the gated world.
  O40, O20   OUTPUT shift: G(t - d). Reported.
Reported limit, not gating:
  SELLATE    as SEL, but the score uses 550-850 ms: activity later than the template's peak goes with the report. The
             weak heard wave then is later on average with no single-trial delay. A LATER call cannot exclude this.
Gates (fixed before the full run, on the primary rating-matched call):
  LATER + EARLIER <= 0.05 in each of NULL, AMP, MIX, EARLY, SEL;  B40 called LATER >= 0.80;  B40 called BOUND <= 0.05.
"""
import json, sys, time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as R

NRUN, NSMOKE, SEED = 2000, 40, 20261216
HET = 0.5
KAMP = {6: 1.0, 5: 0.85, 4: 0.7, 3: 0.55, 2: 0.4}
QMIX = {6: 0.0, 5: 0.1, 4: 0.25, 3: 0.4, 2: 0.5}
AMP_SPREAD = 0.5
SEL_W = 0.6
SEL_WIN = {"SEL": (300.0, 600.0), "SELLATE": (550.0, 850.0)}
SHIFT = {"B40": ("B", 40.0), "B20": ("B", 20.0), "O40": ("O", 40.0), "O20": ("O", 20.0)}
NULLS = ("NULL", "AMP", "MIX", "EARLY", "SEL")
WORLDS = NULLS + tuple(SHIFT) + ("SELLATE",)
GATED = "B40"
LEVELS = R.WEAK + (R.TOP,)


def shifted(G, t, kind, d):
    """The weak levels' response when delayed by d ms. O: the output moves. B: the brain response moves under a decoder
    whose gain is fixed in time and proportional to the top level's response (output = gain x response = sqrt G x sqrt G)."""
    if kind == "O":
        return np.interp(t - d, t, G)
    s = np.sign(G) * np.sqrt(np.abs(G))
    return s * np.interp(t - d, t, s)


def sel_labels(tab, z, rng):
    """Non-random pseudo-labels. Pool trials are dealt at random to levels 2..6 at the real trial counts; within a level
    the real number of heard trials is taken from the top of score = SEL_W z + sqrt(1 - SEL_W^2) noise, and ratings are
    handed out from 10 downwards in score order, at the real counts."""
    n = len(z)
    level, rating = np.zeros(n, int), np.zeros(n, int)
    p, k = rng.permutation(n), 0
    for L in LEVELS:
        idx = p[k:k + int(tab[L - 1].sum())]
        k += len(idx)
        sc = SEL_W * z[idx] + np.sqrt(1 - SEL_W ** 2) * rng.standard_normal(len(idx))
        o, j = idx[np.argsort(-sc)], 0
        for r in R.RATINGS[::-1]:
            c = int(tab[L - 1, r])
            level[o[j:j + c]], rating[o[j:j + c]] = L, r
            j += c
    if k > n:
        raise RuntimeError("more trials than pool trials")
    return level, rating


def composition(tab, om):
    """Share of each weak level in the rating-matched weak wave, and in the unmatched one (behaviour totals only)."""
    n = tab[[L - 1 for L in R.WEAK]][:, list(R.RATINGS)].astype(float)
    nw = n.sum(0)
    cm = (n / np.where(nw > 0, nw, 1) * om).sum(1) / om.sum()
    return cm, n.sum(1) / n.sum()


def main(nrun, name):
    t0 = time.time()
    rng = np.random.default_rng(SEED)
    W, tabs = R.load_all(False)
    if any(w["rating"] is not None for w in W.values()):
        raise RuntimeError("the kill test must not load ratings next to decoder outputs")
    R.polarity_behaviour(tabs)
    t = next(iter(W.values()))["t"]
    Ts = R.template(W)
    R.polarity_decoder(Ts, t)
    G = Ts.mean(0)
    k = (t >= R.WIN[0]) & (t <= R.WIN[1])
    early = 1.0 / (1.0 + np.exp((t - 250.0) / 25.0))
    S = []
    for i, (s, w) in enumerate(W.items()):
        om, Om, Un = R.strata(tabs[s])
        if Om < R.MIN_OMEGA:
            continue
        P = R.pool(w)
        cm, cu = composition(tabs[s], om)
        zs = {}
        for nm, (a, b) in SEL_WIN.items():
            v = P[:, (t >= a) & (t <= b)].mean(1)
            zs[nm] = (v - v.mean()) / v.std()
        nh = tabs[s][:, R.HEARD_MIN:].sum(1)
        S.append(dict(P=P, tab=tabs[s], om=om, Om=Om, Un=Un, cm=cm, cu=cu, z=zs, nh=nh, hr=nh / tabs[s].sum(1),
                      amp=max(float((Ts[i][k] * G[k]).sum() / (G[k] ** 2).sum()), 0.0)))
    n = len(S)
    Om, Un = np.array([d["Om"] for d in S]), np.array([d["Un"] for d in S])
    T = {w: dict(calls={}, rise=[], fall=[], rse=[], fse=[], X=[], ucalls={}) for w in WORLDS}
    for _ in range(nrun):
        A = {w: np.empty((n, len(t))) for w in WORLDS}; B = {w: np.empty((n, len(t))) for w in WORLDS}
        UA = {w: np.empty((n, len(t))) for w in WORLDS}; UB = {w: np.empty((n, len(t))) for w in WORLDS}
        for i, d in enumerate(S):
            lev, rat = R.pseudo_labels(d["tab"], len(d["P"]), rng)
            a, b, ua, ub = R.trial_weights(lev, rat, d["om"])
            na, nb, nua, nub = a @ d["P"], b @ d["P"], ua @ d["P"], ub @ d["P"]
            g = d["amp"] * G
            m = rng.normal(1.0, HET)
            fac = {"NULL": np.ones(4),
                   "AMP": np.array([KAMP[L] * (1 + AMP_SPREAD * rng.standard_normal() / np.sqrt(max(d["nh"][L - 1], 1))) for L in R.WEAK]),
                   "MIX": np.array([1 - rng.binomial(d["nh"][L - 1], QMIX[L]) / max(d["nh"][L - 1], 1) for L in R.WEAK])}
            for w in ("NULL", "AMP", "MIX"):
                A[w][i], UA[w][i] = na + (d["cm"] @ fac[w]) * g, nua + (d["cu"] @ fac[w]) * g
                B[w][i], UB[w][i] = nb + g, nub + g
            ke = np.array([KAMP[L] for L in R.WEAK])
            A["EARLY"][i] = na + g * ((d["cm"] @ ke) * early + 1 - early)
            UA["EARLY"][i] = nua + g * ((d["cu"] @ ke) * early + 1 - early)
            B["EARLY"][i], UB["EARLY"][i] = nb + g, nub + g
            for w, (kind, dd) in SHIFT.items():
                gs = d["amp"] * shifted(G, t, kind, dd * m)
                A[w][i], UA[w][i], B[w][i], UB[w][i] = na + gs, nua + gs, nb + g, nub + g
            for w in SEL_WIN:
                lev, rat = sel_labels(d["tab"], d["z"][w], rng)
                a, b, ua, ub = R.trial_weights(lev, rat, d["om"])
                hw = d["hr"][[L - 1 for L in R.WEAK]]
                A[w][i], UA[w][i] = a @ d["P"] + (d["cm"] @ hw) * g, ua @ d["P"] + (d["cu"] @ hw) * g
                B[w][i], UB[w][i] = b @ d["P"] + d["hr"][R.TOP - 1] * g, ub @ d["P"] + d["hr"][R.TOP - 1] * g
        for w in WORLDS:
            call, st = R.decide(A[w], B[w], Om, t)
            ucall, _ = R.decide(UA[w], UB[w], Un, t)
            T[w]["calls"][call] = T[w]["calls"].get(call, 0) + 1
            T[w]["ucalls"][ucall] = T[w]["ucalls"].get(ucall, 0) + 1
            T[w]["rise"].append(st["rise"]["D"]); T[w]["fall"].append(st["fall"]["D"])
            T[w]["rse"].append(st["rise"]["se"]); T[w]["fse"].append(st["fall"]["se"])
            T[w]["X"].append(float(R.lag(Om @ A[w] / Om.sum(), Om @ B[w] / Om.sum(), t)))
    out = dict(runs=nrun, subjects=n, het=HET, bound=R.BOUND, window=R.WIN, worlds={})
    print(f"{n} subjects, {nrun} runs, {time.time() - t0:.0f} s; template peak {t[G.argmax()]:.0f} ms", flush=True)
    for w in WORLDS:
        c = {k2: v / nrun for k2, v in T[w]["calls"].items()}
        u = {k2: v / nrun for k2, v in T[w]["ucalls"].items()}
        m = lambda key: float(np.mean(T[w][key]))
        o = dict(calls=c, later=c.get("LATER", 0), earlier=c.get("EARLIER", 0), shape=c.get("SHAPE", 0), bound=c.get("BOUND", 0),
                 rise_mean=m("rise"), rise_sd=float(np.std(T[w]["rise"])), rise_se_mean=m("rse"),
                 fall_mean=m("fall"), fall_sd=float(np.std(T[w]["fall"])), fall_se_mean=m("fse"),
                 xcorr_lag_mean=m("X"), xcorr_lag_sd=float(np.std(T[w]["X"])),
                 unmatched_later=u.get("LATER", 0), unmatched_earlier=u.get("EARLIER", 0))
        out["worlds"][w] = o
        print(f"  {w:8s} LATER {o['later']:.3f} EARLIER {o['earlier']:.3f} SHAPE {o['shape']:.3f} BOUND {o['bound']:.3f} | rise {o['rise_mean']:+6.1f} "
              f"(sd {o['rise_sd']:4.1f}, SE {o['rise_se_mean']:4.1f}) fall {o['fall_mean']:+6.1f} (sd {o['fall_sd']:4.1f}, SE {o['fall_se_mean']:4.1f}) "
              f"xcorr lag {o['xcorr_lag_mean']:+6.1f} (sd {o['xcorr_lag_sd']:4.1f}) ms | unmatched LATER {o['unmatched_later']:.3f} "
              f"EARLIER {o['unmatched_earlier']:.3f}", flush=True)
    X = out["worlds"]
    g = dict(null_false={w: X[w]["later"] + X[w]["earlier"] for w in NULLS}, detect=X[GATED]["later"], detect_bound=X[GATED]["bound"])
    out["gates"] = g
    out["PASS"] = bool(max(g["null_false"].values()) <= 0.05 and g["detect"] >= 0.80 and g["detect_bound"] <= 0.05)
    out["seconds"] = time.time() - t0
    (HERE / "out").mkdir(exist_ok=True)
    json.dump(out, open(HERE / "out" / name, "w"), indent=1)
    print(f"gates (primary call; detection world {GATED}):", g, "PASS" if out["PASS"] else "FAIL", f"{out['seconds']:.0f} s")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "smoke":
        main(NSMOKE, "killtest_smoke.json")
    else:
        if (HERE / "out" / "killtest.json").exists():
            raise RuntimeError("out/killtest.json exists: the full kill test runs once per version")
        main(NRUN, "killtest.json")
