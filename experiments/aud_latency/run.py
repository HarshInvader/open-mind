"""Round 21 #5: is the late auditory decoder response later for weaker sounds that were still heard? DRAFT, not sealed.

    python -I run.py check    # label-free: counts, polarity, the top-level template, the pipeline once on pseudo-labels.
                              # No trial's decoder output is paired with its audibility rating.
    python -I run.py manifest # label-free, before sealing: writes inputs_manifest.txt (sha256 of every input file)
    python -I run.py run      # sealed only: pairs ratings with decoder outputs -> out/result.json (refuses to overwrite)

Everything follows DESIGN.md. killtest.py imports the pipeline from this file, so the kill test and the real run
measure with the same code. Seeds fixed. Writes only to out/ and inputs_manifest.txt.

How the label-free modes avoid the answer (ratings and decoder outputs sit in the same npz):
  counts()   reads trialinfo columns 1 (SNR code) and 5 (audibility) only: behaviour totals, no decoder output.
  waves()    reads `diag`, `time` and trialinfo column 1 only. Column 5 is indexed only if read_answers.
  The by-level all-trial mean waves are used inside pool() (subtracted to make noise) and never printed or saved;
  only the top level's (level 6 - level 1, the decoder's own training contrast, published as their Fig 2B) is shown.
"""
import hashlib, json, sys
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt
from scipy.stats import t as tdist

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SERG = ROOT / "datasets" / "local" / "sergent2021_decoded"

FS, DEC, LOWPASS = 500, 2, 10.0            # decoder outputs at 500 Hz; 10 Hz low-pass (4th order, zero phase); kept at 250 Hz
T_KEEP = (-200.0, 1200.0)                  # ms kept; baseline = mean over -200..0, per trial
WIN = (250.0, 900.0)                       # the late window: the hump's peak is looked for here
SEARCH = (150.0, 1100.0)                   # flank crossings are searched here
FRACTIONS = (0.3, 0.4, 0.5, 0.6, 0.7)      # of the wave's own peak
MAXLAG = 120.0                             # ms, lag search range of the secondary cross-correlation
HEARD_MIN = 5                              # authors' bins: audibility 0-4 not heard, 5-10 heard (Params.m)
RATINGS = tuple(range(HEARD_MIN, 11))
TOP, WEAK = 6, (2, 3, 4, 5)                # SNR codes: 1 = no sound, 2..6 = -13..-5 dB
MIN_OMEGA, FLOOR = 20.0, 14                # a subject needs matched effective n >= 20; the study needs >= 14 subjects
BOUND = 30.0                               # BOUND call: both flanks' 90% CIs inside +-30 ms (decoder-output ms)
SEED = 20261215
FILES_SEALED = ["experiments/aud_latency/DESIGN.md", "experiments/aud_latency/run.py", "experiments/aud_latency/killtest.py",
                "experiments/aud_latency/out/killtest.json", "experiments/aud_latency/inputs_manifest.txt"]
MANIFEST = HERE / "inputs_manifest.txt"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def input_files():
    return [ROOT / "experiments" / "rules" / "evidence.py"] + sorted(SERG.glob("S*.npz"), key=lambda p: int(p.stem[1:]))


def manifest_text():
    return "".join(f"{sha(f)}  {f.relative_to(ROOT).as_posix()}\n" for f in input_files())


# ------------------------------------------------------------------ loading
def subjects():
    return [f.stem for f in input_files()[1:]]


def counts(s):
    """Behaviour totals only: table[level 1..6][rating 0..10] = number of trials. No decoder output is read."""
    T = np.load(SERG / f"{s}.npz")["trialinfo"][:, [1, 5]].astype(int)
    return np.array([[int(((T[:, 0] == L) & (T[:, 1] == r)).sum()) for r in range(11)] for L in range(1, 7)])


