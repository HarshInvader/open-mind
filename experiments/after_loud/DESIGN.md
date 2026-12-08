# Round 24 #3: is the late "sound" pattern to a threshold sound larger or smaller just after a loud trial?

Status: final for sealing, 2026-12-08 (kill test passed; pre-seal review fixes applied as wording). The real after-loud vs after-quiet contrast has not been computed or printed at any stage. `run.py run` has not been run. Spec: `experiments/rules/round24_draft.md`, study 3.

**Governance.** The planner flagged this study as close to round 21 #2 (`experiments/trial_history/`, dropped at its kill test). The coordinator ruled that it is not a re-cut: it uses another dataset (Sergent 2021, not ds006171) and a stimulus factor set by the experimenter (the previous trial's sound level), not the previous report.

**Label-free, but preregistered.** Only sound-level codes, block numbers and two timing columns are read. No rating or answer is read by any code in this folder. The contrast is still a result, so it is sealed before it is computed.

## 1. Question
In Sergent et al. 2021 (active session), on trials at −11, −9 and −7 dB, does the late decoder output (250–600 ms) differ when the previous trial was loud (−7 or −5 dB) from when it was quiet (no sound or −13 dB)?

## 2. Rivals (stated first)
| Rival | Predicts for D (after loud − after quiet) |
|---|---|
| a. Fixed signature: the late pattern depends on the current sound only | within ±0.19 (25% of the 0.76 mean target output) |
| b. Surprise: a sound after quiet gives a larger pattern, as the P300 does | below 0 |
| c. Expectation or lingering ignition: a loud trial primes the next | above 0 |
| d. Carry-over from the previous trial's own response: its late wave, its rating movement or the return to baseline spills into this trial's decoder output | either sign, and present without a sound and before onset. Two tags, section 5 |
| e. Slow drift in the output, lined up with a constrained level order | handled by block and position-in-block terms |
| f. Level mix: the level order is constrained (P(level given previous level) is 0.11–0.21), so the two groups can hold different levels | handled by level terms |
| h. Shared trial order (pre-seal review): most subjects got the same level, vowel and delay sequence. After-loud target trials hold about 10.9 points fewer vowel-2 trials (17 of 18 subjects), and vowel 2 raises the late output by about 0.10. This is a fixed bias of about −0.011 (up to −0.022) that the subject interval cannot see, because the kill test shuffles each subject independently | about −0.01 to −0.02. Section 8 |
| i. Response-period activity: the sound comes 1–3 s after the previous rating click and at least about 4.5 s after the previous sound | either sign; tested only by the no-sound tag |
| g. Report history: after a loud trial the previous report is almost always "heard" | not separable from the stimulus factor here. Section 8 |

## 3. Data and measure
- Data: `datasets/local/sergent2021_decoded` (18 subjects, CC BY 4.0). Per-sample decoder output `diag` (no sound vs −5 dB, 10-fold), 500 Hz.
- Late output: mean of `diag` over 250–600 ms, both ends included, divided by the subject's within-block SD of that mean on no-sound trials (the unit of round 23 #1).
- True predecessor: the trial before, in the same block, ending within 10 timing samples of this trial's start. 94% of trials have one. The others (first of a block, or after a rejected trial) are left out.
- Trials used: −11, −9 or −7 dB, with a true predecessor that was loud (−7, −5 dB) or quiet (no sound, −13 dB). A previous −11 or −9 dB trial is left out. Median 130 after loud and 155 after quiet per subject (minimum 117 and 129).
- Per subject: D_s = least-squares difference, after loud minus after quiet, with block terms, level terms and one linear position-in-block term (minutes into the block).
- Weight: w_s = sum of squared labels after the terms are removed. It is proportional to the inverse sampling variance and uses codes, order and blocks only.
- Group: D = weighted mean of D_s; two-sided 95% t-interval over subjects (weighted variance, effective n − 1 degrees of freedom).
- Window means, block-centring, the SD unit, the weighting and the interval are imported unchanged from the sealed `experiments/false_alarm_late/run.py`. That file is in the inputs manifest.

