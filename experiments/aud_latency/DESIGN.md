**STATUS: DROPPED before sealing (2026-12-07T21:35Z). Kill test FAIL: a 40 ms brain delay is called LATER in only 0.52 of runs (gate ≥ 0.80), because the decoder is trained on the top level and shows a delay at about half size. Gating instead on the output-shift world (0.90) would be a re-cut. No audibility-by-level output was read.**

# Round 21 #5: is the late auditory response later for weaker sounds that were still heard? (DESIGN DRAFT, not sealed)

Status: draft, 2026-12-08. Fable round 21, ranked fifth. **The kill test FAILED its detection gate (0.52 against 0.80 for a 40 ms delay). Recommendation: DROP before sealing, no re-cut.** `run.py run` has not been run. No trial's decoder output has been paired with its audibility rating.

## 1. Question
Among heard trials in Sergent et al. 2021, is the late decoder response later at lower signal-to-noise ratio (SNR), at matched audibility rating?

## 2. Rivals (stated first)
| Rival | Predicts for weak heard vs strong heard |
|---|---|
| a. Latency shifts with strength (accumulation to a bound, or a delayed ignition) | the whole late hump is later: rise and fall both move |
| b. Amplitude, not latency: the weak response is smaller or more variable | no move of a normalised wave; a threshold-crossing latency moves by artefact |
| b2. Composition: only the early part (before about 250 ms) shrinks with SNR; the late part is the same. This is Sergent's own claim | the rise looks later, the fall does not move |
| c. Mixing and selection: weak "heard" trials include guesses, and are the trials whose own late activity happened to be high | smaller wave (guesses); a narrower or displaced hump (selection) with no single-trial delay |
| d. Report or response timing | none here: the first question comes 1.5–3 s after the trial starts, outside the window |
| e. Decoder: one decoder per time point, trained on the strongest level | a real delay is shown at about half its size (section 4) |

