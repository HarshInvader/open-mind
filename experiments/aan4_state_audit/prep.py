"""Round 25 #3: label-blind prep of the AAN4 raw EEG. One number per trial: the 160-260 ms amplitude over the paper's
15 central-parietal electrodes. DRAFT, not sealed.

    nice -n 20 .venv/bin/python -I experiments/aan4_state_audit/prep.py one 1     # one subject
    nice -n 20 .venv/bin/python -I experiments/aan4_state_audit/prep.py all       # all 52, 3 worker processes

BLIND: this file never reads an answer. From the behaviour log it reads only the columns `trial`, `cond` (0 threshold
tone, 1 clearly audible tone, 2 no tone) and `trigger` (the stimulus code sent to the EEG), through the text reader
of experiments/false_report_drift/run.py. The columns `aware`, `pressed`, `RT` and `gonogo` are never indexed.
Every rule below was fixed before any heard/unheard answer was joined to an EEG trial; none depends on an answer.

The pipeline is the authors' (Eklund, Gerdfeldter & Wiens 2019, Front Psychol 10:2083; scripts in AAN4_MNE.zip of
figshare 10.17045/sthlmuni.8281406, read as text). Source of each rule:
  1. Channels: 64 scalp + Nz (nose tip) + Cheek; EXG3-EXG8 dropped.          Preprocess_AAN4.py; paper "EEG Recording"
  2. Noisy channels: the authors' own list, spherical-spline interpolated.     bad_cha_AAN4.py; paper "Data Analysis"
  3. Blinks: the authors' own ICA solution and excluded components, applied    fif/icas/fpNN-ica.fif; paper (fastica,
     to the continuous data.                                                   M = 1.08 components removed)
  4. High-pass 1 Hz, Butterworth 4th order, two-pass.                          paper; Preprocess_AAN4.py (method='iir')
  5. Tone onset: the StimTracker audio code (48 tone, 32 no-tone trial) that   paper ("tone onset was indexed by a
     follows each trial's TTL; the first audio code (warm-up) is dropped.      Cedrus StimTracker"); trialfun_AAN4.py
  6. Epoch -100 to 1000 ms, baseline -100 to 0 ms.                             trialfun_AAN4.py; paper (-100 to 0)
  7. Rejected trials: the authors' own lists, made blind to trial type and     fif/bad_trials/fpNN.txt; paper ("blinded
     answer (0-based index into the 600 trials).                               to trial type ... and awareness ratings")
  8. Reference: nose tip (Nz). Low-pass 30 Hz (MNE default FIR). Baseline      Analysis_AAN4.py lines 64-66; paper
     again.                                                                    (nose reference)
  9. Amplitude: mean over 160 < t < 260 ms and over C3 C1 Cz C2 C4 CP3 CP1     paper "Event-Related Potential
     CPz CP2 CP4 P3 P1 Pz P2 P4.                                               Analysis"; Analysis_AAN4.py (`ch`, `n1`)
The authors apply steps 8-9 to condition averages; they are linear, so applying them to single trials gives the same
averages. Known departures: (a) current MNE (1.13), not the 2019 version; (b) in the spline interpolation Nz and
Cheek are left out (the 2019 montage gave the Nz channel the nasion position); (c) the 30 Hz filter runs on each
trial's 1.1 s epoch with edge padding.

Output: datasets/local/r25_aan4_eeg/prep/fpNN.npz (gitignored; derived trial data, not redistributed):
  amp (600,) uV   wave (600, 717) uV, 15-channel mean, -100..600 ms   keep (600,) bool   cond (600,) from the EEG codes
The .bdf files are untrusted: they are read with MNE only; nothing in the data directory is executed or imported.
"""
import hashlib, importlib.util, re, sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EEG = ROOT / "datasets" / "local" / "r25_aan4_eeg"
BDF = EEG / "bdf"
AUTH = EEG / "authors_scripts" / "AAN4_MNE"
PREP = EEG / "prep"
_sp = importlib.util.spec_from_file_location("false_report_drift_run", ROOT / "experiments" / "false_report_drift" / "run.py")
B = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(B)      # behaviour-log text reader (rows, LOGS, EXCLUDED)