def waves(s, read_answers=False):
    """Low-passed, baseline-corrected decoder output per trial on T_KEEP at 250 Hz. Returns dict(x, level, t, rating)."""
    d = np.load(SERG / f"{s}.npz")
    t = np.round(d["time"] * 1000.0, 3)
    x = sosfiltfilt(butter(4, LOWPASS / (FS / 2), output="sos"), d["diag"].astype(float), axis=1)
    x = x - x[:, (t >= -200) & (t < 0)].mean(1, keepdims=True)
    k = np.where((t >= T_KEEP[0]) & (t <= T_KEEP[1]))[0][::DEC]
    info = d["trialinfo"]
    return dict(x=x[:, k], t=t[k], level=info[:, 1].astype(int),
                rating=info[:, 5].astype(int) if read_answers else None)


def polarity_behaviour(tabs):
    """Heard rate (rating >= 5) must be lowest at code 1 and rise with the code: fixes the SNR coding and the rating column."""
    h = np.mean([tab[:, HEARD_MIN:].sum(1) / tab.sum(1) for tab in tabs.values()], axis=0)
    if not (h[0] < 0.2 and h[5] > 0.7 and all(b >= a - 0.02 for a, b in zip(h[:-1], h[1:]))):
        raise RuntimeError(f"heard rates by SNR code do not have the expected polarity: {h.round(3).tolist()}")
    return h


def template(W):
    """Per subject: mean wave at the top level minus the no-sound level, all trials (label-free). Returns (subjects x T)."""
    return np.array([w["x"][w["level"] == TOP].mean(0) - w["x"][w["level"] == 1].mean(0) for w in W.values()])


def polarity_decoder(Ts, t):
    """The decoder's sign: its output must be higher for the top level than for no sound in 300-600 ms, across subjects."""
    v = Ts[:, (t >= 300) & (t <= 600)].mean(1)
    z = v.mean() / (v.std(ddof=1) / np.sqrt(len(v)))
    if not z > 3:
        raise RuntimeError(f"decoder polarity: top level - no sound in 300-600 ms has t = {z:.2f} (need > 3)")
    return float(v.mean()), float(z)


# ------------------------------------------------------------------ measurement
def strata(tab):
    """Rating-matched weights from behaviour totals. Weak = heard trials at codes 2-5, strong = heard trials at code 6.
    Stratum r (rating 5..10) gets omega_r = n_weak n_strong / (n_weak + n_strong); 0 if either is empty.
    Returns (omega per rating, Omega = their sum, unmatched effective n)."""
    w = tab[[L - 1 for L in WEAK]][:, list(RATINGS)].sum(0).astype(float)
    s = tab[TOP - 1, list(RATINGS)].astype(float)
    om = np.where((w > 0) & (s > 0), w * s / np.maximum(w + s, 1), 0.0)
    return om, float(om.sum()), float(w.sum() * s.sum() / max(w.sum() + s.sum(), 1))


def trial_weights(level, rating, om):
    """Per-trial weights (each sums to 1) that give the rating-matched weak and strong mean waves, and the unmatched ones."""
    heard = rating >= HEARD_MIN
    wk, st = heard & np.isin(level, WEAK), heard & (level == TOP)
    a, b = np.zeros(len(level)), np.zeros(len(level))
    for r, o in zip(RATINGS, om):
        if o > 0:
            i, j = wk & (rating == r), st & (rating == r)
            if i.sum() == 0 or j.sum() == 0:
                raise RuntimeError("a stratum with weight has no trial: labels and behaviour totals disagree")
            a[i] = o / i.sum(); b[j] = o / j.sum()
    return a / a.sum(), b / b.sum(), wk / max(wk.sum(), 1), st / max(st.sum(), 1)


