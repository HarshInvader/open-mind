"""Round 26 #3 kill test (label-free). DRAFT, not sealed. Design: DESIGN.md sections 6-7.

    nice -n 20 .venv/bin/python -I experiments/probe_follows_state/killtest.py            # 4000 studies per world -> out/killtest.json
    nice -n 20 .venv/bin/python -I experiments/probe_follows_state/killtest.py smoke      # 300 studies, writes out/killtest_smoke.json

One process. The measure, the interval and the calls are run.py's.

NO LEAK: the real order of the local rates never enters this file's statistics. multiset() sorts each subject's rates
(inside each AAN4 block; over the Sergent blocks) before anything else, and every null is a uniform draw from all orders of
the sorted list, so its distribution is the same whatever the real pairing is. The synthetic worlds generate their own
answers and shuffle the real probe responses.
"""
import importlib.util, json, sys, time, warnings
from pathlib import Path

import numpy as np
from scipy import stats

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
_sp = importlib.util.spec_from_file_location("probe_follows_state_run", HERE / "run.py")
R = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(R)

N_STUDIES = 4000
SEED = 20270104
GATE = 0.07
TAU_13, TAU_16 = 3.76, 5.65            # between-subject SD of the true slope that makes the SE 1.3 x and 1.6 x (DESIGN 6)
G_TRUE_A = R.A_GAIN / 0.48             # -5.0 uV per unit of real rate: the gain world before the reliability factor
G_TRUE_S = R.S_GAIN / 0.39             # 1.205
TREND = dict(T1=dict(a_dy=0.16, a_dx=-0.052, s_dy=-0.288, s_dx=-0.065),          # measured group trends (DESIGN 7)
             T2=dict(a_dy=1.38, a_dx=-0.084, s_dy=-0.492, s_dx=-0.144))          # both 2 SE larger, mimicking direction
ARITH = dict(se_N1=0.541, se_N2=0.42, se_N3=0.87, false_call_each_direction=0.025, P1=0.44, P1b13=0.28, P1b16=0.20,
             P05=0.14, Y1_mean=0.97, Y1_follows=0.42, T1_shift=0.10, T1_follows=0.035, T2_shift=0.52, T2_follows=0.15)


def multiset(pr, x):
    """Destroys the real order: rates sorted inside each AAN4 block, or over the Sergent blocks."""
    x = np.asarray(x, float)
    return np.sort(x.reshape(6, 10), axis=1).ravel() if "pos" in pr else np.sort(x)


def subjects(PR, X):
    out = []
    for i, pr in PR.items():
        aan4 = "pos" in pr
        k = pr["keep"]
        if k.sum() < R.MIN_PROBES:
            continue
        grp = pr["grp"][k] if aan4 else np.zeros(int(k.sum()), int)
        cov = pr["pos"][k] if aan4 else pr["grp"][k].astype(float)
        out.append(dict(id=i, aan4=aan4, k=k, y=pr["y"][k], grp=pr["grp"][k], pos=cov, g=R.A_GAIN if aan4 else R.S_GAIN,
                        R=R.resid_maker(grp), Rd=R.resid_maker(grp, cov), xs=multiset(pr, X[i]["x"]),
                        p=X[i]["n_heard"] / X[i]["n_thr"], beh=X[i]))
    return out


def rows(Y, Xk, Rm, g):
    """Per-study slope in gain-world units. Y: (n,) or (N, n); Xk: (N, n) rates on the kept probe trials."""
    Xr = Xk @ Rm
    info = (Xr ** 2).sum(1)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(info > 1e-9, (Xr * Y).sum(1) / info / g, np.nan)


def perm_rates(rng, s, n, whole=False):
    """n uniform random orders of the sorted rates: inside blocks (AAN4), or over the whole session (AAN4, whole=True),
    or over the 20 blocks (Sergent). Returns the rate on each kept probe trial, (n, n_probes)."""
    if s["aan4"]:
        idx = (np.argsort(rng.random((n, 60)), axis=1) if whole else
               (np.argsort(rng.random((n, 6, 10)), axis=2) + 10 * np.arange(6)[None, :, None]).reshape(n, 60))
        return s["xs"][idx][:, s["k"]]
    return s["xs"][np.argsort(rng.random((n, 20)), axis=1)][:, s["grp"]]