## 4. Calls
The call rests on D at 250–600 ms alone. Each label states only what the interval shows.

| Label | Condition | What it is evidence for |
|---|---|---|
| AFTER-LOUD-LARGER | lower bound > 0, interval not inside ±0.19 | the late output is larger after a loud trial |
| AFTER-LOUD-SMALLER | upper bound < 0, interval not inside ±0.19 | it is smaller after a loud trial |
| AFTER-LOUD-LARGER+WITHIN-25% (or SMALLER+) | interval excludes 0 and lies inside ±0.19 | a difference of that sign, smaller than 0.19 |
| FLAT-WITHIN-25% | interval lies inside ±0.19 and includes 0 | the difference is under 0.19 either way; not that it is 0 |
| INCONCLUSIVE | none of these | nothing |
| INVALID | floor not met | nothing |

- The compound labels (…+WITHIN-25%) are a deviation from the spec's label set, added so that each label says only what its interval shows.

- "25%" is 0.19 no-sound SD units, fixed in the spec. `check` gives the mean target output as 0.76 from level codes alone, so 0.19 is 25% of it.
- **No-effect world:** it earns FLAT-WITHIN-25%, which says only that |D| < 0.19. That is true there. It earns a directional label in 5% of runs (2.5% each way), which is the false-call rate the gates measure.

## 5. Tags for carry-over (rival d). Intervals, no gates
- **CARRY-OVER-SEEN-ON-NO-SOUND-TRIALS:** the same contrast on no-sound trials (median 55 after loud, 35 after quiet), 250–600 ms. Set if its 95% interval excludes 0. SE about 0.06.
- **BASELINE-DIFFERS-BEFORE-ONSET:** the same contrast on the target trials at −400 to 0 ms, in the same unit. Set if its 95% interval excludes 0. SE about 0.013.
- **The baseline tag is nearly blind (pre-seal review).** The authors baseline-correct each epoch over −500 to 0 ms (`SoundConsciousEEG_PreProcessing.m`). A sustained pre-onset offset is removed there and reappears in 250–600 ms with the opposite sign, so the baseline interval will read near 0 whatever the carry-over. Only the no-sound tag (SE about 0.06) tests carry-over.
- A tag is printed beside the label. With a tag set, a directional label is not separated from carry-over.
- With no carry-over, each tag is set by chance in 5% of runs.
- An unset no-sound tag does not exclude carry-over under about 0.12.
- The no-sound contrast is not subtracted from D (the spec dropped that: SE 0.077).

