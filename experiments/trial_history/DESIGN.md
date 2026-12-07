**STATUS: DROPPED before sealing (2026-12-07T20:45Z). Kill test FAIL: detection 0.78 at 3.2 µV (an upper bound) and 0.55–0.57 at 2.4 µV for a 25% history modulation (gate ≥ 0.80); false calls 0.053–0.056 (gate ≤ 0.05). Dropped per the rules, no re-cut. No seen/unseen code was read.**

# Round 21 #2: does the late (320–600 ms) Pz positivity on seen trials depend on the previous trial? (DESIGN DRAFT, not sealed)

Status: draft, 2026-12-08. Fable round 21, ranked second. **Kill test: FAIL (section 6). Not ready to seal; a coordinator ruling is needed (section 10).** No answer (124/125) has been read or paired with any EEG trial; `run.py run` has not been run.

## 1. Question
In ds006171 (Melcón et al. 2024, no-cue task, near-threshold lateral Gabors, CC0), is the seen-trial positivity at Pz, 320–600 ms, larger or smaller when the previous trial was reported "not seen" than when it was reported "seen"?

## 2. Rivals (stated first)
| Rival | Predicts for the positivity after "not seen" vs after "seen" |
|---|---|
| a. Fixed signature of ignition | no difference: within ±25% of the positivity |
| b. Context updating / surprise | larger after "not seen", growing with the length of the "not seen" run |
| c. Slow state with graded selection | larger after "seen"; the **next** trial's report predicts it equally (symmetric in time) |
| d. Contrast: the adaptive procedure lowers contrast after "seen" | smaller after "seen", through contrast alone |
| e. General carry-over: the previous trial's late potentials leak into this trial's baseline | a history difference on **every** trial, seen or not; not a change of the positivity |
| f. Session drift plus streaks, or autocorrelated noise | a spurious difference, or too-small error bars |

Rival e is not hypothetical. Label-free, over consecutive kept trials of any type, the late Pz amplitude of trial *t* falls by 0.085 µV per µV of trial *t* − 1's (30 subjects, t = −4.5). With a 3.2 µV positivity that alone makes seen trials about 0.27 µV larger after "not seen". It would read as rival b.

## 3. Data (label-blind, on disk)
- Epochs: `tg_jitter_audit/out/prep_eog/sub-*.npz`: 64 Hz, −200 to 987 ms, baseline −200 to 0, round 19 rejection rules. Trial *i* is the *i*-th stimulus row of `events.tsv` (`run.py check` asserts code and contrast for all 35 subjects).
- 400 trials per subject: 360 Gabor, 40 catch. Median onset-to-onset interval 2.3–2.9 s. The previous response ends at least 1.2 s before the next Gabor.
- Reports: the next 124/125 after each stimulus (Gabor and catch), read **only** in `run.py run`.
- Blinding hazard, stated: contrast is adaptive, so the sign of a contrast step encodes the previous answer. No code uses contrast steps; contrast enters only as the current trial's covariate.

## 4. Primary measure
**History cells** (previous trial = the stimulus trial just before in file order, kept or not):
- after "seen": previous Gabor reported seen;
- after "not seen": previous Gabor reported unseen, **or** previous catch trial correctly rejected (pooled for the primary; split in secondary 3).
- No cell: first trial, previous trial more than 10 s earlier (a break; 2–11 per subject), previous trial without a report, or a previous false alarm (about 0–1 per subject).

**Model**, one ordinary least-squares fit per subject, over kept Gabor trials with a contrast, a report and a history cell:

Pz mean 320–600 ms = seen + hist + **seen × hist** + side + ln contrast (centred within hemifield) + seen × ln contrast + ln onset-to-onset interval + ln response-to-stimulus interval + HEOG + VEOG (same window) + Pz mean 0–100 ms + 2 session-drift cosines.

- seen = ±0.5; hist = +0.5 after "not seen", −0.5 after "seen".
- **Primary: DI = the seen × hist coefficient** = (after-"not seen" − after-"seen" on seen trials) − (the same on unseen trials), in µV.
- **Positivity P** = the seen coefficient (seen − unseen at matched covariates). **Modulation M = DI / P.**
- Amplitudes are clipped at the subject's median ± 3 robust SD (label-free).
- Group: precision-weighted mean over subjects (weights 1/SE² from the fit), two-sided sign-flip test (10,000 flips), bootstrap CIs (10,000). Seed 20261211.