def shuffle_y(rng, s, n):
    """The real probe responses, shuffled inside AAN4 blocks or over all Sergent probe trials: (n, n_probes)."""
    Y = np.empty((n, len(s["y"])))
    for b in (np.unique(s["grp"]) if s["aan4"] else [None]):
        c = np.flatnonzero(s["grp"] == b) if s["aan4"] else np.arange(len(s["y"]))
        Y[:, c] = s["y"][c][np.argsort(rng.random((n, len(c))), axis=1)]
    return Y


def calibrate(m, seed=SEED + 99):
    """State sizes for the synthetic worlds, from answers-only moments (run.drift_moments). AAN4: a block offset plus an
    AR(1) state over the 10 sets of a block; rho from the ratio of the real 3-set to the real 1-set variance inside blocks."""
    rng = np.random.default_rng(seed)
    v1, v3 = m["a_v1_within"] - m["a_v1_within_dealt"], m["a_v3_within"] - m["a_v3_within_dealt"]
    best = None
    for rho in np.arange(0.0, 0.96, 0.05):
        e = np.empty((20000, 60)); z = rng.standard_normal((20000, 60))
        for j in range(60):
            e[:, j] = z[:, j] if j % 10 == 0 else rho * e[:, j - 1] + np.sqrt(1 - rho ** 2) * z[:, j]
        a1, a3 = R.var_within(e).mean(), R.var_within(R.local_rate(e * 8)).mean()
        if best is None or abs(a3 / a1 - v3 / v1) < best[0]:
            best = (abs(a3 / a1 - v3 / v1), float(rho), float(a1))
    return dict(rho=best[1], sd_within=float(np.sqrt(max(v1, 0) / best[2])),
                sd_block=float(np.sqrt(max(m["a_block_var"] - m["a_block_var_binomial"], 0))),
                sd_sergent=float(np.sqrt(max(m["s_var"] - m["s_var_dealt"], 0))), target_ratio=float(v3 / v1))


def synth(rng, s, n, cal, gain=0.0, tr=None):
    """One subject, n synthetic studies: generated answers -> the local rate by run.py's own functions; real probe
    responses shuffled, plus gain x the true state, plus the time-on-task trends. Returns (Y, Xk)."""
    Y = shuffle_y(rng, s, n)
    if s["aan4"]:
        z = rng.standard_normal((n, 60)); e = np.empty((n, 60))
        for j in range(60):
            e[:, j] = z[:, j] if j % 10 == 0 else cal["rho"] * e[:, j - 1] + np.sqrt(1 - cal["rho"] ** 2) * z[:, j]
        d = cal["sd_within"] * e + np.repeat(cal["sd_block"] * rng.standard_normal((n, 6)), 10, axis=1)
        tx = (tr["a_dx"] * ((np.arange(60) % 10 + 0.5) / 10 - 0.5)) if tr else 0.0
        c = rng.binomial(8, np.clip(s["p"] + d + tx, 0.02, 0.98))
        Xk = R.local_rate(c)[:, s["k"]]
        Y = Y + gain * G_TRUE_A * d[:, s["k"]] + ((tr["a_dy"] * (s["pos"] / 100 - 0.5)) if tr else 0.0)
    else:
        b = s["beh"]; lev, bi = b["level"], b["bi"]
        d = cal["sd_sergent"] * rng.standard_normal((n, 20))
        tb = (np.arange(20) + 0.5) / 20 - 0.5
        ds = d + (tr["s_dx"] * tb if tr else 0.0)
        h = np.zeros((n, len(lev)))
        for L in R.S_LEVELS:
            mm = np.flatnonzero(lev == L)
            h[:, mm] = rng.random((n, len(mm))) < np.clip(b["p_level"][L] + ds[:, bi[mm]], 0.01, 0.99)
        Xk = R.block_state(h, lev, bi)[0][:, s["grp"]]
        Y = Y + gain * G_TRUE_S * d[:, s["grp"]] + ((tr["s_dy"] * tb[s["grp"]]) if tr else 0.0)
    return Y, Xk


