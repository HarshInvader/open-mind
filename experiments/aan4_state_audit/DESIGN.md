# Round 25 #3 (audit): how much of the auditory awareness negativity sits in slow state?

Status: DRAFT, 2026-12-08. Not sealed; pre-seal review done (Fable, 2026-12-08), fixes applied. Spec: `experiments/rules/round25_draft.md`, study 3. `run.py run` has not been run. No unshifted heard/unheard answer has been paired with an EEG trial; the real D_all, D_w and G have not been computed.

**Not blind in two ways.**
- The paper's heard − unheard negativity is public (−1.53 µV pooled, Table 2) and is used as the anchor, as the spec does. What is new is the estimator: the same contrast inside 1-minute strata.
- The kill test leaks a hint (section 6, "Shift leak"). It was read after the kill test ran; the only change after it is the joint label (coordinator ruling 1), which alters no interval and no single-bound call.

## 1. Claim audited
At an unchanged tone, the heard − unheard negativity at 160–260 ms marks awareness on that trial (Eklund, Gerdfeldter & Wiens 2019).

The flaw the audit tests: the tone level is fixed for the whole session and the heard rate drifts (round 25 anchors: block heard-rate variance 2.7 × binomial). An attentive stretch could give both more "heard" answers and a larger negativity in the same window. That part of the difference belongs to the stretch, not to the trial.

## 2. Rivals (stated first)
| Rival | Predicts |
|---|---|
| a. Trial-level: the negativity is larger on the trials that are heard | D_w = D_all; G = 0 |
| b. Slow state: stretches with more "heard" answers have a more negative window on every trial | D_w smaller than D_all; G > 0 |
| c. State faster than 1 minute | not separated by 16-tone strata; 8-tone strata are reported |
| d. Instruction (press if heard / press if not heard) | removed from both D_all and D_w by the instruction terms; strata lie inside blocks |
| e. Interaction: a trial-level effect that is larger in high-heard stretches (no additive state) | G > 0: G is the between-strata information share × (D_w − the between-strata slope), so a varying trial effect also moves it |

The spec's arithmetic says most of the difference must be trial-level. The audit asks for the share, with a bound of 0.30 µV (20%).

