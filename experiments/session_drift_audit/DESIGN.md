# Round 24 #2 (audit): at a fixed sound level, is the late heard-vs-unheard difference made by drift over the session?

Status: final for sealing, 2026-12-08 (independent pre-seal review: SEAL after wording fixes, section 9b) (kill test run once: PASS, section 10). Spec: `experiments/rules/round24_draft.md`, study 2 (sealed; where they differ, this file governs and says so). Condition met: round 24 #1 is sealed and run (`experiments/below_cut_identity/RESULTS.md`). `run.py run` has not been run. For this study, no rating has been paired with a decoder output.

## 1. Claim audited
At a fixed sound level, heard and unheard trials differ in the late pattern because of what happened on that trial (Sergent et al. 2021, Fig 3; the logic of every fixed-stimulus contrast).

The flaw the audit tests: a session has 20 blocks over about 2.5 hours. If alertness drifts, heard trials come mostly from alert blocks and unheard trials from tired ones. The difference would then belong to the block, not to the trial.

## 2. Rivals (stated first)
| Rival | Predicts for D_w (heard − unheard inside level × block cells) |
|---|---|
| a. Trial-specific: the late pattern is larger on the trials that are heard | stays near the across-session difference D_all (expected about 1.1) |
| b. Session drift: alert blocks have both more heard ratings and a larger late output at a given level | falls toward 0, while D_all stays high |
| c. States faster than a block | not excluded by block cells. Half-block cells are reported (interval only) |
| d. No contrast: heard and unheard do not differ by the expected size even across the session | D_all is not above 0.73. Nothing to audit: NO-CONTRAST, no call |
| e. Effective sound strength varies trial by trial (the noise is not frozen) | counts as trial-specific here. This audit does not separate it from the report |

## 3. What this audit is not blind to
**Not blind to (all public or label-free):**
- The paper's Fig 3C source data (20 subjects, 300–400 ms, authors' units): at −13, −11 and −9 dB, "heard" activity is −0.44, −0.35, −0.11 and "not heard" is −0.69, −0.70, −0.66. So a heard − unheard late difference at fixed levels is published. Its size in our units, and its split by block, are not.
- Round 23 #1 (same subjects, same late output): on no-sound trials, rated ≥ 1 minus rated 0 is +0.046 [−0.055, +0.148]; rated ≥ 3 minus rated 0 is +0.158 [−0.018, +0.334].
- Round 24 #1's secondary: rated 1–2 minus rated 0 at −13 and −11 dB is +0.111 [0.012, 0.210]. Its primary used block terms.
- Earlier Open Mind results that split Sergent outputs by rating (rounds 20–23).
- The late output by level code (0, 0.10, 0.20, 0.65, 1.41, 1.98) and the behaviour totals in `out/killtest.json`.
- Round 23 #2, the same audit idea on ds006171, gave TRIAL-SPECIFIC.
- **Two facts from `run.py check` that bear on the answer** (behaviour alone, and outputs alone; never paired):
  - Real ratings barely cluster by block. Level × block cells keep 0.843 of the rating information (minimum over subjects 0.786). Ratings spread at random over blocks would keep 0.87.
  - The late output at these levels drifts little between blocks. With level means removed, the between-block SD is about 0.16–0.18 no-sound SD units.
  - Together: a pure drift account of a 1.1 difference needs a between-block SD of about 0.79 and ratings that follow the block state closely (section 6). The data have neither. Even if real ratings followed the state as closely as the kill test's pseudo-ratings, drift of SD 0.178 would add about 0.25 (0.178 × 1.40) to D_all.
  - **With the real figures this is a confirmation, not a test (pre-seal review).** 0.157 of rating variance lies between blocks (0.125 by chance) and drift SD is 0.178, so the gap is at most about 0.08, with a hard ceiling near 0.28. SESSION-DRIFT is in practice unreachable.
  - So the call is close to forced before the run: TRIAL-SPECIFIC if the across-session contrast is there, NO-CONTRAST if it is not. The product is the gap's interval.