def study_stats(Sm):
    """Sm: (n_studies, n_subjects) slopes. run.decide's rule, vectorised: two-sided 95% t-interval over subjects."""
    ok = np.isfinite(Sm)
    n = ok.sum(1)
    m = np.nanmean(Sm, 1); se = np.nanstd(Sm, 1, ddof=1) / np.sqrt(n)
    hw = stats.t.ppf(0.975, n - 1) * se
    valid = n >= R.FLOOR
    fo, op = valid & (m - hw > 0), valid & (m + hw < 0)
    return dict(mean_S=float(m.mean()), sd_S=float(m.std(ddof=1)), mean_est_se=float(se.mean()), follows=float(fo.mean()),
                opposes=float(op.mean()), inconclusive=float(1 - fo.mean() - op.mean()), n_min=int(n.min()),
                mean_aan4=float(np.nanmean(Sm[:, :52])), mean_sergent=float(np.nanmean(Sm[:, 52:])))


def main(n, tag=""):
    t0 = time.time()
    PR, X = R.load_probes(), R.load_rates()
    R.polarity(X)
    SUB = subjects(PR, X)
    if [s["id"] for s in SUB] != list(PR) or sum(s["aan4"] for s in SUB) != 52:
        raise RuntimeError("expected all 70 subjects, AAN4 first")
    cal = calibrate(R.drift_moments(X))
    rng = np.random.default_rng(SEED)
    W = {}
    # ---- permutation worlds (real probe responses in place, sorted real rates in random order)
    s_in = np.column_stack([rows(s["y"], perm_rates(rng, s, n), s["R"], s["g"]) for s in SUB])
    s_wh = np.column_stack([rows(s["y"], perm_rates(rng, s, n, whole=True), s["R"], s["g"]) for s in SUB])
    s_in2 = np.column_stack([rows(s["y"], perm_rates(rng, s, n), s["R"], s["g"]) for s in SUB])
    s_in3 = np.column_stack([rows(s["y"], perm_rates(rng, s, n), s["R"], s["g"]) for s in SUB])
    z = rng.standard_normal((3, n, len(SUB)))
    W["N1 permute inside blocks, plant 0"] = study_stats(s_in)
    W["N2 AAN4 sets permuted over the session, plant 0"] = study_stats(s_wh)
    W["N3 N1 + between-subject SD 5.65, mean 0"] = study_stats(s_in2 + TAU_16 * z[0])
    # a plant of beta adds exactly beta to the slope (linear; checked below on real arrays)
    W["P1 plant 1"] = study_stats(s_in3 + 1.0)
    W["P0.5 plant 0.5"] = study_stats(s_in3 + 0.5)
    W["P1b13 plant 1, between-subject SD 3.76"] = study_stats(s_in3 + 1.0 + TAU_13 * z[1])
    W["P1b16 plant 1, between-subject SD 5.65"] = study_stats(s_in3 + 1.0 + TAU_16 * z[2])
    s0 = SUB[0]; Xk = perm_rates(rng, s0, 5)
    lin = rows(s0["y"][None, :] + 1.0 * s0["g"] * Xk, Xk, s0["R"], s0["g"]) - rows(s0["y"], Xk, s0["R"], s0["g"])
    if not np.allclose(lin, 1.0, atol=1e-9):
        raise RuntimeError("a plant of 1 does not add exactly 1 to the slope")
    one = np.column_stack([rows(s["y"], perm_rates(rng, s, 1), s["R"], s["g"]) for s in SUB])
    call, st = R.decide(one[0])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")                    # one study: the spread over studies is undefined, not used
        v = study_stats(one)
    if (call == "PROBE-FOLLOWS") != (v["follows"] == 1.0) or (call == "PROBE-OPPOSES") != (v["opposes"] == 1.0) or abs(st["mean"] - v["mean_S"]) > 1e-9:
        raise RuntimeError("run.decide and the vectorised rule disagree")
    # ---- synthetic worlds
    realised = {}
    for name, gain, tr in (("Y0 synthetic drift, probe flat", 0.0, None), ("Y1 synthetic full gain world", 1.0, None),
                           ("T1 time-on-task rival, measured trends", 0.0, TREND["T1"]),
                           ("T2 time-on-task rival, trends + 2 SE", 0.0, TREND["T2"])):
        a, b, va, vs = [], [], [], []
        for s in SUB:
            Y, Xk = synth(rng, s, n, cal, gain, tr)
            a.append(rows(Y, Xk, s["R"], s["g"])); b.append(rows(Y, Xk, s["Rd"], s["g"]))
            if name.startswith("Y0"):
                if s["aan4"]:
                    va.append(float(np.mean([Xk[:50][:, s["grp"] == g].var(1).mean() for g in range(6)])))
                else:
                    vs.append(float(Xk[:50].var(1).mean()))
        W[name] = study_stats(np.column_stack(a))
        W[name + " | detrended secondary"] = study_stats(np.column_stack(b))
        if name.startswith("Y0"):
            realised = dict(aan4_rate_var_inside_blocks_on_probes=float(np.mean(va)), sergent_state_var_on_probes=float(np.mean(vs)))
    gated = [k for k in W if k[:2] in ("N1", "N2", "N3")]
    gates = {}
    for k in gated:
        gates[f"{k[:2]} PROBE-FOLLOWS <= {GATE}"] = dict(value=W[k]["follows"], arithmetic=0.025, ok=bool(W[k]["follows"] <= GATE))
        gates[f"{k[:2]} PROBE-OPPOSES <= {GATE}"] = dict(value=W[k]["opposes"], arithmetic=0.025, ok=bool(W[k]["opposes"] <= GATE))
    PASS = all(g["ok"] for g in gates.values())
    out = dict(PASS=PASS, n_studies=n, seed=SEED, gates=gates, worlds=W, arithmetic=ARITH, calibration=cal, realised=realised,
               trend_worlds=TREND, n_subjects=len(SUB), no_detection_gate="rule 3 and coordinator ruling 5: arithmetic detection is under 0.90",
               behaviour_counts={s["id"]: [s["beh"]["n_heard"], s["beh"]["n_thr"]] for s in SUB},
               code_sha={f: R.sha(R.ROOT / f) for f in R.CODE},
               blind="the real order of the local rates never entered: rates are sorted before any draw; synthetic worlds generate answers")
    R.OUT.mkdir(exist_ok=True)
    json.dump(out, open(R.OUT / f"killtest{tag}.json", "w"), indent=1)
    print(f"{n} studies per world; {len(SUB)} subjects; seed {SEED}; {time.time() - t0:.0f} s")
    print(f"synthetic state: AAN4 rho {cal['rho']:.2f}, SD inside blocks {cal['sd_within']:.3f}, SD between blocks {cal['sd_block']:.3f}; Sergent SD {cal['sd_sergent']:.3f}")
    print(f"   realised in Y0: AAN4 rate variance inside blocks {realised['aan4_rate_var_inside_blocks_on_probes']:.4f} (real data 0.0123); Sergent state variance {realised['sergent_state_var_on_probes']:.4f} (0.0098)")
    print(f"{'world':58s} {'mean S':>7s} {'SD(S)':>6s} {'est SE':>6s} {'FOLLOWS':>8s} {'OPPOSES':>8s} {'AAN4':>6s} {'Serg':>6s}")
    for k, w in W.items():
        print(f"{k[:58]:58s} {w['mean_S']:+7.3f} {w['sd_S']:6.3f} {w['mean_est_se']:6.3f} {w['follows']:8.4f} {w['opposes']:8.4f} {w['mean_aan4']:+6.2f} {w['mean_sergent']:+6.2f}")
    print("arithmetic (DESIGN 7):", json.dumps(ARITH))
    for k, g in gates.items():
        print(f"GATE {k}: {g['value']:.4f} (arithmetic {g['arithmetic']}) {'ok' if g['ok'] else 'FAIL'}")
    print("no detection gate (rule 3; coordinator ruling 5)")
    print("KILL TEST", "PASS" if PASS else "FAIL")


if __name__ == "__main__":
    if sys.argv[1:] == ["smoke"]:
        main(300, "_smoke")
    elif not sys.argv[1:]:
        main(N_STUDIES)
    else:
        raise SystemExit(__doc__)