SUBJECTS = [s for s in range(1, 54) if s not in B.EXCLUDED]              # 52: the paper's sample
CH15 = ["C3", "C1", "Cz", "C2", "C4", "CP3", "CP1", "CPz", "CP2", "CP4", "P3", "P1", "Pz", "P2", "P4"]
EXTRA = ["EXG3", "EXG4", "EXG5", "EXG6", "EXG7", "EXG8"]
TMIN, TMAX = -0.1, 1.0
WIN = (0.16, 0.26)                # strict inequalities, as in Analysis_AAN4.py
SAVE_TO = 0.6                     # the waveform is stored to 600 ms
TTL = {1024: (254, 48, 0), 2048: (253, 48, 1), 4096: (251, 32, 2)}       # EEG code: (log trigger, audio code, cond)
PAUSE = 32768
BLIND_COLS = ("trial", "cond", "trigger")


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def bad_channels():
    """The authors' list, parsed as text (the file is never imported): {subject: [names]}."""
    out = {}
    for m in re.finditer(r"(\d+):\s*\[([^\]]*)\]", (AUTH / "bad_cha_AAN4.py").read_text(encoding="ascii")):
        out[int(m.group(1))] = re.findall(r"'([A-Za-z0-9]+)'", m.group(2))
    if len(out) != 14:
        raise RuntimeError("bad_cha_AAN4.py: expected 14 subjects with interpolated channels")
    return out


def bad_trials(s):
    t = (AUTH / "bad_trials" / f"fp{s:02d}.txt").read_text(encoding="ascii").strip()
    bad = sorted({int(x) for x in t.split(",")}) if t else []
    if bad and not (0 <= bad[0] and bad[-1] < 600):
        raise RuntimeError(f"fp{s:02d}: rejected-trial index out of range")
    return bad


def design(s):
    """Stimulus codes only: cond and trigger for the 600 trials, in order. No answer column is indexed."""
    f = B.LOGS / f"fp{s:02d}" / f"AAN4_fp{s:02d}.txt"
    R = np.array([[int(x) for x in r] for r in B.rows(f, BLIND_COLS)])
    if list(R[:, 0]) != list(range(1, 601)):
        raise RuntimeError(f"fp{s:02d}: trial column is not 1..600")
    return R[:, 1], R[:, 2]