## 3. Data and what is blind
- `datasets/local/sergent2021_decoded/S*.npz`: 18 usable subjects (S4 and S11 were skipped at streaming), 847–955 trials each. **Licence: CC BY 4.0** (OSF aw3t5; checked in `sergent2021_code/FETCH_LOG.json`, `sergent2021_source/FETCH_LOG.json` and the item 2 prereg). Not CC0: attribution is required.
- Per trial: `diag`, the diagonal decoder output at 500 Hz, −500 to 1998 ms (liblinear, plus an L-BFGS copy); `win`, 53 window means of 30 ms; `trialinfo` (block, SNR code, vowel, eval, response side, audibility 0–10, timing samples).
- SNR codes: 1 = no sound, 2–6 = −13, −11, −9, −7, −5 dB. Heard = rating ≥ 5 (the authors' bins). Heard rate by code: 0.04, 0.08, 0.18, 0.43, 0.79, 0.96. Median heard trials at codes 2–6: 16, 28, 71, 132, 147.

**What has been looked at (and is therefore not blind):**
- Item 2 (`sergent_eeg/analyse.py`) read only the block and SNR columns. It never indexed the audibility column. It used window means by level (all trials, in model fits) and `diag` at codes 1 and 6 in 360–540 ms (one mean AUC per subject). Its published readout has model probabilities per window, AUC 0.72 and 0.80, DMAX 1.219, kurtosis and bimodality at codes 1 and 6. It has no time course by level and no figure.
- Round 21 #4 (`miss_slowing`) paired the rating with answer latency. It read no decoder output.
- This planner looked at behaviour totals (level × rating), the top-level template (code 6 − code 1, all trials: peak 432 ms; it is the decoder's training contrast, published as their Fig 2B) and the spread of no-sound trials over time.
- The kill test subtracts each level's all-trial mean wave to make noise. Those means are never printed or saved.

**What is blind:** decoder output by audibility, at any level. So latency by SNR among heard trials has not been examined in this repo, in any form.

**Not blind in the literature:** the authors published heard-trial activity by SNR in 100 ms windows (electrode space; their Supplementary Fig 3; the CSV is on disk). Item 1's script can read it, but its real-data step never ran. The planner saw three unlabelled rows of it while checking headers and did not read them. A 40 ms shift could show there coarsely. The paper's full text has not been read for a latency test.

## 4. The decoder halves a delay (label-free finding)
- Each time point has its own decoder, trained on code 6 against no sound. Its gain on the response pattern follows the code-6 response at that time. Check: the spread of raw no-sound trials runs from 1.07 to 1.93 over time and correlates 0.98 with the template.
- So the output for a delayed response is gain(t) × response(t − d). With gain ∝ response, the output hump moves by about d/2. Planted 40 ms gives 17 ms (rise), 27 ms (fall), 18 ms (cross-correlation).
- The planner's power estimate (0.8 at 40 ms) took output shift and brain shift to be equal.

## 5. Measure and calls
1. Per trial: 10 Hz low-pass, baseline −200 to 0 ms, kept at 250 Hz.
2. Per subject: the weak wave (heard, codes 2–5) and the strong wave (heard, code 6), **rating-matched**: within each rating 5–10, weight n_weak × n_strong / (n_weak + n_strong). Matched effective n: median 71, minimum 43.
3. Group grand means, subjects weighted by effective n.
4. **Primary: two flank times.** Rise and fall = where the wave crosses 30–70% of its own peak (peak inside 250–900 ms), before and after the peak. D_rise and D_fall = weak − strong. Scaling a wave changes neither. Jackknife over subjects for the SE (17 df).
5. Calls:
   - **LATER:** both 95% CIs above 0.
   - **EARLIER:** both below 0 (tested before BOUND).
   - **SHAPE:** one flank moved, or the two moved in opposite ways. Not a latency shift. With no effect at all it appears in 0.15 of runs, so it is a description, not a finding.
   - **BOUND:** neither moved and both 90% CIs inside ±30 ms (output ms, about ±60 ms of brain delay).
   - **INCONCLUSIVE:** anything else, or fewer than 14 subjects.
6. Reported, never part of a call: cross-correlation lag of normalised waves, 50% fractional-area latency, the amplitude ratio, the unmatched contrast, each weak level against code 6.
- Why two flanks: the first draft used the cross-correlation lag alone. It is exact under pure amplitude change, but it called LATER in 0.13 of early-part-only runs and 0.87 of selection runs (smoke, 40 runs). A shift moves both flanks; rivals b2 and c move one.

## 6. Kill test (label-free; `killtest.py`, 2,000 runs, 33 s, one process, run once)
- Noise: each subject's real decoder outputs, every trial minus its level's mean wave. Pseudo-labels: "heard at level L with rating r" at the real counts, without replacement. Response: the group template, scaled by each subject's own template amplitude.
- No-shift worlds, all gating: NULL; AMP (whole response × 0.85–0.4 at weaker levels, variable); MIX (10–50% guesses); EARLY (only the early part shrinks); SEL (labels follow the trial's own 300–600 ms output, weight 0.6, higher score → higher rating).
- Shift worlds (delay × m, m ~ N(1, 0.5) per subject): B40 and B20 delay the brain response under the fixed-gain decoder; O40 and O20 shift the decoder output itself.
- SELLATE (reported): as SEL, but report follows 550–850 ms.
- Gates, fixed before the run: LATER + EARLIER ≤ 0.05 in every no-shift world; B40 called LATER ≥ 0.80; B40 called BOUND ≤ 0.05.

| World | LATER | EARLIER | SHAPE | BOUND | Rise (ms) | Fall (ms) | Cross-correlation lag (ms) |
|---|---|---|---|---|---|---|---|
| NULL | 0.000 | 0.001 | 0.146 | 0.641 | +0.3 | +0.1 | 0.0 |
| AMP | 0.001 | 0.001 | 0.151 | 0.557 | 0.0 | −0.2 | +0.1 |
| MIX | 0.001 | 0.001 | 0.151 | 0.579 | +0.1 | −0.1 | +0.1 |
| EARLY | 0.018 | 0.000 | 0.820 | 0.029 | +22.6 | +0.1 | +3.4 |
| SEL | 0.003 | 0.000 | 0.957 | 0.000 | +45.4 | −0.1 | +14.4 |
| **B40 (gated)** | **0.524** | 0.000 | 0.412 | 0.011 | +17.0 | +27.1 | +18.1 |
| B20 | 0.039 | 0.000 | 0.424 | 0.320 | +7.8 | +12.1 | +9.7 |
| O40 | 0.904 | 0.000 | 0.096 | 0.000 | +34.2 | +45.9 | +39.7 |
| O20 | 0.363 | 0.000 | 0.508 | 0.021 | +17.6 | +21.7 | +19.9 |
| SELLATE | 0.327 | 0.000 | 0.673 | 0.000 | +13.9 | +165.3 | +82.3 |

Kill test: **FAIL.** False calls are at most 0.018, so an amplitude-only world is not called a shift. Detection of a 40 ms delay is 0.52 (gate 0.80); of 20 ms, 0.04. Flank SE: 7–9 ms.
- A 40 ms shift of the decoder output would be found in 0.90 of runs. Under section 4 that is a brain delay of about 80 ms.
- The cross-correlation lag cannot rescue it: selection alone gives +14 ms and a 40 ms delay gives +18 ms.
- SELLATE is called LATER in 0.33 of runs. If report-linked activity sits later than the template's peak, a LATER call would not show a single-trial delay.
- Limits of the kill test: one template shape for every level and subject; no single-trial latency jitter; the noise includes the heard/unheard spread within a level (more noise than within heard trials); the fixed-gain decoder model is checked only through the no-sound spread.

## 7. Floor and fallbacks (stated in advance)
- A subject needs matched effective n ≥ 20 (all 18 have it). Fewer than 14 subjects: INCONCLUSIVE. No rule is relaxed to reach a floor.
- `run` refuses unless every file in `FILES_SEALED` is sealed, `out/killtest.json` says PASS, `inputs_manifest.txt` matches and `out/result.json` does not exist. Guards are `raise`. Two polarity checks run first: heard rate rises with SNR code (behaviour totals); decoder output is higher at code 6 than with no sound in 300–600 ms.
- With the kill test failed, `run` cannot start.

## 8. What we would not claim
- LATER: not a single-trial delay (SELLATE). BOUND or INCONCLUSIVE: not evidence for a fixed-latency ignition; the bound is in output ms.
- SHAPE: nothing about latency.
- Nothing about report timing, and nothing at codes 2–3 alone (too few heard trials).

## 9. Open before any sealing (moot if dropped)
1. Coordinator ruling: is the target a 40 ms brain delay (FAIL) or a 40 ms output shift (0.90)? The second was not the pre-fixed gate; taking it now would be a re-cut.
2. Read Sergent 2021 in full for any latency-by-SNR test among heard trials, and their Supplementary Fig 3.
3. Independent review has not been done.
