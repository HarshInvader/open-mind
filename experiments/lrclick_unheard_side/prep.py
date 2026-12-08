"""Round 25 #4: label-blind prep of the LRclick EEG. DRAFT, not sealed.

    nice -n 20 .venv/bin/python -I experiments/lrclick_unheard_side/prep.py one 1     # one subject
    nice -n 20 .venv/bin/python -I experiments/lrclick_unheard_side/prep.py all       # all 28, 2 worker processes

BLIND: of each event only the numeric `value` is read from events.tsv, and it is collapsed at once to the side
(1-4 left, 5-8 right, 9-12 catch). The awareness / accuracy parts of the code are never stored, counted or used.
The recordings are read with MNE's BrainVision reader with annotations ignored (the .vmrk descriptions are not used).
Every rule is DESIGN.md section 5.1, fixed before any AUC was computed; none depends on an answer.

Output: datasets/local/r25_lrclick/prep/sub-NN.npz (gitignored; derived trial data, not redistributed):
  X (800, 64, 180) float32 uV, -100..600 ms at 256 Hz   side (800,) 0 left / 1 right / 2 catch   keep (800,) bool
  ch, times, bads, n_reject, eog_beta, ok, why
The data directory is untrusted: nothing in it is executed or imported.
"""
import csv, hashlib, sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "datasets" / "local" / "r25_lrclick"
BIDS = DATA / "bids"
PREP = DATA / "prep"
SUBJECTS = list(range(1, 29))
TMIN, TMAX = -0.1, 0.6
PTP_UV, CH_FRAC, SD_HI, SD_LO, MAX_BAD, MIN_KEPT = 150.0, 0.15, 3.0, 0.2, 6, 400


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def events(s):
    """(sample, side) for the 800 trials. Only `value`, `onset` and `sample` are read; value is collapsed to side here."""
    f = BIDS / f"sub-{s:02d}" / "eeg" / f"sub-{s:02d}_task-LRClick_events.tsv"
    samp, side = [], []
    with open(f, encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            v = int(r["value"])
            if not 1 <= v <= 12:
                raise RuntimeError(f"sub-{s:02d}: unexpected event value")
            if abs(float(r["onset"]) * 256.0 - int(r["sample"])) > 1.0:
                raise RuntimeError(f"sub-{s:02d}: onset and sample disagree")
            samp.append(int(r["sample"])); side.append(0 if v <= 4 else 1 if v <= 8 else 2)
    samp, side = np.array(samp), np.array(side)
    if len(side) != 800 or (np.bincount(side, minlength=3) != [360, 360, 80]).any() or (np.diff(samp) <= 0).any():
        raise RuntimeError(f"sub-{s:02d}: expected 800 ordered events, 360 left / 360 right / 80 catch; got {np.bincount(side)}")
    return samp, side


def epoch(data, samp, n0, n1):
    return np.stack([data[:, i - n0:i + n1] for i in samp])


def eog_beta(d, e, m):
    """One coefficient per channel, fitted on the samples inside the trial epochs only (means removed)."""
    dd = d[:, m] - d[:, m].mean(1, keepdims=True); ee = e[m] - e[m].mean()
    return dd @ ee / (ee @ ee)


def prep(s):
    import mne
    mne.set_log_level("ERROR")
    out = PREP / f"sub-{s:02d}.npz"
    if out.exists():
        return f"sub-{s:02d}: already there"
    vhdr = BIDS / f"sub-{s:02d}" / "eeg" / f"sub-{s:02d}_task-LRClick_eeg.vhdr"
    samp, side = events(s)
    raw = mne.io.read_raw_brainvision(vhdr, preload=True, ignore_marker_types=True)
    raw.set_annotations(None)                                                  # marker descriptions are not used
    if len(raw.ch_names) != 66 or raw.ch_names[-2:] != ["MyNas", "eog"] or raw.info["sfreq"] != 256.0:
        raise RuntimeError(f"sub-{s:02d}: unexpected channels or sampling rate")
    raw.drop_channels(["MyNas"])                                               # rule 1
    raw.set_channel_types({c: "eeg" for c in raw.ch_names})
    scalp = raw.ch_names[:64]
    raw.filter(l_freq=1, h_freq=None, method="iir", iir_params=None, picks="all")      # rule 2
    raw.filter(l_freq=None, h_freq=30, picks="all")
    sf = 256.0
    n0, n1 = int(round(-TMIN * sf)), int(round(TMAX * sf)) + 1
    times = np.arange(-n0, n1) / sf
    inep = np.zeros(raw.n_times, bool)                                         # samples inside the 800 epochs (amendment 2)
    for i in samp:
        inep[i - n0:i + n1] = True

    d = raw.get_data(picks=scalp) * 1e6                                        # rule 4: bad channels
    med = np.median(d, 0)
    d = d - med
    e0 = raw.get_data(picks=[64])[0] * 1e6 - med                               # provisional blink regression (amendment 1)
    d -= eog_beta(d, e0, inep)[:, None] * e0[None, :]
    E = epoch(d, samp, n0, n1)
    sd = E.std(axis=(0, 2))
    ptp = E.max(2) - E.min(2)
    bad = (sd > SD_HI * np.median(sd)) | (sd < SD_LO * np.median(sd)) | ((ptp > PTP_UV).mean(0) > CH_FRAC)
    bads = [c for c, b in zip(scalp, bad) if b]
    del d, E
    ok, why = True, ""
    if len(bads) > MAX_BAD:
        ok, why = False, f"{len(bads)} bad channels > {MAX_BAD}"
    raw.set_channel_types({"eog": "eog"})
    raw.set_montage(mne.channels.make_standard_montage("biosemi64"))
    if bads:
        raw.info["bads"] = list(bads)
        raw.interpolate_bads(reset_bads=True)

    d = raw.get_data(picks=scalp) * 1e6
    eog = raw.get_data(picks=[64])[0] * 1e6
    avg = d.mean(0)                                                            # rule 5: average reference
    d -= avg; eog = eog - avg
    beta = eog_beta(d, eog, inep)                                              # rule 6: EOG regression
    d -= beta[:, None] * eog[None, :]
    X = epoch(d, samp, n0, n1)                                                 # rule 7
    X -= X[:, :, times <= 0].mean(-1, keepdims=True)
    ptp = (X.max(2) - X.min(2)).max(1)                                         # rule 8
    keep = ptp <= PTP_UV
    nclick = int(keep[side < 2].sum())
    if ok and nclick < MIN_KEPT:                                               # rule 9
        ok, why = False, f"kept click trials {nclick} < {MIN_KEPT}"
    PREP.mkdir(exist_ok=True)
    np.savez_compressed(out, X=X.astype(np.float32), side=side, keep=keep, ch=np.array(scalp), times=times,
                        bads=np.array(bads, dtype=str), n_reject=int((~keep).sum()), eog_beta=beta, ok=ok, why=why,
                        eeg_sha256=sha_file(vhdr.with_suffix(".eeg")))
    return (f"sub-{s:02d}: bad channels {bads}; kept {int(keep.sum())}/800 (click {nclick}/720, left "
            f"{int(keep[side == 0].sum())}, right {int(keep[side == 1].sum())}); {'ok' if ok else 'EXCLUDED: ' + why}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["one"] and len(a) == 2:
        print(prep(int(a[1])))
    elif a == ["all"]:
        with Pool(2, maxtasksperchild=1) as pool:                              # at most 2 worker processes
            for msg in pool.imap(prep, SUBJECTS):
                print(msg, flush=True)
    else:
        raise SystemExit(__doc__)
