# Round 23 #3: is a Gabor that will be seen already coded better at 100–162 ms, or only from 162 ms?

Status: final for sealing, 2026-12-08 (after independent pre-seal review). Spec: `experiments/rules/round23_draft.md`, study 3. `run.py run` has not been run. For this study, no seen/unseen answer (124/125) has been paired with an EEG trial.

**Condition met.** The spec runs this study only if round 23 #2 does not return SLOW-STATE. It returned TRIAL-SPECIFIC (`experiments/slow_state_audit/RESULTS.md`, D_w +0.119 [0.084, 0.155]).

**Not blind to the full window.** Two results for the whole 100–250 ms window on this dataset are public, and this study was designed knowing them:
- round 21 #1 (`experiments/late_location/RESULTS.md`): seen 0.668, unseen 0.541, difference +0.127 [0.092, 0.161];
- round 23 #2: the same difference inside 16-trial strata, +0.119.

**Blind to the two sub-windows.** The seen − unseen difference has not been computed for 100–162 ms or for 162–225 ms alone. The two bounds come from the spec and from label-free anchors.

## 1. Question
In ds006171, does the seen − unseen difference in the Gabor's side code already exist at 100–162 ms (the first decodable response), or is it only shown from 162 ms?

## 2. Rivals (stated first)
| Rival | Predicts for D1 (100–162 ms) | Predicts for D2 (162–225 ms) |
|---|---|---|
| a. First-pass: the first decodable response is already stronger when seen (gain, or the state before onset, decides) | clearly above 0; about +0.098 if the difference is proportional to the code | about +0.09 to +0.11 |
| b. Later-only: the first response is equal, and the difference starts with the 160–225 ms negativity | about 0 | carries the whole public difference |
| c. Gaze: the eyes sit or move toward the Gabor's side more on seen trials | above 0 through the eyes | same |
| d. Decoder dominated by seen trials | above 0 by training, not by code | same |