def lag(weak, strong, t):
    """Lag (ms, > 0 = weak later) that maximises the Pearson correlation between strong(t), t in WIN, and weak(t + lag).
    Pearson r ignores amplitude and offset. Parabolic interpolation at the peak; a peak at the edge stays at the edge.
    weak, strong: (..., T). Returns (...)."""
    dt = t[1] - t[0]
    i0, i1 = np.searchsorted(t, WIN[0]), np.searchsorted(t, WIN[1]) + 1
    m = int(round(MAXLAG / dt))
    if i0 - m < 0 or i1 + m > len(t):
        raise RuntimeError("the lag search leaves the kept time range")
    a = strong[..., i0:i1]
    a = a - a.mean(-1, keepdims=True)
    a = a / np.sqrt((a ** 2).sum(-1, keepdims=True))
    r = []
    for k in range(-m, m + 1):
        b = weak[..., i0 + k:i1 + k]
        b = b - b.mean(-1, keepdims=True)
        r.append((a * b).sum(-1) / np.sqrt((b ** 2).sum(-1)))
    r = np.stack(r, -1)
    j = r.argmax(-1)
    jj = np.clip(j, 1, 2 * m - 1)
    y0, y1, y2 = (np.take_along_axis(r, (jj + o)[..., None], -1)[..., 0] for o in (-1, 0, 1))
    den = y0 - 2 * y1 + y2
    off = np.where((j == jj) & (den < 0), 0.5 * (y0 - y2) / np.where(den == 0, 1, den), 0.0)
    return (np.where(j == jj, jj, j) - m + off) * dt


def fal(x, t):
    """50% fractional-area latency (ms) of the positive part of the wave inside WIN."""
    i0, i1 = np.searchsorted(t, WIN[0]), np.searchsorted(t, WIN[1]) + 1
    c = np.cumsum(np.maximum(x[..., i0:i1], 0), -1)
    half = 0.5 * c[..., -1:]
    j = np.clip((c < half).sum(-1), 1, i1 - i0 - 1)
    c0, c1 = (np.take_along_axis(c, (j + o)[..., None], -1)[..., 0] for o in (-1, 0))
    return t[i0] + (j - 1 + (half[..., 0] - c0) / np.where(c1 > c0, c1 - c0, 1)) * (t[1] - t[0])


def flank(x, t):
    """Rise and fall times (ms) of the late hump: where the wave crosses 30, 40, 50, 60 and 70% of its own peak, on the
    way up (last crossing before the peak) and on the way down (first after it), averaged over the five fractions.
    The peak is the maximum inside WIN; crossings are searched in SEARCH. Scaling the wave changes neither time.
    x: (n, T). Returns (rise, fall), each (n,)."""
    i0, i1 = np.searchsorted(t, SEARCH[0]), np.searchsorted(t, SEARCH[1]) + 1
    y, dt = x[:, i0:i1], t[1] - t[0]
    n, T = y.shape
    idx, rows = np.arange(T), np.arange(n)
    w0, w1 = np.searchsorted(t, WIN[0]) - i0, np.searchsorted(t, WIN[1]) + 1 - i0
    pk = y[:, w0:w1].argmax(1) + w0
    top = y[rows, pk]
    rise, fall = np.zeros(n), np.zeros(n)
    for f in FRACTIONS:
        h = f * top
        below = y <= h[:, None]
        bef, aft = below & (idx < pk[:, None]), below & (idx > pk[:, None])
        a = np.where(bef.any(1), T - 1 - bef[:, ::-1].argmax(1), 0)          # last sample at or below h before the peak
        b = np.where(aft.any(1), aft.argmax(1), T - 1)                       # first sample at or below h after the peak
        a1, b0 = np.minimum(a + 1, T - 1), np.maximum(b - 1, 0)
        da, db = y[rows, a1] - y[rows, a], y[rows, b0] - y[rows, b]
        rise += t[i0] + (a + np.clip((h - y[rows, a]) / np.where(da > 0, da, 1), 0, 1)) * dt
        fall += t[i0] + (b0 + np.clip((y[rows, b0] - h) / np.where(db > 0, db, 1), 0, 1)) * dt
    return rise / len(FRACTIONS), fall / len(FRACTIONS)


def jack(fn, A, B, om):
    """Group estimate of fn(weak grand mean) - fn(strong grand mean) with subject weights om, and its jackknife SE
    (Miller, Patterson & Ulrich 1998: latencies are read from leave-one-subject-out grand means).
    A, B: (subjects x T) weak and strong waves. fn maps (n, T) to a tuple of (n,) arrays; returns [(estimate, SE), ...]."""
    n = len(om)
    ga, gb = om @ A, om @ B
    full = [float(a[0] - b[0]) for a, b in zip(fn((ga / om.sum())[None]), fn((gb / om.sum())[None]))]
    rest = (om.sum() - om)[:, None]
    loo = [a - b for a, b in zip(fn((ga - om[:, None] * A) / rest), fn((gb - om[:, None] * B) / rest))]
    return [(f, max(float(np.sqrt((n - 1) / n * ((l - l.mean()) ** 2).sum())), 1e-9)) for f, l in zip(full, loo)]


