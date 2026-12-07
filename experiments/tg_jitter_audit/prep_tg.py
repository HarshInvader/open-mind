"""Round 20 #3 (TG square vs latency jitter, ds006171 no-cue): label-blind re-epoching. DRAFT, not sealed.

    python -I prep_tg.py SUB [SUB ...]   # -> out/prep/<sub>.npz
    python -I prep_tg.py all
    python -I prep_tg.py screen          # label-free: catch-trial grand average, to locate the report-screen VEP

Rules are ds006171_van/prep.py's, unchanged (photodiode timing, 0.1-30 Hz zero-phase FIR, label-blind bad-channel
interpolation, average reference, ROI p-p 150 uV, VEOG p-p 80 uV and HEOG step 20 uV over -100..400 ms), except:
- epoch -200..1000 ms (baseline -200..0), all 128 EEG channels, resampled to 64 Hz;
- VEOG p-p is also stored over 400..1000 ms (`veog_pp_late`; reported, the rejection rule is not changed here);
- the time of the next response event (124 or 125, merged: identity is never stored) before the next stimulus is
  stored as `resp_t` (s after the photodiode), NaN if none.
Downloaded BDFs are untrusted data, read with MNE only.
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "ds006171_van"))
import prep as V          # constants and helpers reused unchanged

OUT = HERE / "out" / ("prep_eog" if "--eog" in sys.argv else "prep")
EOG = "--eog" in sys.argv          # round 21 #1: also store the VEOG and HEOG waveforms
TMIN, TMAX, SF_OUT = -0.2, 1.0, 64
RESP = (124, 125)


def prep(sub):
    import csv
    import mne
    mne.set_log_level("ERROR")
    eeg = V.RAW / sub / "eeg"
    raw = mne.io.read_raw_bdf(eeg / f"{sub}_task-nocue_eeg.bdf", preload=False)
    names = [r["name"] for r in csv.DictReader(open(eeg / f"{sub}_task-nocue_channels.tsv"), delimiter="\t")]
    if len(raw.ch_names) == 272:
        unused = [c for c in raw.ch_names if c[0] in "EFGH" and c[1:].isdigit()]
        seg = raw.get_data(picks=unused, start=0, stop=int(10 * raw.info["sfreq"]))
        assert float(seg.std(axis=1).max()) * 1e6 < 1.0, (sub, "bank E-H not empty")
        raw.drop_channels(unused)
    assert len(names) == len(raw.ch_names), (sub, len(names), len(raw.ch_names))
    ev = mne.find_events(raw, stim_channel="Status", shortest_event=1, initial_event=True)
    raw.rename_channels(dict(zip(raw.ch_names, names)))
    ev[:, 2] &= 0xFF
    fs = raw.info["sfreq"]
    pd = ev[ev[:, 2] == V.PD, 0]
    stim_s = ev[np.isin(ev[:, 2], list(V.STIM)), 0]
    resp_s = ev[np.isin(ev[:, 2], RESP), 0]                   # merged: which of 124/125 is never read
    trials = []
    for s, _, code in ev:
        if code in V.STIM:
            nxt = pd[(pd > s) & (pd <= s + V.PD_MAX * fs)]
            p = int(nxt[0]) if len(nxt) else -1
            nstim = stim_s[stim_s > s]
            lim = nstim[0] if len(nstim) else np.inf
            r = resp_s[(resp_s > s) & (resp_s < lim)]
            trials.append((s, code, p, (r[0] - p) / fs if (len(r) and p >= 0) else np.nan))
    tsv = V.events_tsv(sub)
    con = []
    for s, code, _, _ in trials:
        hit = [c for (o, k, c) in tsv if k == code and abs(o - s / fs) < 0.005]
        con.append(hit[0] if len(hit) == 1 else np.nan)
    eeg_names = names[:128]
    raw.pick(eeg_names + ["VEOG1", "VEOG2", "HEOG1", "HEOG2"]).load_data()
    raw.set_channel_types({c: "eog" for c in ("VEOG1", "VEOG2", "HEOG1", "HEOG2")})
    pos = {r["name"]: [float(r["x"]), float(r["y"]), float(r["z"])]
           for r in csv.DictReader(open(eeg / f"{sub}_electrodes.tsv"), delimiter="\t") if r["name"] in eeg_names}
    raw.set_montage(mne.channels.make_dig_montage(ch_pos={k: np.array(v) / (1000.0 if max(map(abs, v)) > 1 else 1.0)
                                                          for k, v in pos.items()}, coord_frame="head"), on_missing="ignore")
    raw.filter(V.L_FREQ, V.H_FREQ, picks=["eeg", "eog"], method="fir", phase="zero", n_jobs=1)
    x = raw.get_data(picks="eeg") * 1e6
    nwin = x.shape[1] // int(fs)
    pp = np.median(np.ptp(x[:, :nwin * int(fs)].reshape(x.shape[0], nwin, int(fs)), axis=2), axis=1)
    bad = [eeg_names[i] for i in np.where(pp > V.BAD_CH * np.median(pp))[0]]
    raw.info["bads"] = bad
    if bad:
        raw.interpolate_bads(reset_bads=True)
    raw.set_eeg_reference("average", projection=False)
    ok_pd = np.array([p >= 0 for _, _, p, _ in trials])
    evs = np.c_[np.array([p for _, _, p, _ in trials])[ok_pd], np.zeros(int(ok_pd.sum()), int),
                np.array([c for _, c, _, _ in trials])[ok_pd]]
    ep = mne.Epochs(raw, evs, tmin=TMIN, tmax=TMAX, baseline=(TMIN, 0), preload=True, reject=None, flat=None,
                    event_repeated="drop")
    kept_rows = np.where(ok_pd)[0][ep.selection]              # trial rows that survived event_repeated="drop"
    ep.resample(SF_OUT)
    t = ep.times
    d = ep.get_data(units={"eeg": "uV", "eog": "uV"})
    ix = {c: i for i, c in enumerate(ep.ch_names)}
    heog = d[:, ix["HEOG1"], :] - d[:, ix["HEOG2"], :]
    veog = d[:, ix["VEOG1"], :] - d[:, ix["VEOG2"], :]
    w = (t >= V.REJ_WIN[0]) & (t <= V.REJ_WIN[1])
    roi = [ix[c] for pr in V.PAIRS for c in pr]
    rej_roi = np.ptp(d[:, roi, :][:, :, w], axis=2).max(axis=1) > V.ROI_PP
    rej_veog = np.ptp(veog[:, w], axis=1) > V.VEOG_PP
    rej_heog = V.step(heog[:, w], SF_OUT) > V.HEOG_STEP
    keep = ~(rej_roi | rej_veog | rej_heog)
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT / f"{sub}.npz", X=d[:, :128, :].astype(np.float32), ch=np.array(ep.ch_names[:128]), times=t,
                        code=ep.events[:, 2], side=np.array([V.STIM[c] for c in ep.events[:, 2]]),
                        contrast=np.array(con)[kept_rows], resp_t=np.array([trials[i][3] for i in kept_rows]),
                        keep=keep, rej_roi=rej_roi, rej_veog=rej_veog, rej_heog=rej_heog,
                        veog_pp_late=np.ptp(veog[:, t >= 0.4], axis=1), bad=np.array(bad, dtype=str),
                        n_no_pd=int((~ok_pd).sum()),
                        **({"veog": veog.astype(np.float32), "heog": heog.astype(np.float32)} if EOG else {}))
    print(f"{sub}: trials {len(trials)}, kept {int(keep.sum())}/{len(keep)}, bad {len(bad)}", flush=True)


def screen():
    """Label-free: grand-average catch-trial (31/32, kept) waveform at occipital/parietal sites. No Gabor is shown on
    catch trials, so a visual evoked response between 250 and 450 ms locates the report-screen onset."""
    occ = ["O1", "Oz", "O2", "PO7", "PO8", "POz"]
    W = []
    for f in sorted(OUT.glob("sub-*.npz")):
        z = np.load(f)
        k = z["keep"] & np.isin(z["code"], (31, 32))
        if k.sum() < 5:                                       # too few kept catch trials (e.g. sub-01)
            continue
        ch = list(z["ch"]); sel = [ch.index(c) for c in occ if c in ch]
        W.append(z["X"][k][:, sel, :].mean(axis=(0, 1)))
    W = np.array(W); t = z["times"]
    print(f"{len(W)} subjects with >= 5 kept catch trials; sites {occ}")
    m = W.mean(axis=0); se = W.std(axis=0, ddof=1) / np.sqrt(len(W))
    for ti, mi, si in zip(t, m, se):
        if 0.0 <= ti <= 0.7:
            print(f"{ti * 1000:6.0f} ms  {mi:+6.2f} uV  (SE {si:.2f})")


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--eog"]
    if a == ["screen"]:
        screen()
    else:
        for s in (V.subjects() if a == ["all"] else a):
            if not (OUT / f"{s}.npz").exists():
                prep(s)