## 3. Data
- AAN4, 52 subjects, 600 trials each (480 threshold tones, 60 clearly audible, 60 no tone), six blocks, instruction alternating by block. CC BY 4.0. Files, sizes and hashes: `DATA.md`.
- Behaviour logs: `datasets/local/r25_aan4_logs/` (round 25 #1). Text reader `rows()` imported from `experiments/false_report_drift/run.py`, not copied.
- Raw EEG: 52 BioSemi recordings, fetched for this study.

## 4. Label-blind prep (`prep.py`)
Every rule was fixed before any answer was joined to EEG, and none uses an answer. `prep.py` reads only the log columns `trial`, `cond` and `trigger`. The pipeline is the authors' own; where the paper says a step was done by eye, the authors' published decision is used.

| Step | Rule | Source |
|---|---|---|
| Channels | 64 scalp + nose tip (Nz) + cheek; 6 unused channels dropped | `Preprocess_AAN4.py`; paper, "EEG Recording" |
| Noisy channels | the authors' list (14 subjects), spherical-spline interpolation | `bad_cha_AAN4.py`; paper, "Data Analysis" |
| Blinks | the authors' ICA solution and their excluded components | `fif/icas/fpNN-ica.fif`; paper (fastica) |
| High-pass | 1 Hz Butterworth, 4th order, two-pass | paper; `Preprocess_AAN4.py` |
| Tone onset | the StimTracker audio code after each trial's TTL (48 tone, 32 no-tone trial) | paper; `trialfun_AAN4.py` |
| Epoch, baseline | −100 to 1,000 ms; baseline −100 to 0 ms | `trialfun_AAN4.py`; paper |
| Rejected trials | the authors' lists (made blind to trial type and answer, by the paper) | `fif/bad_trials/fpNN.txt`; paper |
| Reference, low-pass | nose tip; 30 Hz (MNE default FIR); baseline again | `Analysis_AAN4.py` lines 64–66; paper |
| Amplitude | mean over 160 < t < 260 ms and C3 C1 Cz C2 C4 CP3 CP1 CPz CP2 CP4 P3 P1 Pz P2 P4 | paper, "Event-Related Potential Analysis"; `Analysis_AAN4.py` |

- The EEG stimulus codes are checked against the log's `trigger` and `cond` columns for all 600 trials of every subject. All 52 pass.
- Departures from the authors' run: current MNE (1.13); the nose and cheek channels are left out of the spline interpolation; the 30 Hz filter runs on single 1.1 s epochs (linear, so averages are the same up to edge handling).
- Label-free check (`run.py check`, `out/check.log`):
  - Rejected trials: 1,348, mean 25.92 per subject, 4.32%. The paper: 25.92 and 4.32%. One ICA component removed in 50 subjects, 2 in one, 3 in one: mean 1.06 here (paper: 1.08, which probably includes subject 50).
  - Amplitude by stimulus code (group mean, 95% interval): clearly audible −4.35 µV [−5.13, −3.57]; no tone −0.03 [−0.49, +0.44]; threshold tone −1.05 [−1.41, −0.70].
  - Single-trial SD inside strata: median 9.07 µV (6.61–12.47). The spec inferred 11.7.
  - SD of stratum means inside an instruction: median 2.48 µV; white noise alone gives 2.30. So slow amplitude drift is small after the 1 Hz filter and the baseline.

## 5. Measure and calls
Per subject, over kept threshold-tone trials (µV; the published negativity is negative):
- **D_all:** least-squares heard − unheard difference with one intercept per instruction.
- **D_w:** the same with one intercept per stratum. A stratum is a run of 16 consecutive threshold tones inside a block (20 trials, about 1 minute; 5 per block; rejected trials count toward the run).
- **G = D_w − D_all** = −(D_all − D_w). Positive means part of the negativity sits between strata.
- Subject eligible with ≥ 5 kept heard and ≥ 5 kept unheard threshold trials in each instruction. Floor: 40 subjects, else INCONCLUSIVE.
- Group: mean over subjects, two-sided 95% t-interval (spec rule 1). No ratio.

Calls, in this order (below the 40-subject floor: INCONCLUSIVE):
1. **NO-CONTRAST** unless the interval of D_all lies beyond −0.75 µV (upper bound < −0.75). No call on G.
2. **STATE-PART+BELOW-0.30** if G's lower bound > 0 and its upper bound < 0.30 µV (both hold; coordinator ruling 1).
3. **STATE-PART** if G's lower bound > 0.
4. **NO-STATE-PART-ABOVE-0.30** if G's upper bound < 0.30 µV.
5. **INCONCLUSIVE** otherwise.

D_w is reported with its interval. No-effect world (heard = unheard): NO-CONTRAST; it earns no claim.

## 6. Kill test (label-free; `killtest.py`)
- **Pseudo-answers:** each subject's own answer sequence over the 480 threshold tones, circularly shifted against the EEG by k trials, k drawn afresh in every study from 50..430. `run.shifted` refuses any smaller shift. The sequence keeps its heard count, its runs and its drift.
- **The planted wave:** the group clearly-audible-minus-no-tone wave (stimulus codes only; −4.32 µV in the window), scaled by 0.354 so that its window mean is the published −1.53 µV. The measure reads only the window mean.

| World | What is planted | Truth |
|---|---|---|
| TRIAL | the wave on every pseudo-heard trial | D_all = D_w = −1.53; G = 0 |
| STATE | a slow state S = the pseudo-answer sequence smoothed over the session (Gaussian, SD 40 threshold tones, about 2.5 min). The wave × 0.80 (−1.225 µV) on pseudo-heard trials, plus −10.73 µV per unit of S on every trial of the stretch, heard or not | D_all = −1.53; G = 0.30 |

- The two STATE numbers are solved, not simulated: the measure is linear, so its value on S alone, averaged over all 381 shifts and the subjects, fixes them.
- **Size of the planted state:** S has an SD of 0.070 in heard rate, so the state moves the window by 1.5 µV across ±1 SD. The spec's example was 1 µV across heard rates 0.3 and 0.6. The real answer sequences drift less than that example, so a 0.30 µV state part needs a strong state.

**Null-world arithmetic, stated before simulating** (`out/check.log`, written before the kill test; answers and EEG enter only as separate per-subject summaries):
- SE(G) = √(Σ σ²(1/I_w − 1/I_all)) ÷ 52 = **0.048 µV** with white noise inside strata, **0.051** with the measured spread of stratum means. Half-width 0.097–0.102. The spec's figures were 0.062 and 0.125 (it used 11.7 µV noise; measured 9.07). Information kept by the strata: median 0.888 (spec 0.886).
- G1: at G = 0 needs Ĝ < 0.198–0.203, z 3.9–4.2; minus the 0.025 whose lower bound is above 0 (joint label): **0.975**.
- G2: at G = 0.30 needs Ĝ > 0.097–0.102, z 3.9–4.2; minus the 0.025 whose upper bound is below 0.30 (joint label): **0.975** (the first build's arithmetic said 1.000 under the old call order).
- G3, G4: truth on the bound, **0.025** each.
- G5: SE(D_all) 0.130; needs D̂_all < −1.01, z 4.0: **1.000**. At the paper's real SE of 0.173: z 2.5, 0.994.

**Result.** Run twice on 2026-12-08 with the same seed, 1,000 studies per world, 1 process, 9 s each. A 20-study smoke run came first, for timing. Between the two runs only the call rule changed (joint label, coordinator ruling 1); no gate bound, world or estimator changed. The binding record is `out/killtest.json` / `.log` (second run); the first is kept as `out/killtest_v1_stateFirst.json` / `.log`.

| World | STATE-PART | NO-STATE-PART-ABOVE-0.30 | joint | INCONCLUSIVE | NO-CONTRAST | precondition met | mean G | spread of G | median half-width | mean D_all | mean D_w |
|---|---|---|---|---|---|---|---|---|---|---|---|
| TRIAL (G = 0) | 0.000 | **0.989** | 0.011 | 0.000 | 0.000 | 1.000 | −0.016 | 0.047 | 0.096 | −1.510 | −1.526 |
| STATE (G = 0.30) | **0.978** | 0.000 | 0.022 | 0.000 | 0.000 | 1.000 | +0.284 | 0.047 | 0.116 | −1.510 | −1.226 |

| Gate | Arithmetic | Measured | Result |
|---|---|---|---|
| G1. TRIAL called NO-STATE-PART-ABOVE-0.30 ≥ 0.80 | 0.975 | 0.989 | PASS |
| G2. STATE called STATE-PART ≥ 0.80 | 0.975 | 0.978 | PASS |
| G3. TRIAL called STATE-PART or joint ≤ 0.07 | 0.025 | 0.011 | PASS |
| G4. STATE called NO-STATE-PART-ABOVE-0.30 or joint ≤ 0.07 | 0.025 | 0.022 | PASS |
| G5. Precondition met ≥ 0.80 in both | 1.000 | 1.000 | PASS |

**Kill test: PASS.**

Notes on the result:
- Spread of G over studies 0.047 against the arithmetic's 0.048–0.051. Spread of D_all 0.127 against 0.130.
- All 52 subjects were eligible in every study.
- **The worlds sit 0.016 below their targets** (mean G −0.016 and +0.284). The shifted real EEG alone gives G = −0.016 and D_all = +0.020, with nothing planted. This helps G3 (the truth is 0.34 SE under the bound) and hurts G4.
- **Shift leak (a hint about the real answer; disclosed, not used).** Over all 480 circular shifts, D_all and D_w each sum to about zero. So the mean over the 381 far shifts equals minus the sum over the 99 near shifts (±49 trials, the real pairing among them), divided by 381. The measured far-shift means (G −0.016, D_all +0.020, D_w +0.004) say that near-shift D_all sums to about −7.6 µV and near-shift D_w to about −1.5 µV.
  - **How to read it (corrected by the pre-seal review):** a pure trial-level effect with drifting answers already gives a negative near-shift D_all sum, through answer autocorrelation. "Vanishes inside strata" is the algebra of stratum centring, not evidence. A planted-type state at G = 0.30 would give a far-shift D_all several times the measured +0.020, so if anything the hint leans toward a small G.
  - A behaviour-only autocorrelation calculation could turn the hint into a number. It has not been done and will not be done before the run.

**Limits of the kill test:**
- The planted effect is the same for every subject, so its intervals show sampling noise only. Real effects differ between subjects (paper: SE of D_all 0.173 against 0.130 here). Real power is budgeted at 1.3 × the kill-test SE, as in the spec (section 7).
- The planted state is built from the answers. A real state would drive the answers; the direction of cause does not matter to the estimator.
- The STATE world plants a state slower than a stratum. A state faster than 1 minute is not tested (rival c).
- The pseudo-answers do not depend on the EEG.

## 7. Floor and power
- Power at 1.3 × the kill-test SE (0.047 × 1.3 = 0.061, half-width 0.123): truth 0 → NO-STATE-PART 0.97; truth 0.30 → STATE-PART 0.998; truth 0.15 → with half-width 0.123 one bound always holds, so INCONCLUSIVE cannot occur; the calls split about a third each between STATE-PART, NO-STATE-PART-ABOVE-0.30 and the joint label.
- Precondition at the paper's SE: 0.994.

## 8. Outcomes and non-claims
- **STATE-PART:** part of the published negativity sits between 1-minute strata. The interval of G says how much.
  - Not claimed: that the negativity is an artefact. D_w, the part inside strata, is reported next to it.
  - Not claimed: that the slow part is attention. Any slow covariation of answer and amplitude gives it.
  - Not claimed: an additive slow state. A trial-level effect that is larger in high-heard stretches also gives G > 0 (rival e).
- **NO-STATE-PART-ABOVE-0.30:** less than 0.30 µV (20%) of the negativity sits between strata.
  - Not claimed: that the state part is zero, or that no faster state is involved (rival c).
  - A significantly negative G is also labelled NO-STATE-PART-ABOVE-0.30. That is literal; the interval is reported.
- **INCONCLUSIVE, NO-CONTRAST:** no claim. Estimates and intervals are reported.
- **If G's interval lies wholly inside (0, 0.30), the call is STATE-PART+BELOW-0.30**: the label states both (coordinator ruling, below).
- Secondaries, intervals only, never calls: D_w at 8- and 32-tone strata, and with one intercept per block. No other window, channel set, filter, stratum size or bound will be tried after the answers are read.
- One dataset, one lab, a report task. Prior art unverified (spec: none found).

## 9. Before sealing
1. `run.py check` passes (done; `out/check.log`).
2. `run.py manifest` writes `inputs_manifest.txt` (done: 210 files: `evidence.py`, the authors' bad-channel list, 52 logs, 52 prep files, 52 rejected-trial lists, 52 ICA files).
3. Independent pre-seal review (Fable, 2026-12-08): no code blocker. Wording fixes applied. Two text-only code fixes in `run.py` (the `reading` string defines the joint label; the `check` printout matches the joint rule) and one added guard (per-subject polarity: no tone < threshold < audible; all 52 pass). None changes kill-test results. `killtest.json` records no code hashes; the joint seal of all files is the binding.
4. The coordinator seals the files in `run.py` `FILES_SEALED` in `docs/prereg/HASHES.txt`: this file, `DATA.md`, `run.py`, `prep.py`, `killtest.py`, `fetch.py`, `out/killtest.json`, `inputs_manifest.txt`, and `experiments/false_report_drift/run.py`.
5. `run.py run` then refuses to start unless every hash is sealed, the kill test passed, the manifest matches, `out/result.json` does not exist, and each subject's heard and not-heard totals equal those used in the kill test. It checks answer polarity (heard rate: no tone < threshold < audible).

## 10. Judgement calls by the builder
- **The authors' own blind decisions are used** for noisy channels, blink components and rejected trials. The paper says these were made by eye; an automatic rule of ours would have been a new pipeline. For this, `AAN4_MNE.zip` and `AAN4_Python.zip` were fetched as well. Only scripts, lists and ICA files were written out. The authors' averages by awareness, in the same zip, were never written out or opened. The authors' per-subject amplitudes by awareness are also on disk in the behaviour zip (`AAN4_amps_prereg.csv`, `AAN4_amps_optimal.csv`); they were not opened, and will be used only after the run, as a declared check of D_all.
- **The plant is the group wave,** not each subject's own: 60 audible and 60 no-tone trials per subject give a wave with an SE of about 1.7 µV, against a group mean of −4.32.
- **The shift runs over the 480 threshold tones,** not over all 600 trials, so a pseudo-answer is always an answer to a threshold tone.
- **Precondition sign:** the spec says "|D_all|'s lower bound > 0.75". It is read as "upper bound of D_all < −0.75", the direction of the published negativity.
- **When both bounds hold:** joint label STATE-PART+BELOW-0.30 (coordinator ruling, below; the first build called STATE-PART first).
- **Slow state:** Gaussian smoothing with SD 40 tones. The spec fixes only "a planted slow state" and G = 0.30.
- **Eligibility** (≥ 5 per cell, floor 40) is the builder's; the spec names none.

## Coordinator rulings (2026-12-08, before review and sealing)
1. **Both bounds hold → joint label STATE-PART+BELOW-0.30.** The first build called STATE-PART first, which drops the "below 0.30" half of what the interval shows. Following the project rule that a label states only and all of what the interval shows (as in `after_loud`), the joint label is used. In the kill test it counts as a wrong call in both G3 and G4, which is the cautious choice. The change was made because the first rule left out part of what the interval shows, not because of the shift-leak hint. The joint label is the neutral choice under that hint.
   - The kill test was rerun once with this change (same seed): G1 0.989, G2 0.978, G3 0.011, G4 0.022, G5 1.000. **PASS.** The first record is kept as `out/killtest_v1_stateFirst.json` and `.log`. Its gate values were the same except that the joint cases were counted as STATE-PART.
2. **Shift leak: accepted and disclosed.** The hint is a fixed number, not computed further (see section 6 for how to read it). The measure, strata, bounds and calls were fixed in `experiments/rules/round25_draft.md`, committed before any EEG was downloaded. Nothing in the measure or the bounds was changed after the hint was seen; the call-order change above is neutral or cautious with respect to it. The worlds' −0.016 offset (shifted real EEG has a small non-zero G) is the same structure. It is reported, and helps G3 and hurts G4 by that amount.