Why this measure:
- **Screen.** The report screen (onset about 300–330 ms, catch-trial VEP peak 409 ms) is physically the same in every cell, so an additive screen response cancels in any history difference. It does **not** cancel if history changes the screen response itself (arousal or attention after a seen trial), or the baseline. Both would appear on unseen trials too, which carry the same screen and no positivity. DI subtracts the unseen-trial history effect, so the screen cancels twice: once across history cells, once across seen and unseen. P is seen − unseen for the same reason: the raw seen amplitude contains the screen VEP and cannot be the denominator.
  - Assumptions that remain: the screen delay does not depend on the previous report (no screen trigger exists to check), and history does not change the screen response differently on seen and unseen trials.
- **Carry-over and baseline (rival e)** are common to seen and unseen trials and cancel in DI. The history effect on seen trials alone is the measure this design rejects: with a 0.6 µV general carry-over and no modulation it is "significant" in 83% of kill-test runs.
- **Contrast (rival d)** is modelled within hemifield, with its own slope on seen trials. Contrast steps are small (median |Δ ln c| about 0.03, against a spread of 0.11–0.27), so the cells overlap almost fully. The matched gap is reported; a fit without contrast terms is secondary 5.
- **Response-time carry-over and inter-trial interval:** the two interval covariates.
- **Noise:** the 0–100 ms Pz level (before any awareness effect) absorbs slow drift between baseline and window; it cuts trial variance by about 21% (label-free). Weighted null SD of DI: 0.27 µV.
- Cost, stated: DI has twice the variance of the seen-only effect.

## 5. Calls
"Significant": two-sided p < 0.05 **and** the 95% CI excludes 0.
- **MORE-AFTER-NO** (rival b): DI significant and > 0.
- **MORE-AFTER-SEEN** (rival c): DI significant and < 0.
- **FIXED** (rival a): DI not significant, P's 95% CI above 0, and the **90% CI of M inside (−0.25, +0.25)**.
- **INCONCLUSIVE:** anything else, or fewer than 24 eligible subjects.

Tags on a directional call, fixed in advance:
- "circular-shift placebo not passed": the real report sequence is shifted by ≥ 50 Gabor trials against the EEG 2,000 times; tag if DI's shift p ≥ 0.05 (rival f).
- "symmetric in time": the same model with the **next** trial's report gives a significant DI of the same sign (rival c, not the previous trial).
- "history effect on seen trials alone not significant".
- "significant but within ±25%".
- Any call: "general carry-over present" if the unseen-trial history effect is significant.

## 6. Kill test (label-free, `killtest.py`; run once, 2,000 runs, 5.6 min, 1 process)
Pseudo-reports at each subject's real hit, miss, correct-rejection and false-alarm counts. A positivity of A µV (subject spread 40%) is added to pseudo-seen trials. Gates fixed before the run: false directional calls ≤ 0.05; detection ≥ 0.80.

| World | A = 3.2 µV | A = 2.4 µV | Gate |
|---|---|---|---|
| NULL (random reports, no modulation): false calls | 0.055 | 0.055 | ≤ 0.05 **missed** |
| SHIFT-NULL (streaky reports, shifted ≥ 50 trials): false calls | 0.053 | 0.054 | ≤ 0.05 **missed** |
| CARRY-NULL (every trial 0.6 µV lower after "seen"): false calls | 0.054 | 0.056 | ≤ 0.05 **missed** |
| MOD+ (cells differ by 25% of A: 0.8 / 0.6 µV): detection | 0.787 | 0.571 | ≥ 0.80 **missed** |
| MOD− (same, opposite sign): detection | 0.780 | 0.549 | ≥ 0.80 **missed** |
| MID+ (cells differ by 37.5%), reported | 0.978 | 0.864 | – |
| WIDE+ (cells at +25% and −25%: differ by 50%), reported | 1.000 | 0.978 | – |
| NULL called FIXED, reported | 0.769 | 0.426 | – |
| MOD± called FIXED (a true 25% difference missed as "fixed"), reported | 0.054–0.059 | 0.055–0.057 | – |