def prep(s):
    import mne
    mne.set_log_level("ERROR")
    out = PREP / f"fp{s:02d}.npz"
    if out.exists():
        return f"fp{s:02d}: already there"
    bdf = BDF / f"AAN4_fp{s:02d}.bdf"
    cond_log, trig_log = design(s)
    raw = mne.io.read_raw_bdf(bdf, preload=True)
    if raw.ch_names[-7:-1] != EXTRA or raw.ch_names[-1] != "Status" or raw.info["sfreq"] != 1024.0:
        raise RuntimeError(f"fp{s:02d}: unexpected channels or sampling rate")
    raw.drop_channels(EXTRA)                                                   # rule 1
    raw.set_channel_types({"Nz": "misc", "Cheek": "misc"})
    raw.set_montage(mne.channels.make_standard_montage("biosemi64"))
    bads = bad_channels().get(s, [])
    if bads:                                                                   # rule 2
        raw.info["bads"] = list(bads)
        raw.interpolate_bads(reset_bads=True)
    raw.set_channel_types({"Nz": "eeg", "Cheek": "eeg"})
    ica = mne.preprocessing.read_ica(AUTH / "icas" / f"fp{s:02d}-ica.fif")   # rule 3
    if ica.ch_names != raw.ch_names[:66]:
        raise RuntimeError(f"fp{s:02d}: ICA channels differ from the recording's")
    n_excl = len(set(int(i) for i in ica.exclude))
    ica.apply(raw)
    raw.drop_channels(["Cheek"])
    raw.filter(l_freq=1, h_freq=None, method="iir", iir_params=None, picks="eeg")   # rule 4

    ev = mne.find_events(raw, stim_channel="Status", min_duration=0.01)       # rule 5
    ev = ev[1:]                                                                # first audio code = sound warm-up
    codes = ev[:, 2]
    if set(codes) - set(TTL) - {32, 48, PAUSE}:
        raise RuntimeError(f"fp{s:02d}: unexpected EEG codes {sorted(set(codes))}")
    it = np.where(np.isin(codes, list(TTL)))[0]
    if len(it) != 600:
        raise RuntimeError(f"fp{s:02d}: {len(it)} trial TTLs, expected 600")
    if it[-1] + 1 >= len(codes):
        raise RuntimeError(f"fp{s:02d}: last TTL has no audio code")
    nxt = codes[it + 1]
    want = np.array([TTL[c] for c in codes[it]])
    if not np.array_equal(nxt, want[:, 1]):
        raise RuntimeError(f"fp{s:02d}: a TTL is not followed by its audio code")
    if not np.array_equal(want[:, 0], trig_log) or not np.array_equal(want[:, 2], cond_log):
        raise RuntimeError(f"fp{s:02d}: EEG stimulus codes do not match the log's trigger / cond columns")
    audio = ev[np.isin(codes, (32, 48))]
    if len(audio) != 600 or not np.array_equal(audio[:, 0], ev[it + 1, 0]):
        raise RuntimeError(f"fp{s:02d}: {len(audio)} audio codes, expected one per trial")
    delay = (audio[:, 0] - ev[it, 0]) / 1.024                                  # TTL to audio onset, ms

    ep = mne.Epochs(raw, audio, tmin=TMIN, tmax=TMAX, baseline=(None, 0.0), picks=CH15 + ["Nz"], preload=True)   # rule 6
    if len(ep) != 600:
        raise RuntimeError(f"fp{s:02d}: {len(ep)} epochs")
    X = ep.get_data(picks=CH15) - ep.get_data(picks=["Nz"])                    # rule 8: nose reference
    X = mne.filter.filter_data(X, 1024.0, None, 30.0, pad="edge")              # 30 Hz low-pass, MNE default FIR
    t = ep.times
    X = X - X[:, :, t <= 0].mean(-1, keepdims=True)                            # baseline -100..0 ms
    wave = X.mean(1) * 1e6                                                     # 15-channel mean, uV
    amp = wave[:, (t > WIN[0]) & (t < WIN[1])].mean(1)                         # rule 9
    keep = np.ones(600, bool); keep[bad_trials(s)] = False                     # rule 7
    PREP.mkdir(exist_ok=True)
    sv = t <= SAVE_TO + 1e-9
    np.savez_compressed(out, amp=amp, wave=wave[:, sv].astype(np.float32), times=t[sv], keep=keep, cond=want[:, 2],
                        n_interp=len(bads), n_ica_excluded=n_excl, delay_ms=delay, bdf_sha256=sha_file(bdf),
                        n_window_samples=int(((t > WIN[0]) & (t < WIN[1])).sum()))
    return (f"fp{s:02d}: kept {int(keep.sum())}/600; interpolated {len(bads)}; ICA components removed {n_excl}; "
            f"TTL-to-audio delay {delay.mean():.1f} ms (SD {delay.std():.1f}); amp SD over kept trials {amp[keep].std():.2f} uV")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["one"] and len(a) == 2:
        print(prep(int(a[1])))
    elif a == ["all"]:
        with Pool(3, maxtasksperchild=1) as pool:                              # at most 3 worker processes
            for msg in pool.imap(prep, SUBJECTS):
                print(msg, flush=True)
    else:
        raise SystemExit(__doc__)