**Blind to:**
- Any heard − unheard late difference at −11 to −7 dB in our outputs, across the session or inside blocks.
- The gap between the two.

## 4. Data and measure
- Data: `datasets/local/sergent2021_decoded` (18 subjects, active session, CC BY 4.0). Per-sample decoder output `diag` (no sound vs −5 dB, 10-fold), 500 Hz.
- Late output: mean of `diag` over 250–600 ms. Unit: the subject's within-block SD of the late output on no-sound trials (label-free; round 23 #1's).
- Trials: levels −11, −9, −7 dB (codes 3–5). Heard = audibility ≥ 3 of 10, the authors' cut. Median 156, 153, 152 trials per subject, of which 44, 86, 137 are heard.
- Blocks: 20 per subject, median 46 kept trials. File order is time order (asserted). A block's kept trials span a median 162,290 timing samples and the session 4.45 million. If the timing column is at 500 Hz (the authors' `srate`; not verified for this column), that is 5.4 min per block and 2.5 h per session. The spec calls a block "about 7 minutes". 500 Hz is supported (2.5 s epochs hold 1,250 samples, the preprocessing has no resampling step, and the median trial period is 3,424 samples, 6.8 s), so blocks are about 5.4 min and half-blocks about 2.7 min.
- **Decoder folds (pre-seal review):** `experiments/sergent_eeg/stream_decode.py` scores these trials in 10 contiguous chunks of about 2 blocks, each with a different decoder. Label-free: the between-fold SD is 0.135, the between-block SD within folds is about 0, and 4–9 blocks per subject straddle a fold boundary. The 0.17 "drift" therefore cannot be told from fold offsets. D_w absorbs them, except in straddling blocks.
- **D_w (primary):** per subject, the least-squares heard − unheard difference with level × block cell terms (60 cells, about 7.7 trials each). Weight = sum of squared residual labels (labels, levels and blocks only).
- **D_all:** the same with level terms only. This is the across-session contrast.
- **Gap = D_all − D_w** per subject: the between-block component. Algebraically it is (share of the label variance between blocks) × (between-block slope − within-block slope).
- Group: D_w and D_all are weighted means with a two-sided 95% t-interval over subjects (round 23 #1's `group`). The gap uses equal weights, because its sampling variance is proportional to neither weight.
- No ratio is used. Bounds are in no-sound SD units, fixed by the spec.
- Reused unchanged: `experiments/below_cut_identity/run.py` (trialinfo reader, output loader, residual, `subject_d`) and `experiments/false_alarm_late/run.py` (file list, window mean, block-centring, unit, group interval, sha). Both are sealed and in this study's seal list.

## 5. Calls
- **NO-CONTRAST** unless D_all's 95% lower bound > 0.73. Then no call is made.
- **TRIAL-SPECIFIC** if D_w's 95% lower bound > 0.37 (one third of 1.1).
- **SESSION-DRIFT** if D_w's 95% upper bound < 0.73 (two thirds of 1.1).
- **INCONCLUSIVE** otherwise, and also if both hold (an interval wholly inside 0.37–0.73).
- **INVALID** below the subject floor.
- What each label shows:
  - TRIAL-SPECIFIC: inside blocks the difference is above 0.37.
  - SESSION-DRIFT: the difference is above 0.73 across the session and below 0.73 inside blocks. It is read as drift only if the gap's interval is above 0.
- **No-effect world** (heard = unheard everywhere): it earns NO-CONTRAST, which says only that an across-session difference above 0.73 was not shown. That is true there. Without this rule it would earn SESSION-DRIFT, the error fixed before sealing in round 23 #2.
- **Small-effect world** (a trial-specific difference of 0.5, no drift): also NO-CONTRAST. The audit is of a contrast of the expected size, and says so.

## 6. Kill test (label-free; `killtest.py`)
Only behaviour totals are read: per subject and level, the number of trials and the number rated ≥ 3. The estimator, intervals and call are `run.py`'s, unchanged.

**Pseudo-ratings (the same draws in every world):**
- State: Gaussian noise over the 20 blocks, smoothed (kernel SD 3 blocks), standardised. One value per block.
- Score = 2.5 × state + logistic noise. At each level, the top trials, at the subject's real heard count, are pseudo-heard. So pseudo-heard trials come from "alert" blocks, and they are independent of the decoder output.

**Plant**, in each subject's unit, as the scaled −5 dB minus no-sound wave: p on pseudo-heard trials, plus a × state on every target-level trial whatever its pseudo-rating.
- D_w = p in expectation, exactly: the state is constant inside a cell.
- D_all = p + a × k. The slope k is label-and-state arithmetic (no decoder output). It is measured on 400 draws with a separate seed before any study is simulated: k = 1.40 in the smoke pass.

| World | p | a | D_w | D_all |
|---|---|---|---|---|
| NULL (reported, not gated) | 0 | 0 | 0 | 0 |
| TRIAL (within-block effect) | 1.1 | 0 | 1.1 | 1.1 |
| DRIFT (pure between-block drift) | 0 | 1.1 / k ≈ 0.79 | 0 | 1.1 |
| BOUND-0.37 | 0.37 | 0.73 / k ≈ 0.52 | 0.37 | 1.1 |
| BOUND-0.73 | 0.73 | 0.37 / k ≈ 0.27 | 0.73 | 1.1 |

- **Builder's choice in the bound worlds (not in the spec's wording):** they carry a drift part, so that D_all stays at 1.1. With p alone, D_all would be 0.37 or 0.73, NO-CONTRAST would answer for them, and gates G3 and G4 would pass without testing the interval.
- Level means need no give-back: the plant shifts them, and level terms remove any per-level shift exactly.