def decide(A, B, om, t):
    """DESIGN section 5. A shift moves BOTH flanks of the hump the same way; a change of shape or of the early part does not.
    D_rise, D_fall = weak - strong rise and fall times (rating-matched heard waves), jackknife over subjects."""
    n = len(om)
    if n < FLOOR:
        return "INCONCLUSIVE", dict(n=n)
    q95, q90 = tdist.ppf(0.975, n - 1), tdist.ppf(0.95, n - 1)
    st, sig, inside = dict(n=n), [], []
    for nm, (D, se) in zip(("rise", "fall"), jack(lambda x: flank(x, t), A, B, om)):
        st[nm] = dict(D=D, se=se, ci95=[D - q95 * se, D + q95 * se], ci90=[D - q90 * se, D + q90 * se])
        sig.append(1 if D - q95 * se > 0 else -1 if D + q95 * se < 0 else 0)
        inside.append(-BOUND < D - q90 * se and D + q90 * se < BOUND)
    if sig == [1, 1]:
        return "LATER", st
    if sig == [-1, -1]:                                 # the opposite-sign call; tested before BOUND
        return "EARLIER", st
    if sig != [0, 0]:                                   # one flank moved, or the two moved in opposite directions
        return "SHAPE", st
    if all(inside):
        return "BOUND", st
    return "INCONCLUSIVE", st


def secondary(A, B, om, t):
    """Reported, never part of a call: cross-correlation lag, 50% fractional-area latency difference, amplitude ratio."""
    n = len(om)
    ga, gb = om @ A, om @ B
    rest = (om.sum() - om)[:, None]
    la, lb = (ga - om[:, None] * A) / rest, (gb - om[:, None] * B) / rest
    out = {}
    for nm, full, loo in (("xcorr_lag_ms", float(lag(ga / om.sum(), gb / om.sum(), t)), lag(la, lb, t)),
                          ("frac_area_diff_ms", float(fal(ga / om.sum(), t) - fal(gb / om.sum(), t)), fal(la, t) - fal(lb, t))):
        out[nm] = dict(D=full, se=float(np.sqrt((n - 1) / n * ((loo - loo.mean()) ** 2).sum())))
    i0, i1 = np.searchsorted(t, WIN[0]), np.searchsorted(t, WIN[1]) + 1
    a, b = (ga / om.sum())[i0:i1], (gb / om.sum())[i0:i1]
    out["weak_over_strong_amplitude"] = float((a * b).sum() / (b * b).sum())
    return out


def analyse(W, labels, tabs):
    """W: {subject: waves()}; labels: {subject: (level, rating)} per trial. Returns the result dict."""
    A, B, UA, UB, om, um, excl = [], [], [], [], [], [], {}
    t = next(iter(W.values()))["t"]
    for s, w in W.items():
        o, Om, Un = strata(tabs[s])
        if Om < MIN_OMEGA:
            excl[s] = f"matched effective n {Om:.1f} < {MIN_OMEGA}"; continue
        a, b, ua, ub = trial_weights(labels[s][0], labels[s][1], o)
        A.append(a @ w["x"]); B.append(b @ w["x"]); UA.append(ua @ w["x"]); UB.append(ub @ w["x"])
        om.append(Om); um.append(Un)
    A, B, UA, UB, om, um = map(np.array, (A, B, UA, UB, om, um))
    call, st = decide(A, B, om, t)
    out = dict(call=call, primary=st, excluded=excl, tags=[])
    if len(om) >= FLOOR:
        ucall, ust = decide(UA, UB, um, t)
        out["unmatched_secondary"] = dict(call=ucall, stats=ust)
        out["secondary"] = secondary(A, B, om, t)
        if ucall != call:
            out["tags"].append(f"without rating matching the call is {ucall}")
        if call in ("LATER", "EARLIER") and (out["secondary"]["xcorr_lag_ms"]["D"] > 0) != (call == "LATER"):
            out["tags"].append("the cross-correlation lag has the opposite sign")
    return out


