# Round 23 #2 (audit): is the seen advantage at "matched contrast" a slow-state effect made by the staircase?

Status: final for sealing, 2026-12-08 (after independent pre-seal review). Spec: `experiments/rules/round23_draft.md`, study 2. `run.py run` has not been run. For this study, no seen/unseen answer (124/125) has been paired with an EEG trial.

**Not blind.** Round 21 #1's seen/unseen results on this dataset are public (`experiments/late_location/RESULTS.md`): early side code, seen 0.668, unseen 0.541, difference +0.127 [0.092, 0.161]. This audit was designed knowing them, and its bounds are fractions of that +0.127. What is new is the estimator: the same contrast, compared inside short time strata. The within-stratum difference itself has not been looked at.

## 1. Claim audited
At a fixed stimulus, a seen − unseen difference is trial-specific. Round 21 #1 reported that at matched contrast the Gabor's side is coded better at 100–225 ms on seen trials (+0.127 AUC).

The flaw the audit tests: the staircase lowers contrast in sensitive periods. A contrast-matched pair can then take its seen trial from a sensitive period and its unseen trial from an insensitive one, minutes apart. The difference would then belong to the period, not to the trial.

## 2. Rivals (stated first)
| Rival | Predicts for D_w (within 39 s same-side strata) |
|---|---|
| a. Trial-specific: the code is stronger on the trials that are seen | stays near +0.127 |
| b. Slow state: sensitive periods have both a stronger code and more seen answers at a given contrast | falls toward 0 |
| c. Local contrast: inside a stratum, seen trials have about 2.9% higher contrast (planner, behaviour only) | worth about +0.003; handled by residualising on ln contrast (section 4) |
| d. State changes faster than 39 s | not excluded by 16-trial strata; 8-trial strata are reported |

## 3. Data
- ds006171 (Melcón et al. 2024, no-cue task, CC0). Epochs: `experiments/tg_jitter_audit/out/prep_eog/sub-*.npz`.
- Everything upstream of the estimator is round 21 #1's, imported from `experiments/late_location/run.py`, not copied: loader, trial-to-events join (code sequence and contrast asserted), kept Gabor trials with a contrast and an answer, the 37 most posterior channels, two 62.5 ms bins over 100–225 ms, HEOG and VEOG bins of the same window regressed out within each training fold, and the common decoder with equal weight to the four side × awareness cells (5-fold, 2 repeats).
- One block is copied because per-trial scores are needed (`scores`). `run.py check` asserts that it reproduces round 21 #1's `window_auc` to 1e-9 for every subject.
- Label-free check (`run.py check`): 30 subjects have ≥ 100 kept Gabor trials (median 304 of 400 stimulus trials). All-trial side AUC at 100–225 ms is 0.592 with this pipeline's pooled decoder (planner's throwaway script: 0.612).

## 4. Measure
- **Strata:** blocks of 16 consecutive stimulus trials in file order (catch and rejected trials count toward the 16), split by Gabor side. At 2.43 s per trial a block is about 39 s. A stratum holds about 5 kept trials. 6.9% of blocks exceed 60 s (max 138 s; about 3 breaks per subject), so some strata span a break.
- **Signed evidence:** e = the trial's cross-validated decoder score, signed toward its true side.
- **Contrast (rival c):** e is residualised on ln contrast within side. The slope is fitted inside the strata (evidence and ln contrast both centred by stratum), so slow drift does not shape it. It uses no answer.
  - Change from the spec's wording ("residualised on ln contrast within side"): the slope is the within-stratum one. A slope fitted across the session would mix the contrast effect with the drift under audit.
- **A trial's share of the side AUC:** g = the fraction of opposite-side trials that the trial is ordered correctly against, averaged with equal weight over the seen and the unseen opposite-side trials.
  - Identity, asserted in `check`: with no strata, [mean g(seen) − mean g(unseen)] summed over the two sides equals AUC(seen) − AUC(unseen) exactly. So the measure is in round 21 #1's units.
- **D_w (primary):** the seen − unseen mean of g inside each stratum, strata weighted by n_seen·n_unseen/n, per side, summed over the two sides. Strata with only seen or only unseen trials add nothing.
- No ratio statistic is used.
- **Group:** mean of D_w over subjects, two-sided 95% t-interval (spec rule 1).

## 5. Calls
- **TRIAL-SPECIFIC** if the 95% lower bound > 0.042 (one third of 0.127).
- **SLOW-STATE** if the 95% upper bound < 0.085 (two thirds). The label only means "no within-stratum effect of that size": a world with no seen advantage at all also gets it (NULL world 100%). It is not evidence that a slow state exists. That evidence would have to come from the gap D_match − D_w, which is reported as an interval only (kill-test values: slow world +0.106, trial-specific +0.006, NULL −0.002).
- **INCONCLUSIVE** otherwise, and also if both hold (an interval wholly inside 0.042–0.085), or below the subject floor.
- The call rests on D_w at 16-trial strata alone.