**Gates (the spec's four, no others; 1,000 studies per world), with arithmetic written before launch.** Label-free SEs from a 30-study plumbing pass with another seed (`out/killtest_smoke.json`, not a verdict): interval SE of D_w 0.046, spread of D̂_w over studies 0.050; D_all 0.042–0.045 and 0.055–0.060. With t = 2.11, the half-width is 0.097 for D_w and 0.09–0.095 for D_all. The spec's 0.034 was for unclustered labels; 0.034 × √(0.87 / 0.46) = 0.047.

| Gate | Rule | Arithmetic | Expected |
|---|---|---|---|
| G1 | TRIAL world called TRIAL-SPECIFIC ≥ 0.80 | Needs D̂_w > 0.467 (truth 1.1, z 12.7) and D̂_all > 0.82 (truth 1.1, z 5.1) | above 0.999 |
| G2 | DRIFT world called SESSION-DRIFT ≥ 0.80 | Needs D̂_w < 0.633 (truth 0, z 12.7) and D̂_all > 0.825 (truth 1.1, z 4.6) | above 0.999 |
| G3 | BOUND-0.37 world called TRIAL-SPECIFIC ≤ 0.07 | Truth on the bound: needs D̂_w > 0.467, z 1.94 at spread 0.050 | 0.026 (0.025 for a calibrated interval) |
| G4 | BOUND-0.73 world called SESSION-DRIFT ≤ 0.07 | Truth on the bound: needs D̂_w < 0.633, z 1.94 | 0.026 |

- G1 and G2 would still pass at 0.99 if the SE were twice as large (z 3.0 for D_w at SE 0.10, half-width 0.21; D_all then decides, z about 2.3).
- One run. No gate changes after launch. If a gate fails, the study is dropped with no re-cut.

**Limits of the kill test:**
- **The DRIFT world is a stress test, not a possible world for these data.** It plants a between-block SD of 0.79; the data's is about 0.17. Its pseudo-ratings keep 0.46 of their information inside cells; the real ratings keep 0.843. G2 shows that the estimator would catch such drift, not that such drift is plausible.
- The clustered pseudo-ratings make every world harder than the real data on sampling: the real sampling SE is about 0.74 × the kill test's (`run.py check`, weights only).
- The four planted worlds share their noise (the plant is linear), so their rates are not independent.
- The plant is the same size for every subject and every level. In the real data, the size of a heard trial rises with level (the spec's 0.73, 1.18, 1.63). D_w and D_all weight levels almost alike, but not exactly, so a small gap can arise without drift. Per-level intervals are reported.
- The target-level outputs already contain the real heard/unheard mixture, so their spread (SD 1.06–1.21) is larger than within a rating class. This makes the test harder.
- G3 and G4 test the calibration of the interval when subjects differ only by sampling and by their state draw.

**Result:** section 10 (filled after the single run).

## 7. Floor and power
- Subject eligibility: at least 10 heard and 10 unheard trials at −11 to −7 dB (behaviour totals). All 18 qualify.
- Floor: at least 15 eligible subjects, else INVALID.
- Power at the spec's real SE budget of 0.08 (a large effect that varies between subjects), t 2.11: truth D_w 1.1 → TRIAL-SPECIFIC above 0.99, provided D_all passes (truth 1.1 needs D̂_all > 0.90, z 2.5, 0.99). Truth D_w 0 with D_all 1.1 → SESSION-DRIFT above 0.99. Truth 0.55 → INCONCLUSIVE.
- If the real D_all is nearer 0.9 than 1.1, NO-CONTRAST becomes likely (z 0 at 0.90). The 1.1 rests on the planner's assumption that unheard trials sit at 0.

## 8. Outcomes and non-claims
- **TRIAL-SPECIFIC:** the heard − unheard late difference holds inside blocks, by at least a third of 1.1. The new facts are D_all's size and the gap interval; it confirms what the label-free figures already imply, and supports block terms as the estimator of studies 1 and 3. Not claimed:
  - that no state is involved. States that change inside a block give the same result (rival c);
  - that the report causes the late pattern, or the reverse. Trial-wise effective sound strength is not separated (rival e);
  - that the within-block difference equals the across-session one. That is the gap's interval.
- **SESSION-DRIFT:** above 0.73 across the session, below 0.73 inside blocks. Not claimed:
  - that the within-block difference is zero. The call is a bound;
  - drift, unless the gap's interval is above 0;
  - that the paper's contrast is wrong.
- **NO-CONTRAST:** the across-session difference was not shown to exceed 0.73 in our units. The gap interval still bounds drift and is reported. D_all, D_w and the gap are reported as intervals.
- **INCONCLUSIVE:** no claim. The intervals are reported.
- **The gap** is reported with its interval in every outcome. An interval that includes 0 does not show that there is no drift; its width says how much is excluded.
- **Secondaries (intervals only, no call, no effect on the verdict):** half-block cells; the same at 100–248 ms; rated 0 against rated ≥ 3 (ratings of 1–2 left out); each level alone. No other window, cut, cell size or bound will be tried after the ratings are read.
- One dataset, 18 subjects, decoder outputs from our port of the authors' pipeline. Prior art is unverified beyond the paper (spec).

## 9. Before sealing
1. Kill test: all four gates pass (`out/killtest.json`).
2. `python -I run.py check` and `python -I run.py manifest`.
3. Independent pre-seal review of this file, `run.py` and `killtest.py`. If review changes `run.py` or `killtest.py`, the hashes stored in `out/killtest.json` no longer match and `run` refuses; the coordinator decides what follows.
4. Verify the sampling rate of the timing column, or keep the block length marked unverified.
5. The coordinator seals the files in `run.py` `FILES_SEALED` in `docs/prereg/HASHES.txt`: this file, `run.py`, `killtest.py`, `out/killtest.json`, `inputs_manifest.txt`. The two reused modules are already sealed.
6. `run.py run` then refuses to start unless every hash is sealed, the kill test passed, the manifest matches, the code hashes equal those stored by the kill test, `out/result.json` does not exist, the eligible set and behaviour totals equal the kill test's, each subject's per-level rating totals match, and the heard share rises from −11 to −7 dB in every subject (polarity).

## 9b. Pre-seal review fixes (2026-12-08)
Wording only: confirmation framing, decoder-fold structure, block length in minutes, the G3/G4 note and the NO-CONTRAST wording. Code and `out/killtest.json` are unchanged.

## 10. Kill-test result
Run once, 2026-12-08: `killtest.py`, 1 process, 29 s, log `out/killtest.log`, output `out/killtest.json`. 1,000 studies per world. State slope k = 1.395. No gate, bound, world, estimator or call rule was changed after launch.

| World | TRIAL-SPECIFIC | SESSION-DRIFT | INCONCLUSIVE | NO-CONTRAST | mean D_w (spread; interval SE) | mean D_all | mean gap (interval SE) | gap interval above 0 |
|---|---|---|---|---|---|---|---|---|
| NULL (not gated) | 0.000 | 0.000 | 0.000 | 1.000 | +0.001 (0.046; 0.047) | −0.001 | −0.002 (0.045) | 0.026 |
| TRIAL | **1.000** | 0.000 | 0.000 | 0.000 | +1.101 | +1.099 | −0.002 (0.045) | 0.026 |
| DRIFT | 0.000 | **1.000** | 0.000 | 0.000 | +0.001 | +1.099 | +1.098 (0.048) | 1.000 |
| BOUND-0.37 | **0.000** | 0.975 | 0.025 | 0.000 | +0.371 | +1.099 | +0.728 (0.046) | 1.000 |
| BOUND-0.73 | 0.980 | **0.000** | 0.020 | 0.000 | +0.731 | +1.099 | +0.368 (0.045) | 1.000 |

| Gate | Value | Result |
|---|---|---|
| G1. TRIAL world called TRIAL-SPECIFIC ≥ 0.80 | 1.000 | PASS |
| G2. DRIFT world called SESSION-DRIFT ≥ 0.80 | 1.000 | PASS |
| G3. BOUND-0.37 world called TRIAL-SPECIFIC ≤ 0.07 | 0.000 | PASS |
| G4. BOUND-0.73 world called SESSION-DRIFT ≤ 0.07 | 0.000 | PASS |

**Kill test: PASS.**

Notes:
- **The pre-launch arithmetic for G3 and G4 (section 6) was wrong, on the safe side.** It expected 0.026. The rate is 0.000 because the interval (half-width 0.097) is narrower than the distance between the bounds (0.36): when the lower bound clears 0.37 the upper bound is also below 0.73, and "both hold" is INCONCLUSIVE by the call rule of section 5. The 0.025 and 0.020 that the arithmetic expected as wrong calls are in the INCONCLUSIVE column. G3 and G4 cannot fail at this SE, so calibration rests on the ungated INCONCLUSIVE rates (0.025, 0.020). So the interval is calibrated at the bounds (nominal 0.025), and a wrong call needs an error of about 0.26, not 0.097. The gates and the call rule are as written before launch. The section 6 table is left as it was.
- The no-effect world earns NO-CONTRAST in every study, and never SESSION-DRIFT.
- The gap separates the worlds: its interval is above 0 in 2.6% of NULL and TRIAL studies and in every DRIFT and bound study.
- The interval SE of D_w (0.047) matches the spread over studies (0.046).
- Pseudo-ratings keep 0.48 of their information inside cells over the 1,000 studies (0.46 in the single draw quoted in section 6; real ratings: 0.843), so the real sampling SE should be smaller than the kill test's.