# ------------------------------------------------------------------ label-free pseudo-data
def pool(w):
    """Noise pool for one subject: every trial minus the mean wave of its own SNR level (all trials of that level).
    The level means are used here only, never shown. Removes the stimulus-locked response; keeps real decoder noise."""
    x = w["x"].copy()
    for L in np.unique(w["level"]):
        x[w["level"] == L] -= x[w["level"] == L].mean(0)
    return x


def pseudo_labels(tab, n, rng):
    """Random pseudo-labels at the real behaviour counts: for each heard cell (level 2..6, rating 5..10), that many
    trials drawn without replacement from the n pool trials. Returns (level, rating) per pool trial; unused trials 0, 0."""
    level, rating = np.zeros(n, int), np.zeros(n, int)
    p, k = rng.permutation(n), 0
    for L in WEAK + (TOP,):
        for r in RATINGS:
            c = int(tab[L - 1, r])
            level[p[k:k + c]], rating[p[k:k + c]] = L, r
            k += c
    if k > n:
        raise RuntimeError("more heard trials than pool trials")
    return level, rating


# ------------------------------------------------------------------ modes
def load_all(read_answers=False):
    subs = subjects()
    if len(subs) != 18:
        raise RuntimeError(f"{len(subs)} decoded subjects on disk, expected 18")
    tabs = {s: counts(s) for s in subs}
    W = {s: waves(s, read_answers) for s in subs}
    return W, tabs


def check():
    W, tabs = load_all(False)
    if any(w["rating"] is not None for w in W.values()):
        raise RuntimeError("check must not load ratings next to decoder outputs")
    h = polarity_behaviour(tabs)
    t = next(iter(W.values()))["t"]
    Ts = template(W)
    m, z = polarity_decoder(Ts, t)
    print(f"{len(W)} subjects; trials/subject {min(len(w['x']) for w in W.values())}-{max(len(w['x']) for w in W.values())}; "
          f"{len(t)} samples, {t[0]:.0f}..{t[-1]:.0f} ms")
    print("mean heard rate by SNR code 1..6 (behaviour totals):", h.round(3).tolist())
    print("heard trials per code 2..6, median over subjects:", np.median([tab[1:, HEARD_MIN:].sum(1) for tab in tabs.values()], 0).tolist())
    S = [strata(tab) for tab in tabs.values()]
    print(f"rating-matched effective n: median {np.median([x[1] for x in S]):.1f}, min {min(x[1] for x in S):.1f}; "
          f"unmatched median {np.median([x[2] for x in S]):.1f}; subjects below {MIN_OMEGA}: {sum(x[1] < MIN_OMEGA for x in S)}")
    G = Ts.mean(0)
    print(f"decoder polarity OK: top - no sound, 300-600 ms mean {m:.3f} (t = {z:.1f}); template peak {t[G.argmax()]:.0f} ms, "
          f"50% area latency in window {float(fal(G, t)):.0f} ms")
    sd0, tr = [], None                                   # raw (unfiltered, no baseline) no-sound trials: SD over time
    for sub in W:
        d = np.load(SERG / f"{sub}.npz")
        sd0.append(d["diag"][d["trialinfo"][:, 1].astype(int) == 1].std(0)); tr = np.round(d["time"] * 1000.0, 3)
    sd0 = np.interp(t, tr, np.mean(sd0, 0))
    k = (t >= -200) & (t <= 1200)
    print(f"gain check (label-free): the SD of raw no-sound trials runs from {sd0.min():.2f} to {sd0.max():.2f} over time and correlates "
          f"{np.corrcoef(sd0[k], G[k])[0, 1]:.2f} with the template: the per-time decoder's gain follows the top level's response (DESIGN 4)")
    k = (t >= WIN[0]) & (t <= WIN[1])
    rng = np.random.default_rng(SEED + 1)
    P = {s: dict(x=pool(w), t=t) for s, w in W.items()}
    lab = {s: pseudo_labels(tabs[s], len(P[s]["x"]), rng) for s in W}
    g = np.array([Ts[i] * 0 + G * max(float((Ts[i][k] * G[k]).sum() / (G[k] ** 2).sum()), 0.0) for i in range(len(Ts))])
    P = {s: dict(x=P[s]["x"] + g[i], t=t) for i, s in enumerate(W)}          # noise + the same template on every trial
    out = analyse(P, lab, tabs)
    st = out["primary"]
    print(f"PSEUDO-LABELS, noise + one template for all trials (pipeline check): {out['call']}, n {st['n']}, "
          f"rise {st['rise']['D']:+.1f} (SE {st['rise']['se']:.1f}) ms, fall {st['fall']['D']:+.1f} (SE {st['fall']['se']:.1f}) ms, "
          f"xcorr lag {out['secondary']['xcorr_lag_ms']['D']:+.1f} ms")
    if (HERE / "out" / "result.json").exists():
        raise RuntimeError("result.json already exists")
    print("inputs manifest:", "matches" if MANIFEST.exists() and MANIFEST.read_text() == manifest_text() else "MISSING OR STALE (python -I run.py manifest)")
    print("check OK: no trial's decoder output was paired with its rating")


