# Round 22 #1 (AUDIT): is a seen stimulus's late location code carried by the eyes? (DESIGN DRAFT, not sealed)

Status: draft, 2026-12-08. Fable round 22, ranked first. The look detector's label-free check passed. **The kill test ran once and FAILED one gate by a hair (WEAK false GAZE-BORNE 0.051 against ≤ 0.05; section 6); a coordinator ruling is needed before any sealing.** No seen/unseen answer (124/125) has been paired with any trial for this study; `run.py run` has not been run.

## 1. Question and claim audited
- **Claim:** a late location code on seen trials reflects cortical maintenance or broadcast (Salti 2015; our round 21 #1: seen late AUC 0.623 at 300–550 ms).
- **Generic flaw:** with a delayed report, observers may look back to where the seen stimulus was. Regressing EOG out removes the eye's own potential, not what a gaze or attention shift does to posterior EEG. In round 21 #1, HEOG alone decoded side on seen trials (0.612).
- **Question:** in ds006171, how much of the seen-trial late side code is kept on seen trials **with no detectable horizontal eye movement**?
- Seen trials only. No seen − unseen contrast is made, so round 21 #1 is not re-run.

## 2. Rivals (stated first)
| Rival | Late share R_late on look-free seen trials | Early share R_early |
|---|---|---|
| a. Neural: the code does not need a look | about 1 (≥ 0.75) | about 1 |
| b. Gaze-borne: the code sits on trials with a look | ≤ 0.33 (falls to about the unseen level, 0.040 / 0.123) | about 1 (no look exists before 400 ms) |
| c. Weaker trials: a look marks a strongly seen trial; look-free seen trials are weak ones | low | low too |
| d. Cleaner trials: look-free trials are less noisy | above 1 | above 1 |
| e. Detector blind: HEOG too noisy to find looks | about 1 whatever is true | about 1 |

- c and d are separated from a and b by the early window, where the same trial split is applied.
- e is the detector check (section 4) and the HIDDEN world (section 6). A slow gaze drift below the detector's threshold stays possible and is stated as a limit.
- The report screen (onset 300–330 ms) is the same for both sides; answer positions are independent of Gabor side.

## 3. Data (label-blind, on disk, CC0)
- `tg_jitter_audit/out/prep_eog/sub-*.npz`: 128 channels, 64 Hz, with HEOG and VEOG waveforms. Kept trials already have no HEOG step > 20 µV in −100 to 400 ms (round 19 rule).
- Trial set, features and decoder are those of round 21 #1, imported from `late_location/run.py`: kept Gabor trials with a contrast; 37 most posterior channels; 62.5 ms bins; late 300–550 ms (4 bins), early 100–225 ms (2 bins); HEOG and VEOG bins regressed out within training folds; one common shrinkage-LDA decoder with equal weight to the four side × awareness cells; 5 folds × 2 repeats.
- No contrast matching: there is no seen-vs-unseen comparison to protect.

## 4. Look detector and its check
- **A look:** a HEOG split-half step (mean of the next 47 ms minus mean of the previous 47 ms) larger than **20 µV** anywhere in **300–790 ms**. This is the round 19 rejection rule, moved to the later window. The window is the one stated in the round 22 plan; it covers the feature window plus the time by which the all-trial gaze effect is back at zero.
- "Look" therefore means any horizontal eye movement, towards or away from the Gabor. Look-free means the eyes stayed still to 790 ms.
- **Check (label-free; Gabor side and nominal catch side only; `run.py lookcheck`, `out/lookcheck.json`):**

| Criterion | Rule | Result |
|---|---|---|
| C1 looks follow the Gabor's side | share of looks whose largest step points to the Gabor side > 0.5, sign-flip p < 0.05 | 0.535 [0.505, 0.567], p .016 |
| C2 catch looks do not follow the nominal side | p ≥ 0.05 | 0.497, p .52 (22 subjects with ≥ 5 catch looks) |
| C3 no signed HEOG left on look-free trials | signed shift (400–790 minus 200–350 ms, towards the Gabor) has a 95% CI that includes 0 and ends below 1 µV | −0.02 µV [−0.46, +0.39] |
| C4 enough look-free trials | ≥ 24 subjects with ≥ 40 look-free Gabor trials | 30 of 30 (median 212) |

- **Check: PASS.** Look rate 0.28 of Gabor trials (range 0.02–0.66). Signed shift on look trials +4.8 µV [0.8, 9.1]: the whole all-trial gaze effect sits on detected looks.
- **Stated honestly:** the 20 µV threshold and the check were written after a label-free look at thresholds 12–40 µV (direction share 0.52–0.54 at all of them; residual near 0 from 16 µV up). 20 µV was kept because it is the existing rule, not because it scored best (25 µV did). C1 is weak: most looks are unrelated to the Gabor's side (they probably go to the answer positions).
- C3 has a limit: choosing trials with small steps also selects noise that hides a small steady drift. The check shows no drift in the mean, not none in any trial.

## 5. Measure and calls
- Per subject and window: AUC (right vs left) of the held-out decoder scores on (i) all seen trials, (ii) look-free seen trials.
- **R = (mean look-free AUC − 0.5) / (mean all-seen AUC − 0.5)**, a ratio of group means. 95% CI from one bootstrap over subjects (10,000), shared by R_late, R_early and I = R_late − R_early. Seed 20261212.
  - Why a ratio of means: per-subject ratios are unstable when a subject's all-seen AUC is near 0.5.
- Calls, tested in this order:
  1. **INCONCLUSIVE** if fewer than 24 eligible subjects, or the all-seen AUC is not above 0.5 in either window (sign-flip p < 0.05 and CI above 0): nothing to audit.
  2. **REVERSED** (opposite sign): look-free late AUC significantly **below** 0.5. Reported as an anomaly, never as GAZE-BORNE.
  3. **NEURAL:** CI lower bound of R_late > 0.5. Tags: "partly reduced" if the upper bound < 1; "higher without looks" if the lower bound > 1; "cleaner-trial rival not excluded" if R_early's lower bound > 1; "ocular not excluded" if HEOG alone still decodes side on look-free seen trials.
  4. **GAZE-BORNE:** CI upper bound of R_late < 0.75 **and** CI upper bound of I < 0 (the late code falls more than the early code).
  5. **WEAKER-TRIALS:** R_late upper bound < 0.75 but I not below 0. The loss is not gaze-specific (rival c).
  6. **INCONCLUSIVE** otherwise.
- Why 0.5 and 0.75: rival a predicts ≥ 0.75 and rival b ≤ 0.33; 0.5 lies between them. A CI wholly inside 0.5–0.75 is called NEURAL with the "partly reduced" tag.

## 6. Kill test (label-free, `killtest.py`; 1,000 runs, one process)
Pseudo-seen labels at each subject's real hit rate (behaviour totals only). Look flags are the real detector output. "Thin" = permute the window's features among two thirds of the look-free pseudo-seen trials, so they keep one third of their side code. "Give back" = add the deleted code to pseudo-seen look trials (leave-one-subject-out group pattern; one constant per window, set so the all-trial AUC equals the untouched data's).

| World | Truth | Gate |
|---|---|---|
| NEURAL | random labels, data untouched: R_late = 1 | NEURAL ≥ 0.80; GAZE-BORNE ≤ 0.05 |
| GAZE | late window thinned and given back | GAZE-BORNE ≥ 0.80; NEURAL ≤ 0.05 |
| HIDDEN | GAZE, with 30% of looks hidden from the measurement | NEURAL ≤ 0.05 |
| WEAK | early **and** late thinned and given back (label-linked amplitude confound) | GAZE-BORNE ≤ 0.05 |
| AMP | data untouched; labels follow contrast, late amplitude and the look flag | GAZE-BORNE ≤ 0.05 |
| LAPSE | data untouched; labels come in runs along the session and follow the look flag | GAZE-BORNE ≤ 0.05 |

REVERSED must stay ≤ 0.05 in every world. Gates were fixed before the full run.

Results (1,000 runs, 931 s; 26–28 eligible subjects per run; about 99 look-free pseudo-seen trials per subject, 90 in AMP and LAPSE):

| World | NEURAL | GAZE-BORNE | WEAKER-TRIALS | REVERSED | INCONCLUSIVE | mean R_late | mean R_early |
|---|---|---|---|---|---|---|---|
| NEURAL | **0.990** | 0.000 | 0.000 | 0.000 | 0.010 | 1.00 | 0.88 |
| GAZE | 0.000 | **0.989** | 0.011 | 0.000 | 0.000 | 0.18 | 0.88 |
| HIDDEN | **0.034** | 0.920 | 0.006 | 0.000 | 0.040 | 0.50 | 0.94 |
| WEAK | 0.000 | **0.051** | 0.948 | 0.001 | 0.000 | 0.18 | 0.23 |
| AMP | 0.942 | **0.000** | 0.000 | 0.000 | 0.058 | 0.94 | 0.91 |
| LAPSE | 0.924 | **0.000** | 0.000 | 0.000 | 0.076 | 0.96 | 0.89 |

**Kill test: FAIL, on one gate.** WEAK gave a false GAZE-BORNE call in 51 of 1,000 runs (0.051; gate ≤ 0.05). Every other gate passed: both detections 0.99, HIDDEN false NEURAL 0.034, AMP and LAPSE 0.000, REVERSED at most 0.001. SD of R_late over runs 0.08–0.12, better than the plan's 0.155.
- The miss is 1 run in 1,000 and the binomial error of the rate is 0.007, so the true rate is not distinguishable from 0.05. Under the standing rule the gate is not re-cut and no second run is made. The decision is the coordinator's.
- Run log: the first launch was stopped by the session's 10-minute limit at run 700, before any output file was written. The identical script and seed were launched again and gave the same counts at runs 630 and 700 (`out_killtest_stopped_at_700.log`, `out_killtest.log`). This is one deterministic run, not a second draw.
- After the launch, `run.py` was edited in the reported secondaries only (HEOG-only and VEOG-only decoding split apart; see below). `load`, `plan`, `scores`, `aucs` and `decide`, which the kill test uses, are unchanged.
- **Label-free side finding:** on look-free trials HEOG alone does not decode side (0.501, SE 0.014), but the VEOG pair does (HEOG + VEOG 0.546, SE 0.014; the same on look trials, 0.545). So round 21 #1's "HEOG-only" figures (0.612 seen) were HEOG + VEOG, and part of that signal is not a horizontal look. The cause is not known (unverified guess: the VEOG pair sits at one eye and picks up lateralised frontal EEG).

Limits of the kill test:
- The real look rate on seen trials is unknown (label-free rate 0.28; AMP and LAPSE raise it to about 0.35). If seen trials have many more looks, fewer look-free seen trials remain and power is lower than shown. The eligibility rule (section 7) then removes subjects, and the floor decides.
- The planted pattern is the same for every subject, so planted worlds understate between-subject spread.
- HIDDEN hides looks at random. A detector that misses looks of a particular kind (small, slow) is not simulated.
- In the untouched data R_early is below 1 (look-free trials decode slightly worse early, label-free). This pushes I up and makes GAZE-BORNE a little harder to reach, not easier.

## 7. Floor and fallbacks (stated in advance)
- Subject eligibility: ≥ 100 kept Gabor trials (label-free, 30 of 35); every side × awareness cell ≥ 15; ≥ 10 look-free seen trials on each side.
- Floor: 24 eligible subjects, else INCONCLUSIVE. No rule is relaxed to reach it.
- Reported whatever the call, changing no call: late AUC on seen trials with a look; HEOG-only and VEOG-only late AUC on all and on look-free seen trials (the "ocular not excluded" tag uses HEOG only); look rate by class; share of seen looks that point to the Gabor; the unseen late AUC from the same scores (descriptive, already public).
- No other threshold, window, channel set or decoder is tried after the answers are read.

## 8. What each outcome means, and what we will not claim
- **NEURAL:** most of the seen-trial late side code is present with the eyes still. This removes saccade-sized looks as the explanation of round 21 #1's seen late code. We will **not** claim the code is free of gaze: a drift under 20 µV, or microsaccades, are below this detector. We will not claim broadcast; attention held at the location without an eye movement fits too.
- **GAZE-BORNE:** the late code sits on trials with an eye movement, more than the early code does. This is a warning for delayed-report decoding. We will **not** claim the decoder reads the eye signal: attention moving with the look gives the same result.
- **WEAKER-TRIALS:** look-free seen trials carry a weaker code from the start. No claim about gaze.
- **REVERSED / INCONCLUSIVE:** no claim.
- In all cases: one dataset, one lab, one HEOG channel pair, no eye tracker. Nothing is claimed about unseen trials or about seen vs unseen.
- Prior art (unverified, search summaries): eye-movement work on awareness concerns microsaccade rate (White & Rolfs 2016; White, Moreland & Rolfs 2022). No hit tests whether looks carry late location decoding. Salti 2015's eye-movement methods must be read in full before sealing.

## 9. Before sealing
1. Independent pre-seal review of this file, `run.py` and `killtest.py`.
2. Read Salti 2015 (eye-movement control) and note it here.
3. `python -I run.py manifest`, then seal the files in `run.py` `FILES_SEALED` (this file, `run.py`, `killtest.py`, `late_location/run.py`, the two imported kill tests, the two prep scripts, `out/lookcheck.json`, `out/killtest.json`, `inputs_manifest.txt`).
4. `run.py run` stops unless: every file is sealed; the look check and the kill test passed; no `out/result.json` exists; every input hash matches the manifest; each subject's seen and unseen totals equal `ds006171_r/killtest.py` `counts()`.

## 10. Decision: DROPPED before sealing (2026-12-07)
- **Why:** the kill test failed a gate fixed before the run. The WEAK world gave a false GAZE-BORNE call in 0.051 of runs; the gate is ≤ 0.05.
- **Rule applied:** the standing rule is drop on fail. No re-cut, no second run, no change to the gate.
- **What happens now:** nothing is sealed, and `run.py run` is never executed. No trial was paired with an answer.
- **Kept, label-free:** the look detector passed its check (`out/lookcheck.json`). The side finding in §6 (VEOG carries side on look-free trials; HEOG alone does not) is recorded as a correction to round 21 #1's ocular wording.