## 6. Kill test (label-free; `killtest.py`)
Only behaviour totals are read (hits and misses per subject, `experiments/ds006171_r/killtest.py` `counts()`). The measurement, eligibility, interval and call are `run.py`'s, unchanged.

**Pseudo-answers (the same in every world):** a logistic model of ln contrast plus a planted slow latent state.
- State: Gaussian noise over the stimulus-trial sequence, smoothed (kernel SD 32 trials, about 78 s), cut at its median: sensitive or insensitive epoch. Epochs last minutes.
- Answer score = 0.5 × z(ln contrast) + 2.5 × state + logistic noise. The top trials, at the subject's real hit count, are pseudo-seen.

**Worlds:**
| World | What is planted | Tuned to |
|---|---|---|
| NULL (reported, not gated) | nothing | – |
| TRIAL-SPECIFIC | code thinned on pseudo-unseen trials | contrast-matched difference (round 21 #1's estimator) = 0.127 |
| SLOW-STATE | code thinned on insensitive-epoch trials, whatever the answer | contrast-matched difference = 0.127 |
| BOUND-0.042 | as TRIAL-SPECIFIC, weaker | mean D_w = 0.042 |
| BOUND-0.085 | as TRIAL-SPECIFIC, weaker | mean D_w = 0.085 |

- **Thinning (the spec's):** a trial of the thinned class is picked with probability q. Picked left and right trials swap their early segments (EEG and EOG together).
- **Give-back (added by the builder, world construction only):** the code removed is added to the other class as the leave-one-subject-out group pattern, so the all-trial code is kept. Round 21 #1's kill test was ruled on this point: a world that deletes observed code is not a possible world.
- **Tuning (`killtest.py calib`, label-free, 40 draws on a grid of q, not the gated run):** q = 0.366 (TRIAL-SPECIFIC), 0.964 (SLOW-STATE), 0.156 and 0.273 (bounds). All-trial AUC stays within 0.583–0.619 of the untouched 0.596.
- The slow world was buildable: at q = 0.964 the matched difference is 0.127 and D_w is about 0.02 (epoch borders inside strata).

**Gates (exactly the spec's four; 1,000 studies per world):**
| Gate | Rule | Arithmetic showing it can pass |
|---|---|---|
| 1 | TRIAL-SPECIFIC world called TRIAL-SPECIFIC ≥ 0.80 | Truth D_w 0.120. Needs D̂ > 0.042 + 2.045 × 0.0185 = 0.080. Spread of D̂ over studies about 0.014: z 2.9, passes 0.998 |
| 2 | SLOW-STATE world called SLOW-STATE ≥ 0.80 | Truth 0.020. Needs D̂ < 0.085 − 2.045 × 0.0145 = 0.055. z 2.5, passes 0.994 |
| 3 | BOUND-0.042 world called TRIAL-SPECIFIC ≤ 0.07 | Truth on the bound: 0.025 by construction of a 95% interval. Lower here, because the interval's SE (about 0.016) includes fixed between-subject spread that the study-to-study spread (about 0.013) does not |
| 4 | BOUND-0.085 world called SLOW-STATE ≤ 0.07 | As gate 3: 0.025 or lower |

- The SEs in the arithmetic are label-free: the spec's 0.014, the 0.0113 of `run.py check` on random pseudo-labels, and the 0.012–0.021 interval SEs of a 6-study smoke run.
- No other gate is run. One run. No gate changes after launch. If a gate fails, the study is dropped with no re-cut.

**Limits of the kill test:**
- **The slow world's answers cluster far more than the real ones.** Pseudo-answer lag-1 autocorrelation is +0.277; the real one is +0.045 (planner, behaviour only). The seen share is 52 points higher in sensitive epochs. A planted state independent of the real contrast needs this to reach 0.127. A real staircase would instead hold the hit rate level and move the contrast. Clustering costs information (median pair information 47 against 63 with random labels), so the worlds are harder than the real data on this point.
- The slow world needs q near 1: the code is inverted, not just absent, in insensitive epochs. It is a stress test, not a likely world. **Gate 2 does not validate a realistic slow world:** a reviewer's label-free probe (state = slow real ln contrast, lag-1 +0.01 to +0.08) reached a matched difference of only +0.03 to +0.07, even with full inversion.
- The planted pattern is the same for every subject, and labels do not depend on the EEG.
- Kill-test SEs are sampling-only. Real power is budgeted at SE 0.018 (section 7).

**Result:** see section 10 (filled after the single run).

## 7. Floor and power
- Subject eligibility: round 21 #1's rules (≥ 100 kept Gabor trials, every side × awareness cell ≥ 15, median ≥ 10 matched pairs per hemifield), plus pair information ≥ 10 on each side at 16-trial strata. No rule is relaxed to reach the floor.
- Floor: ≥ 24 eligible subjects, else INCONCLUSIVE.
- Power at a real SE of 0.018 (spec): truth 0.127 → TRIAL-SPECIFIC 0.99; truth 0 → SLOW-STATE 0.99; truth 0.03 → SLOW-STATE about 0.84. A truth between about 0.03 and 0.095 mostly gives INCONCLUSIVE.

## 8. Outcomes and non-claims
- **TRIAL-SPECIFIC:** the seen advantage survives inside 39 s same-side strata, by at least a third of its size. It removes the cheapest deflation of the fixed-contrast result and sets the estimator for study 3.
  - Not claimed: that no state is involved. States that change faster than 39 s give the same result (rival d).
  - Not claimed: awareness causes the stronger code. A stronger first response could cause the report.
- **SLOW-STATE:** the within-stratum difference is below two thirds of 0.127. On its own this is not evidence of a slow state and not a warning for staircase designs; it is read as a slow-state effect only if the D_match − D_w interval (reported, no call) is clearly above 0.
  - Not claimed: that the difference is zero, or that round 21 #1's numbers were wrong. The call is a bound.
- **INCONCLUSIVE:** no claim. The estimate and interval are reported.
- Secondaries, reported as intervals with no call: 8- and 32-trial strata, no strata, and the contrast-matched difference on the same scores, and the gap D_match − D_w. D_all (no strata) is labelled not comparable with D_w: it reads −0.022 in NULL, probably because the within-stratum contrast slope is applied to between-stratum contrast (not verified). No other window, channel set, decoder, stratum size or bound will be tried after the answers are read.
- One dataset, one lab, a report task. Prior art is unverified (one search summary; spec).

## 9. Before sealing
1. `python -I run.py check` passes (join, scorer equality, identity). Done once, label-free.
2. `python -I run.py manifest` writes `inputs_manifest.txt`.
3. Independent pre-seal review of this file, `run.py` and `killtest.py`.
4. Read the prior art in full, or keep it marked unverified.
5. The coordinator seals the files in `run.py` `FILES_SEALED` in `docs/prereg/HASHES.txt`: this file, `run.py`, `killtest.py`, `out/killtest.json`, `inputs_manifest.txt`, and the five upstream files.
6. `run.py run` then refuses to start unless every hash is sealed, the kill test passed, the manifest matches, `out/result.json` does not exist, and each subject's seen and unseen totals equal `counts()` (this checks the join; polarity is checked by requiring false alarms < correct rejections in each subject) and the totals used in the kill test.

## 9b. Pre-seal review fixes (2026-12-08)
Applied to the wording and to `run()` output only: the SLOW-STATE meaning, the D_match − D_w secondary, the D_all label, the FA < CR polarity raise, the block-length note and the AUC range. `killtest.py` and `out/killtest.json` are unchanged.

## 10. Kill-test result
Run once, 2026-12-08: `killtest.py part 0` and `part 1` side by side (500 studies each, 2 processes, about 4 min), then `merge`. 1,000 studies per world. No gate, bound, world or estimator was changed after launch. Output: `out/killtest.json`.

| World | TRIAL-SPECIFIC | SLOW-STATE | INCONCLUSIVE | mean D_w | spread over studies | matched difference (round 21 #1's estimator) |
|---|---|---|---|---|---|---|
| NULL (not gated) | 0.000 | 1.000 | 0.000 | −0.001 | 0.015 | −0.003 |
| TRIAL-SPECIFIC | **0.980** | 0.000 | 0.020 | +0.118 | 0.016 | +0.124 |
| SLOW-STATE | 0.001 | **0.987** | 0.012 | +0.022 | 0.015 | +0.128 |
| BOUND-0.042 | **0.023** | 0.762 | 0.215 | +0.041 | 0.015 | +0.042 |
| BOUND-0.085 | 0.590 | **0.016** | 0.394 | +0.083 | 0.016 | +0.085 |

| Gate | Value | Result |
|---|---|---|
| 1. TRIAL-SPECIFIC world called TRIAL-SPECIFIC ≥ 0.80 | 0.980 | PASS |
| 2. SLOW-STATE world called SLOW-STATE ≥ 0.80 | 0.987 | PASS |
| 3. BOUND-0.042 world called TRIAL-SPECIFIC ≤ 0.07 | 0.023 | PASS |
| 4. BOUND-0.085 world called SLOW-STATE ≤ 0.07 | 0.016 | PASS |

**Kill test: PASS.**

Notes:
- The slow world does what the audit fears: the contrast-matched estimator reads +0.128 there, and D_w reads +0.022.
- The bound worlds landed at 0.041 and 0.083, not exactly 0.042 and 0.085 (calibration error of 40 draws). For gate 4 this is the harder side; for gate 3 it is the easier side, by about 0.05 SE.
- Eligible subjects per study: median 27, minimum 24 (the floor). The clustered pseudo-answers leave some subjects short of a cell or of pair information. Real answers cluster far less, and round 21 #1 had 30 eligible.
- The interval's SE (0.014–0.020) is close to or above the study-to-study spread (0.015–0.016).
- The unstratified, unmatched difference (`D_all`) reads −0.022 in the NULL world, where the matched difference and D_w read 0. Pseudo-seen trials have higher contrast, and that is the only route to this number; its cause was not examined. `D_all` is a secondary and is not contrast-matched: read it with care.