def run():
    sys.path.insert(0, str(ROOT / "experiments" / "rules"))
    from evidence import require_sealed
    for f in FILES_SEALED:
        require_sealed(str(ROOT / f))
    if not json.load(open(HERE / "out" / "killtest.json"))["PASS"]:
        raise RuntimeError("kill test did not pass: no run")
    if (HERE / "out" / "result.json").exists():
        raise RuntimeError("out/result.json exists: refusing to overwrite")
    if manifest_text() != MANIFEST.read_text():
        raise RuntimeError("an input file differs from the sealed inputs_manifest.txt")
    W, tabs = load_all(True)
    polarity_behaviour(tabs)
    t = next(iter(W.values()))["t"]
    polarity_decoder(template(W), t)
    out = analyse(W, {s: (w["level"], w["rating"]) for s, w in W.items()}, tabs)
    out["verdict"] = out["call"]
    # descriptive, never part of a call: each weaker level against the top level, heard trials, no rating matching
    by = {}
    for L in WEAK:
        A, B, om = [], [], []
        for s, w in W.items():
            i, j = (w["level"] == L) & (w["rating"] >= HEARD_MIN), (w["level"] == TOP) & (w["rating"] >= HEARD_MIN)
            if i.sum() >= 10 and j.sum() >= 10:
                A.append(w["x"][i].mean(0)); B.append(w["x"][j].mean(0)); om.append(i.sum() * j.sum() / (i.sum() + j.sum()))
        if len(om) >= FLOOR:
            (r, rse), (f, fse) = jack(lambda x: flank(x, t), np.array(A), np.array(B), np.array(om, float))
            by[L] = dict(n=len(om), rise=r, rise_se=rse, fall=f, fall_se=fse)
    out["by_level_descriptive"] = by
    out["sha"] = {f: sha(ROOT / f) for f in FILES_SEALED}
    out["inputs_manifest_sha"] = sha(MANIFEST)
    out["reading"] = ("Times are decoder-output ms. The per-time decoder is trained on the top level, so its gain is fixed in time "
                      "and a delay of the brain response shows up roughly halved (DESIGN 4). LATER needs both flanks later; it does "
                      "not separate a single-trial delay from late activity that goes with the report (kill-test world SELLATE). "
                      "SHAPE is not a latency shift. BOUND bounds the output-space times only. DESIGN.md 5, 8.")
    (HERE / "out").mkdir(exist_ok=True)
    json.dump(out, open(HERE / "out" / "result.json", "w"), indent=1)
    print(out["verdict"], out["tags"], out["primary"])


if __name__ == "__main__":
    {"check": check, "run": run, "manifest": lambda: (MANIFEST.write_text(manifest_text()), print("wrote", MANIFEST, sha(MANIFEST)))}[sys.argv[1]]()
