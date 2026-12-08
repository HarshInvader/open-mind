# Round 24 #1: when a faint vowel is rated "not heard" but named correctly, is the late pattern there?

Status: final for sealing, 2026-12-08 (kill test passed; independent pre-seal review: SEAL, wording fixes applied). No rating or vowel answer has been paired with a decoder output for this study. `run.py run` has not been run. Spec: `experiments/rules/round24_draft.md`, study 1 (sealed alongside; where they differ, this file governs).

## 1. Question
In Sergent et al. 2021 (active session), among trials at −13, −11 and −9 dB rated below the authors' "heard" cut (audibility < 3 of 10), is the late decoder output (250–600 ms) higher when the vowel is named correctly than when it is not?

## 2. Rivals (stated first)
| Rival | Predicts for D (correct − incorrect) |
|---|---|
| a. The late pattern goes with knowing the vowel, whatever the rating | about 0.15 (arithmetic in section 5) |
| b. Naming below the cut happens without the late pattern | about 0 |
| c. Rating-scale leakage: trials rated 1–2 are both more often correct (0.61–0.74 against 0.52 at rated 0) and slightly heard | above 0, for a reason other than (a). **The primary cannot separate (c) from (a).** See below |
| d. Vowel bias: a listener who favours one vowel is correct more often on it | handled by vowel × level terms. See below |
| e. Answer or guessing structure: the answer itself ("E" rather than "A") goes with the late output | can push D either way. See below |
| f. Slow drift in both naming and baseline | handled by block terms (20 blocks) |
| g. Response preparation inside the window | excluded by timing: the answer screen comes ≥ 2 s after onset (round 23 #1 DESIGN.md section 3). The vowel's side is fixed within a block, and block terms are in the model |

**Rival c, in numbers (behaviour only).** For the primary estimator, a late-output difference of size d between trials rated 1–2 and trials rated 0 adds 0.099 × d to D (`run.py check`). If trials rated 1–2 were worth a full "heard" trial (0.77), leakage alone would give D about 0.08. Two secondaries bear on it, as intervals only:
- the same D on trials rated exactly 0, where no leakage is possible. Rival (a) predicts about 0.05 there (0.516 correct, so 6% of correct trials are named beyond guessing, × 0.77). The expected SE is 0.04–0.05, so **this secondary is not expected to separate anything**. It is reported, not read as a test;
- rated 1–2 minus rated 0 at −13 and −11 dB (the spec's secondary). Multiplied by 0.099 it gives the size of D that leakage would explain.

**Rivals d and e, in numbers (behaviour only).** Below the cut, 46% of answers are "A" (range 32–57% over subjects), and "E" is named correctly more often (0.61 against 0.51).
- A pure vowel bias makes the correct label a copy of the vowel. Vowel × level terms remove it: such a subject gets weight 0.
- Vowel "A" has more below-cut trials, so the primary leans on it. An "answered E" effect of size d, the same for both vowels, adds −0.110 × d to D. The secondary with answer × level terms added removes this exactly (its sampling SE is about 3% larger in a shuffled-label pass).
- No-sound control: the same D on no-sound trials rated < 3, correct against the nominal vowel. Nothing was played, so anything but 0 is an artefact of answer structure or of the pipeline.

## 3. What this study is and is not blind to
**Not blind to:**
- Round 23 #1's public result, on the same subjects and the same late output: on no-sound trials, rated ≥ 1 minus rated 0 is +0.046 [−0.055, +0.148]; rated ≥ 3 minus rated 0 is +0.158 [−0.018, +0.334].
- The late output by level code: 0, 0.10, 0.20, 0.65, 1.41, 1.98.
- Behaviour totals: ratings by level, naming by level and rating, and the counts in `out/killtest.json`.
- The paper's Fig 3C source data (20 subjects, 300–400 ms, authors' units): mean "not heard" activity is flat from −13 to −9 dB (−0.69, −0.70, −0.66) and below "heard" (−0.44, −0.35, −0.11). So the below-cut class as a whole is known to sit near the no-sound level.
- Earlier Open Mind results that split Sergent outputs by rating (rounds 20–23).

**Blind to:**
- Any split of a decoder output by vowel answer or by correctness. The correctness column was never read with an output in this project, and the paper reports naming only as a psychometric curve (text search).
- Any split by rating inside the below-cut class at −13 to −9 dB in our outputs.

## 4. Data and measure
- Data: `datasets/local/sergent2021_decoded` (18 subjects, CC BY 4.0). Per-sample decoder output `diag` (no sound vs −5 dB, 10-fold), 500 Hz.
- Late output: mean of `diag` over 250–600 ms, both ends included. Unit: the subject's within-block SD of the late output on no-sound trials (label-free, as in round 23 #1).
- Trials: levels −13, −11, −9 dB, audibility < 3. The cut is the authors' ("ratings at 30% or above being considered as heard"). Median 301 trials per subject, 0.555 correct (SE 0.010).
- Per subject: D_s = least-squares difference, correct minus incorrect, with block terms and vowel × level terms. Weight w_s = sum of squared residual labels (labels, blocks and cells only).
- Group: D = weighted mean of D_s. Two-sided 95% t-interval over subjects, weighted variance, effective n − 1 degrees of freedom (round 23 #1's `group`, unchanged).
- Subjects: at least 10 correct and 10 incorrect below-cut trials. All 18 qualify.
- Reused unchanged from the sealed `experiments/false_alarm_late/run.py`: file list, window mean, block-centring, unit, group interval. That file is in this study's seal list.

## 5. Calls
- **LINKED-BELOW-CUT** if the 95% lower bound > 0.
- **BELOW-FULL-SIZE** if the 95% upper bound < 0.15.
- **INCONCLUSIVE** otherwise, and also if both hold (an interval wholly inside 0–0.15).
- The call rests on D at 250–600 ms alone.
- **Where 0.15 comes from (spec):** 0.555 correct means 11% of below-cut trials are named beyond guessing, which is 20% of the correct ones. A "heard" trial is worth 0.77 over these trials. 0.20 × 0.77 = 0.15.
- **No-effect world:** it earns BELOW-FULL-SIZE, which says only that D is under 0.15. That is true there.

## 6. Kill test (label-free; `killtest.py`)
- In each level × vowel cell, a random subset of the cell's trials is drawn at the subject's real below-cut count, and pseudo-correct labels are drawn inside it at the real correct count. Only those totals come from behaviour.
- Plant: the subject's −5 dB minus no-sound wave, scaled so its 250–600 ms mean is D × the subject's unit, added to pseudo-correct trials.
- Worlds: D = 0 and D = 0.15. 1,000 studies each. The estimator and call rule are those of `run.py`, unchanged.
- **Gates (the spec's four, no others), with the arithmetic written before launch.** Spec SE 0.033, t 2.11, so the half-width h is 0.070. Because "both hold" is INCONCLUSIVE, BELOW-FULL-SIZE needs D̂ ≤ 0.070 and LINKED-BELOW-CUT needs D̂ ≥ 0.080.

| Gate | Rule | Arithmetic | Expected |
|---|---|---|---|
| G1 | BELOW-FULL-SIZE ≥ 0.80 at D = 0 | D̂ ≤ 0.070; z 2.1 | 0.98 |
| G2 | LINKED-BELOW-CUT ≥ 0.80 at D = 0.15 | D̂ ≥ 0.080; z 2.1 | 0.98 |
| G3 | LINKED-BELOW-CUT ≤ 0.07 at D = 0 | D̂ ≥ 0.080; z 2.4 | 0.01; at most 0.025 for a calibrated interval |
| G4 | BELOW-FULL-SIZE ≤ 0.07 at D = 0.15 | D̂ ≤ 0.070; z 2.4 | 0.01; at most 0.025 |

- If the kill-test SE came out at 0.040 (h 0.084), G1 and G2 would need D̂ on the right side of 0.066; z 1.6, expected 0.95.
- One run. No gate changes after launch. If a gate fails, the study is dropped with no re-cut.
- **Result (single run, 2026-12-08, `out/killtest.json`, log `out/killtest.log`): PASS.** G1: 0.977. G2: 0.963. G3: 0.003. G4: 0.004. Kill-test SE 0.032 (the spec's anchor was 0.033); mean estimate −0.000 at D = 0 and +0.149 at D = 0.15. Nothing was changed after launch.

## 6b. Known limits of the kill test
- Pseudo-labels are exchangeable, so G3 and G4 test only interval calibration. True D that varies between subjects is not simulated; the spec budgets the real SE at 1.3 × sampling (0.043), which gives 0.92 power in each world.
- Block clustering of the real answers costs almost nothing: real weights sum to 1,220 against a mean of 1,227 in the kill test (answers, blocks and cells only).
- The real below-cut trials are picked by rating, not at random. Their spread is likely no larger than a random subset's (the level-wide SD is 1.01–1.18 against 0.93 for no sound). Not checked, since checking would pair ratings with outputs.
- Many blocks span two decoder folds, so block terms leave fold offsets in. This is noise, and the kill test includes it.
- `out/killtest.json` stores the hashes of `run.py`, `killtest.py` and the reused module. `run` stops if any has changed.
- A 20-study plumbing pass with another seed was run before launch (`out/killtest_smoke.json`); it is not a verdict.

## 7. Floor
- At least 15 eligible subjects, or the result is INVALID.
- `run` stops if the behaviour totals, the eligible set or the code hashes differ from those stored by the kill test, if any sealed file or input file has changed, or if `out/result.json` exists.

## 8. What each outcome means, and what we will not claim
- **LINKED-BELOW-CUT** means: among faint vowels rated below the authors' cut, the late output is higher on correctly named trials. So the authors' "not heard" class contains trials with more of the late pattern, and they are the ones named correctly. We will not claim:
  - that these trials were unheard. Trials rated 1–2 are in the class (rival c), and the rated-0 interval is not expected to settle it;
  - "identification without awareness with a late signature", or the reverse;
  - that the link is to naming rather than to the answer given, unless the answer-terms interval's lower bound is > 0;
  - that it is of full size, unless the interval says so.
- **BELOW-FULL-SIZE** means: D is below 0.15. Vowels are named above chance below the cut (0.555) without the heard-size late pattern that rival (a) predicts on the trials named beyond guessing. We will not claim:
  - that there is no link. A true D of 0.05 gives this call in most runs;
  - that rival (a) is excluded, unless the answer-terms interval's upper bound is also < 0.15 (the answer bias, about −0.110 × d, pushes toward this label);
  - anything against a graded account. The 0.15 assumes that 11% of trials are known and the rest guessed, and that unheard trials sit at 0. If knowing is graded, (a) predicts less than 0.15.
- **INCONCLUSIVE:** no claim. A true D near 0.075 gives this. An interval wholly inside 0–0.15 is also given this label and reported as it stands.
- **Rival (pre-seal review): trial-wise effective sound strength.** The noise is continuous and not frozen, so effective masking varies trial by trial at a fixed level, and the decoder reads any sound-evoked difference at 250–600 ms. Stronger effective sound could drive both naming and the output. This is not separable here, so LINKED does not show a report-specific late pattern.
- **Secondaries (intervals only, no call, no effect on the verdict):** D at 100–248 ms; D on trials rated 0; D with answer × level terms added; rated 1–2 minus rated 0 at −13 and −11 dB; the no-sound control.
- One dataset, 18 subjects, decoder outputs from our port of the authors' pipeline. The link is a correlation across trials.

## 9. Before sealing
1. Kill test: all four gates pass (`out/killtest.json`).
2. `python -I run.py check` and `python -I run.py manifest`.
3. Independent review of DESIGN.md, run.py and killtest.py. If review changes `run.py` or `killtest.py`, the stored hashes no longer match and `run` refuses; the coordinator decides what follows.
4. Write the prereg; seal DESIGN.md, run.py, killtest.py, out/killtest.json and inputs_manifest.txt in `docs/prereg/HASHES.txt` (`experiments/false_alarm_late/run.py` is already sealed).
5. Only then `python -I run.py run`, once.