**Kill test: FAIL.**
- **Power.** A 25% difference between cells is detected in 0.78 (3.2 µV) and 0.56 (2.4 µV) of runs. The gate is met only from about 27% (3.2 µV) or about 35% (2.4 µV).
- **False calls** are at the nominal 5% (0.053–0.056; Monte Carlo SE 0.005), not below it. A two-sided 5% test cannot sit reliably under a 0.05 gate.
- SHIFT-NULL sequences: a trial is pseudo-seen when its own late amplitude (weight 0.27) plus an AR(1) state (ρ 0.9, weight 0.45) plus noise is in the top hit-rate share; lag-1 autocorrelation of reports 0.11. Shifted, they keep streaks but not alignment.
- **AMP-LINKED (reported, unshifted, nothing planted):** the same labels left aligned, so the real EEG carry-over is tied to pseudo-history. Unseen-trial history effect +0.29 µV (the predicted size); the seen-only effect is significant in 31% of runs; **DI stays at 0.000 with 4.8% directional calls.** This is the evidence for DI over the seen-only measure.

Limits of the kill test:
- Pseudo-history is independent of contrast, so the contrast terms are not stress-tested. Building a realistic link needs contrast steps, which encode the answers.
- The planted positivity is a constant per trial with no latency or shape. Real single-trial spread is only what the mixed real trials carry.
- The streak strength of real reports is unknown label-free; 0.11 is an assumption.

## 7. Floor and fallbacks (stated in advance)
- Subject eligibility: ≥ 100 kept Gabor trials (label-free; 30 of 35 pass); each of the four seen × history cells ≥ 12 trials (median in the kill test about 60–80).
- Floor: ≥ 24 eligible subjects, else INCONCLUSIVE. No rule is relaxed to reach it.
- Secondaries, reported whatever the call, never replacing the primary:
  1. History effect on seen trials alone and on unseen trials alone.
  2. Future control (next trial's report) and the circular-shift placebo.
  3. Three cells: after unseen Gabor vs after seen; after catch CR minus after unseen (needs ≥ 5 trials after a CR in each class).
  4. Run length: slope of the positivity per extra consecutive "not seen" report (1, 2, 3+). **Not powered**: about half the after-"not seen" trials have run 1. Reported with its CI only; no call.
  5. Fits without contrast terms, without drift terms, without the 0–100 ms covariate; unweighted group mean; matched ln-contrast gap; cell counts.
- No other window, channel, model term or bound will be tried after the answers are read.

## 8. What each outcome means, and what we will not claim
- **MORE-AFTER-NO:** the late positivity tracks what was expected, not only what was seen. We will not call it "surprise" unless the run-length slope has the same sign, and never if tagged "symmetric in time".
- **MORE-AFTER-SEEN:** fits slow state with graded selection. We will not claim a previous-trial effect if the future control is tagged.
- **FIXED:** a bound, "any history modulation is under 25% of the positivity", not identity. At a 2.4 µV positivity this call is reached in only 43% of true-null runs.
- **INCONCLUSIVE:** no claim; estimates and CIs are reported. This is the likeliest outcome if the modulation is 25% or less.
- In all cases:
  - a latency shift of the positivity is not separable from an amplitude change in a window mean;
  - one dataset, one lab, a report task; delayed report with randomised answer positions, so response repetition is not a rival but the result may not carry to speeded tasks;
  - weighted means lean on low-noise subjects.
- Prior art (search summaries only, **unverified**): oddball sequence effects on the P300 (Gonsalvez & Polich 2002; Sommer 1998). To read before sealing.

## 9. Sealing (not yet)
Files (`run.py` `FILES_SEALED`): this file, `run.py`, `killtest.py`, `ds006171_r/killtest.py`, `tg_jitter_audit/prep_tg.py`, `ds006171_van/prep.py`, `inputs_manifest.txt` (sha256 of every `prep_eog/*.npz`, every events TSV and `rules/evidence.py`; draft written). `run.py run` requires every file's current hash in `docs/prereg/HASHES.txt`, recomputes the manifest, refuses to overwrite `out/result.json`, and asserts that each subject's hit, miss, CR and FA totals equal `counts()` (answer polarity) before measuring.

## 10. Open, for the coordinator
1. **Power.** Options, none applied:
   - (i) drop the study;
   - (ii) seal as a bound study: state that only differences ≥ about 35% of the positivity are detectable, and that FIXED is reachable only if the positivity is near 3.2 µV;
   - (iii) rule that "±25%" means cells at +25% and −25% (WIDE+: detection 1.00 and 0.98). The round 21 power estimate used the narrower reading (0.8 µV at 3.2 µV), so this would be a change of spec.
2. **False-call gate.** Lower the test level (for example p < 0.04) so nominal false calls sit under 0.05. This costs about 3 points of detection and needs one more kill-test run.
3. The seen-only measure has more power (0.96 and 0.80 for a 25% difference) but is not offered: the measured carry-over makes it false-positive.