## 6. Kill test (`killtest.py`; the real contrast is never computed)
- Pseudo history: within each block, the previous-trial levels are shuffled among the trials that have a true predecessor. Each block keeps its mix of previous levels, and no trial keeps a link to what came before it.
- Plant: D × the subject's unit is added to the late output of the pseudo after-loud target trials.
- Worlds: D = 0, +0.19, −0.19, +0.25. 1,000 studies each. The estimator and call rule are those of `run.py`, unchanged.
- **Gates (the spec's six, and no others).** Arithmetic uses the spec's kill-test SE of 0.033 and t = 2.11, so the half-width is 0.070.

| Gate | Rule | Null-world arithmetic | Expected |
|---|---|---|---|
| G1 | plain FLAT-WITHIN-25% ≥ 0.80 at D = 0 | inside ±0.19 needs \|D̂\| < 0.120 (z 3.6, 0.999); including 0 needs \|D̂\| < 0.070 (0.95) | 0.95 |
| G2 | LARGER ≥ 0.80 at D = +0.25 | needs D̂ > 0.070; (0.25 − 0.070) ÷ 0.033 = z 5.5 | above 0.999 |
| G3 | LARGER ≤ 0.07 at D = 0 | one tail of a 95% interval | 0.025 |
| G4 | SMALLER ≤ 0.07 at D = 0 | one tail | 0.025 |
| G5 | interval inside ±0.19 ≤ 0.07 at D = +0.19 | truth on the bound: one tail | 0.025 |
| G6 | interval inside ±0.19 ≤ 0.07 at D = −0.19 | truth on the bound: one tail | 0.025 |

- Counting takes the stricter reading each time: G1 counts the plain label only; G2–G4 count the direction in any label; G5–G6 count the interval lying inside ±0.19 in any label.
- If the kill-test SE came out at 0.045, G1 would still give about 0.93 and G2 above 0.99. G3–G6 fail only if the interval is miscalibrated (a true rate above about 0.055).
- One run. No gate changes after launch. If a gate fails, the study is dropped with no re-cut.
- A 50-study `smoke` run (plumbing only, never a verdict) was made before launch; `out/killtest_smoke.json`.
- **Result (single run, 2026-12-08, `out/killtest.json`, log `out/killtest.log`): PASS.** G1: 0.946. G2: 1.000. G3: 0.030. G4: 0.022. G5: 0.023. G6: 0.026. Kill-test SE 0.035 (the spec's anchor was 0.033; the position term and the regression cost a little). Nothing was changed after launch.

## 7. Floor and guards
- A subject needs at least 40 target trials after loud and 40 after quiet. At least 15 such subjects, or the result is INVALID. From level codes, all 18 qualify.
- `run` stops unless all five sealed files match `docs/prereg/HASHES.txt`, the kill test passed, the inputs match the manifest, and the cell counts and eligible set equal those stored by the kill test. It refuses to overwrite `out/result.json`.

## 8. What each outcome means, and what we will not claim
- **AFTER-LOUD-LARGER or -SMALLER:** the late pattern to a threshold sound depends on the level of the trial before, as the P300 does. We will not claim why. With a tag set, we will say it is not separated from carry-over of the previous trial's response.
- **FLAT-WITHIN-25%:** over one-trial history, the late output changes by less than 0.19. We will not claim it is a fixed marker in general, or that D is 0: a true D up to about 0.10 gives this label.
- **A direction +WITHIN-25%:** a difference of that sign and under 0.19. Both parts are reported.
- **INCONCLUSIVE:** no claim.
- Not separable here: the previous level and the previous report (rival g). A history effect could come from having just heard a sound, not from the sound's level.
- Not covered: history beyond one trial; trials whose predecessor was rejected; the passive session.
- No heard/unheard split is made, so a change in D could be a change in how often the sound is heard, in the size of the pattern when heard, or both.
- The kill-test SE is sampling only. The spec budgets the real SE at 0.043: truth 0 gives the interval inside ±0.19 in 0.98 of runs, truth 0.19 gives LARGER in 0.99, truth 0.11 in about 0.6.
- The real order weighs 1,208 against 1,221 for the shuffled order (codes and blocks only), so the kill-test SE is not flattered by the shuffle.
- One dataset, 18 subjects, decoder outputs from our port of the authors' pipeline.

- **Shared-order bias (rival h):** a directional interval whose bound lies within 0.02 of zero is not separated from the vowel-mix bias of the shared trial order, and is reported as such.
- **Units:** timing columns are 500 Hz samples, so the position term is in 2-minute units. This is harmless for a linear term.
- **Provenance:** `out/killtest.json` stores no code hashes. The reviewer reproduced it and `out/killtest_smoke.json` exactly from the current code, and the code is sealed alongside.

## 9. Before sealing
1. Kill test: all six gates pass (`out/killtest.json`).
2. `python -I run.py check` and `python -I run.py manifest`.
3. Independent review of DESIGN.md, run.py and killtest.py.
4. Write the prereg; seal DESIGN.md, run.py, killtest.py, out/killtest.json and inputs_manifest.txt in `docs/prereg/HASHES.txt`.
5. Only then `python -I run.py run`, once.