- Rival c: HEOG and VEOG of the same bin are regressed out within each training fold (round 21 #1's rule). Side-signed HEOG, seen − unseen, is reported for the three windows and for the drift during the baseline (section 8).
  - **Limit.** The spec asks for the gaze offset before onset. This prep cannot give it: epochs are baseline-corrected over −200–0 ms and high-pass filtered at 0.1 Hz, so a steady offset is removed. Only the drift inside the baseline (−100–0 minus −200 to −100 ms) is reported.
- Rival d: the primary decoder gives equal weight to the four side × awareness cells. Within-class decoders are the secondary (section 8).

## 3. Data
- ds006171 (Melcón et al. 2024, no-cue task, CC0). Epochs: `experiments/tg_jitter_audit/out/prep_eog/sub-*.npz`.
- Loader, trial-to-events join (code sequence and contrast asserted), kept Gabor trials with a contrast and an answer, the 37 most posterior channels, the EOG regression and the common decoder are round 21 #1's (`experiments/late_location/run.py`), reached through round 23 #2's module. Nothing is copied.
- Windows: round 21 #1's two early bins, one at a time. W1 = 100–162.5 ms, W2 = 162.5–225 ms (4 samples each at 64 Hz). **Timing correction (pre-seal review):** the 64 Hz resampling in `prep_tg.py` leaves data about 6.8 ms later than their time labels (simulation 6.8 ms; all-trial HEOG against the 256 Hz prep lags 5.0 ms, predicted 4.8). True sample centres are therefore W1 about 119–166 ms and W2 about 182–229 ms; W1's last sample lies just past 162.5 ms. Labels in `run.py` and in this file's rules keep the nominal names "100–162" and "162–225"; all reading uses the true times. `run.py` raises unless each slice equals the bin recomputed from the epochs. Control: W0 = 37.5–100 ms.
- Each window has its own decoder (37 features).
- Both windows end before the report screen (250–350 ms; spec).
- Label-free check (`run.py check`, `out/check.log`): 29 eligible subjects with pseudo-labels (5 have fewer than 100 kept Gabor trials, 1 is below the pair-information floor). All-trial side AUC: W0 0.481, W1 0.570 (SD over subjects 0.107), W2 0.580 (planner's throwaway script: 0.497, 0.587, 0.597).

## 4. Measure
Round 23 #2's estimator, imported from `experiments/slow_state_audit/run.py` and unchanged (its DESIGN.md §4): 16-trial same-side strata, signed evidence residualised on ln contrast within strata, each trial's share of the side AUC, strata weighted by n_seen·n_unseen/n.
- **D1** = D_w at W1. **D2** = D_w at W2. Units: side AUC, seen − unseen.
- Group: mean over subjects and a two-sided 95% t-interval (spec rule 1). No ratio statistic.

## 5. Calls
| Label | Rule (the spec's, unchanged) | What it is evidence for |
|---|---|---|
| **FIRST-PASS** | D1's 95% lower bound > 0.03 | The side code at 100–162 ms is stronger on seen trials, by more than 0.03 AUC, inside 39 s strata |
| **FIRST-BOUNDED** | D1's 95% upper bound < 0.065 and D2's 95% lower bound > 0.03 | The 100–162 ms difference is below 0.065 (two thirds of the proportional prediction, 0.098), while a difference above 0.03 is present at 162–225 ms |
| **INCONCLUSIVE** | neither, or both (D1's interval wholly inside 0.03–0.065), or fewer than 24 subjects | nothing |

- **One label is renamed; no rule is changed.** The spec calls the second rule LATER-ONLY. The rule does not show "only":
  - it bounds D1 below 0.065, and does not show D1 = 0;
  - it does not test D2 > D1.
  - A world with a real first-window difference of 0.03 earns it about 69% of the time (kill-test arithmetic: needs D̂1 < 0.065 − 2.048 × 0.0137 = 0.037 at truth 0.03, and the D2 condition). So the label says what the rule shows: FIRST-BOUNDED.
- **A no-effect world earns neither label.** With D1 = D2 = 0, FIRST-BOUNDED needs D̂2 > 0.03 + 2.048 × 0.0134 = 0.057 (z 5.1), and FIRST-PASS needs D̂1 > 0.056 (z 4.6). Expected INCONCLUSIVE: about 1.00. The kill test's NULL world reports the measured rates.
- "The difference starts at 162 ms" needs two more things, both reported as intervals with no call: D2 − D1 clearly above 0, and D1's own interval close to 0.

## 6. Kill test (label-free; `killtest.py`)
Only behaviour totals are read (hits and misses per subject, `experiments/ds006171_r/killtest.py` `counts()`). The measurement, eligibility, interval and call are `run.py`'s.

**Pseudo-seen sets (the same in every world):** score = 0.5 × z(ln contrast) + logistic noise; the top trials, at the subject's real hit count, are pseudo-seen. No slow state is planted, because round 23 #2 returned TRIAL-SPECIFIC. Pseudo-answer lag-1 autocorrelation +0.024 (real +0.045); pseudo-seen trials have 0.078 higher ln contrast, so the contrast residualisation is exercised.

**Worlds** (q1, q2 = thinning in W1 and W2):
| World | Planted | Tuned to |
|---|---|---|
| NULL (reported, not gated) | nothing | – |
| PROPORTIONAL | both windows thinned on pseudo-unseen trials, same trials, same q | mean D1 = 0.098 (spec: 0.127 × 0.087/0.112) |
| LATER-ONLY | only W2 thinned, at the same q | – |
| BOUND-0.03 | W1 thinned less; W2 as PROPORTIONAL | mean D1 = 0.03 |
| BOUND-0.065 | W1 thinned less; W2 as PROPORTIONAL | mean D1 = 0.065 |

- Thinning and give-back are round 23 #2's, applied to one window's columns: a pseudo-unseen trial is picked with probability q; picked left and right trials swap that window's segment (EEG and EOG together); the code removed is added to pseudo-seen trials as the leave-one-subject-out group pattern, so the all-trial code is kept.
- In the bound worlds W2 is at full strength. That is the worst case for gate 4, since the D2 condition then nearly always holds.
- **Tuning (`killtest.py calib`, label-free, 40 draws on a grid of q; not the gated run):** q = 0.360 (PROPORTIONAL and W2), 0.136 and 0.258 (bounds). All-trial AUC stays within 0.567–0.579 (untouched: 0.576, 0.574).
- **Difference from the spec's forecast.** At q = 0.360, D2 is +0.091, not the spec's +0.110: in this pipeline W2's code is barely stronger than W1's (0.580 against 0.570). The worlds were not changed to reach 0.110.

**Gates (exactly the spec's four; 1,000 studies per world; n = 29, t = 2.048):**
| Gate | Rule | Arithmetic showing it can pass (SEs from `calib`) |
|---|---|---|
| 1 | PROPORTIONAL world called FIRST-PASS ≥ 0.80 | Truth D1 0.098, interval SE 0.018. Needs D̂1 > 0.03 + 2.048 × 0.018 = 0.067. Spread over studies 0.013: z 2.4, passes 0.99 |
| 2 | LATER-ONLY world called FIRST-BOUNDED ≥ 0.80 | D1: truth 0, SE 0.013; needs D̂1 < 0.065 − 0.026 = 0.039; z 3.1, 0.999. D2: truth 0.091, SE 0.017; needs D̂2 > 0.03 + 0.035 = 0.065; spread 0.012: z 2.2, 0.986. Together about 0.98 |
| 3 | BOUND-0.03 world called FIRST-PASS ≤ 0.07 | Truth on the bound: 0.025 by construction of a 95% interval; lower here (interval SE 0.014 against a spread of 0.013: z 2.2, 0.015) |
| 4 | BOUND-0.065 world called FIRST-BOUNDED ≤ 0.07 | As gate 3: 0.025 or lower (SE 0.016 against a spread of 0.012: z 2.7, 0.004) |

- No other gate is run. One run. No gate, bound, world or estimator changes after launch. If a gate fails, the study is dropped with no re-cut.
- Not gates, run before launch and label-free: `calib` (tuning) and `smoke` (6 studies, plumbing; `out/killtest_smoke.json`).

**Limits of the kill test:**
- **Smear, quantified (pre-seal review, label-free):** the FIR alone has FWHM 17.6 ms and a 10–90% rise of 12.7 ms. Share of a W2 difference appearing in W1, after resampling and the shift: step onset at 162.5 ms 16% (boxcar 19%); at 170 ms 4.5%; at 180 ms or a gradual onset ≤ 3%. That is at most about 0.02 AUC, against roughly 0.07 needed for FIRST-PASS, so no smear world is required. **Tag rule:** if D̂1 < 0.2 × D̂2, any FIRST-PASS call is tagged "smear not excluded".
- **The LATER-ONLY world is easy by construction.** The two windows are separate features with separate decoders, so thinning W2 leaves D1 exactly at its NULL value. The kill test does not test leakage between windows.
  - Real leakage exists: the prep's zero-phase 30 Hz low-pass spreads a response over neighbouring samples, so a difference that starts at 162 ms can appear in the last samples of W1. A FIRST-PASS call with D1 small and D2 large would not exclude this. D1 against D2 and the W0 control are the reported checks.
- The planted pattern is the same for every subject, and labels do not depend on the EEG.
- Kill-test SEs are sampling-only. Real power is budgeted at SE 0.020 (section 7).

**Result:** section 10 (filled after the single run).

## 7. Floor and power
- Subject eligibility: round 23 #2's, unchanged (round 21 #1's rules, plus pair information ≥ 10 on each side at 16-trial strata). The same subjects are used for D1 and D2. No rule is relaxed to reach the floor.
- Floor: ≥ 24 eligible subjects, else INCONCLUSIVE. Round 23 #2 had 29 on the real answers.
- Power at the spec's real SE of 0.020:
  - truth D1 0.098 → FIRST-PASS 0.91 (needs D̂1 > 0.071, z 1.35);
  - truth D1 0 → D̂1 < 0.024 with probability 0.885 (z 1.2). FIRST-BOUNDED also needs D̂2 > 0.071: 0.97 if D2 is 0.110, 0.84 if D2 is 0.091. Together 0.86 or 0.74;
  - a true D1 between about 0.02 and 0.07 mostly gives INCONCLUSIVE.
- **FIRST-BOUNDED power is below the round 23 design target of 0.90:** 0.72 at D2 = 0.090 (0.85 at 0.110), and about 0.55 with a 0.015 leak. FIRST-PASS power is 0.91. Coordinator ruling (2026-12-08): accepted as stated. Low power for one call raises the INCONCLUSIVE rate and does not raise wrong calls (gates 3 and 4 passed), so the study proceeds.

## 8. Outcomes and non-claims
- **FIRST-PASS:** the side code is already stronger on to-be-seen trials at 100–162 ms, at matched local contrast and inside 39 s strata. It contradicts "early stages are identical for seen and unseen" for an unmasked Gabor.
  - Not claimed: a feedforward origin. The name follows the spec; the window is the first decodable one, and feedback inside it is not excluded.
  - Not claimed: that awareness causes the stronger code. A stronger first response could cause the report.
  - Not claimed: that the difference is free of temporal smearing from the 30 Hz filter (section 6).
  - Not claimed: anything about a steady gaze offset before onset (section 2).
  - **Gaze tag rule (pre-seal review):** if the side-signed HEOG seen − unseen interval at W1, or the baseline drift interval, excludes 0, the call is tagged "gaze not excluded".
- **FIRST-BOUNDED:** the first-window difference is below 0.065 while the second-window difference is above 0.03.
  - Not claimed: that the first response is equal for seen and unseen, or that the difference starts at 162 ms. Those readings need D2 − D1 clearly above 0 and D1's interval near 0, and will be stated only with those intervals quoted.
- **INCONCLUSIVE:** no claim. Estimates and intervals are reported.
- Secondaries, intervals only, no call, never replacing the primary:
  - D2 − D1;
  - D0 at 37.5–100 ms (negative control; all-trial AUC 0.481);
  - per window: 8- and 32-trial strata, the contrast-matched difference on the same scores, and the within-class-decoder difference (round 21 #1's contrast-matched estimator; the stratified estimator is not defined across two decoders);
  - side-signed HEOG, seen − unseen, inside strata (µV): W0, W1, W2 and the drift within the baseline. The polarity of HEOG1 − HEOG2 with gaze direction is not verified, so any sign is a flag.
- No other window, channel set, decoder, stratum size or bound will be tried after the answers are read.
- One dataset, one lab, a report task. Prior art is unverified (spec: Salti 2015 and King 2016 unread).

## 8b. Pre-seal review fixes (2026-12-08)
Wording only: the true window times, the smear numbers and tag, the FIRST-BOUNDED power and ruling, and the gaze tag. `run.py`, `killtest.py` and `out/killtest.json` are unchanged. The tags are applied in RESULTS.md from the reported secondaries, by the rules above. `out/prelaunch_sha.txt` is sealed too.

## 9. Before sealing
1. `python -I run.py check` passes (join, window slices, scorer equality, identity). Done, label-free.
2. `python -I run.py manifest` writes `inputs_manifest.txt`.
3. Independent pre-seal review of this file, `run.py` and `killtest.py`.
4. Read the prior art in full, or keep it marked unverified.
5. The coordinator seals the files in `run.py` `FILES_SEALED` in `docs/prereg/HASHES.txt`: this file, `run.py`, `killtest.py`, `out/killtest.json`, `inputs_manifest.txt`, and the six upstream files.
6. `run.py run` then refuses to start unless every hash is sealed, the kill test passed, the manifest matches, `out/result.json` does not exist, false alarms < correct rejections in every subject (polarity), and each subject's seen and unseen totals equal `counts()` and the totals used in the kill test (join).

## 10. Kill-test result
Run once, 2026-12-08: `killtest.py part 0` and `part 1` side by side (500 studies each, 2 processes, about 3 min), then `merge`. 1,000 studies per world. No gate, bound, world, label or estimator was changed after launch (`run.py`, `killtest.py` and the calibration were hashed before launch and match after: `out/prelaunch_sha.txt`). Output: `out/killtest.json`.

| World | FIRST-PASS | FIRST-BOUNDED | INCONCLUSIVE | mean D1 | mean D2 | spread of D1 over studies | interval SE of D1 |
|---|---|---|---|---|---|---|---|
| NULL (not gated) | 0.000 | 0.000 | 1.000 | −0.000 | −0.001 | 0.013 | 0.013 |
| PROPORTIONAL | **0.988** | 0.000 | 0.012 | +0.097 | +0.090 | 0.013 | 0.018 |
| LATER-ONLY | 0.000 | **0.970** | 0.030 | −0.000 | +0.090 | 0.013 | 0.013 |
| BOUND-0.03 | **0.019** | 0.686 | 0.295 | +0.029 | +0.090 | 0.013 | 0.014 |
| BOUND-0.065 | 0.577 | **0.010** | 0.413 | +0.065 | +0.090 | 0.013 | 0.016 |

| Gate | Value | Result |
|---|---|---|
| 1. PROPORTIONAL world called FIRST-PASS ≥ 0.80 | 0.988 | PASS |
| 2. LATER-ONLY world called FIRST-BOUNDED ≥ 0.80 | 0.970 | PASS |
| 3. BOUND-0.03 world called FIRST-PASS ≤ 0.07 | 0.019 | PASS |
| 4. BOUND-0.065 world called FIRST-BOUNDED ≤ 0.07 | 0.010 | PASS |

**Kill test: PASS.**

Notes:
- **The NULL world earns neither label** (INCONCLUSIVE 1.000), as the arithmetic in section 5 said.
- **FIRST-BOUNDED is earned 0.686 of the time in BOUND-0.03**, a world with a real first-window difference of 0.03 (forecast 0.69). This is why the label is not LATER-ONLY.
- BOUND-0.03 landed at 0.029, not 0.030 (calibration error of 40 draws): the easier side for gate 3, by about 0.05 SE. BOUND-0.065 landed at 0.0647.
- D2 − D1 reads +0.090 in LATER-ONLY and −0.008 in PROPORTIONAL (spread over studies 0.011–0.015).
- Eligible subjects per study: median 29, minimum 27.
- D2 in the worlds is +0.090, below the spec's forecast of +0.110 (section 6).
