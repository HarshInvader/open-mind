# Round 24 #4: is a sound that was not there reported more often just after a loud trial?

Status: final for sealing, 2026-12-08 (kill test passed; pre-seal review fixes applied as wording). The real after-loud vs after-other false-report contrast has not been computed or printed at any stage. `run.py run` has not been run. Spec: `experiments/rules/round24_draft.md`, study 4 (behaviour only).

**Governance.** The planner flagged this study as close to a round 19 idea ("previous-trial criterion"), which was rejected in one line as underpowered. The coordinator ruled that this is not a re-cut: that idea was rejected at planning, with no dataset or arithmetic on record and no look at any data.

**Behaviour only.** The code reads the trial-info array: block, sound level, audibility rating and two timing columns. No decoder output or EEG is read.

## 1. Question
In Sergent et al. 2021 (active session), on no-sound trials, does the share rated ≥ 1 differ when the previous trial was loud (−9, −7 or −5 dB) from when it was not (no sound, −13 or −11 dB)?

## 2. Rivals (stated first)
| Rival | Predicts for D (share after loud − share after other) |
|---|---|
| a. Carry-over: a loud sound leaves a trace that is reported on the next trial | above 0 |
| b. Contrast: silence after a loud sound is more plainly silence | below 0 |
| c. Neither | within ±0.08 (base rate 0.29) |
| d. Report history: after a loud trial the previous report is usually "heard". By the previous trial's own level, the share rated ≥ 1 is: −13 dB 0.37, −11 dB 0.48, −9 dB 0.72 (minimum 0.49), −7 dB 0.94, −5 dB 0.99. Only at −5 dB is it almost always. The cause could be the previous report, not the previous sound | either sign. Not separable here. Section 8 |
| e. Response perseveration: the listener repeats part of the previous rating, which was high after a loud trial. The rating cursor starts at a random position (paper), which rules out a motor repeat but not a remembered rating; a rating of 1 can also be cursor-placement slop. The cut ≥ 1 is fixed by the spec (≥ 3 has a median of about 11 trials per subject, too few) | above 0. Not separable from (a) here. Section 8 |
| f. Slow criterion drift across the session: the willingness to report rises or falls over 3 hours | a fixed shift through the block mix: blocks differ in false-report rate and in their share of after-loud trials. The kill test measured it at −0.011 for the plain difference. Block terms remove it |
| g. Criterion drift inside a block, lined up with the trial order: 14 of 18 subjects got the same order, so a drift meets the same after-loud trials in each of them | a small fixed shift. One linear position-in-block term, and the drift world of the kill test. Section 7 |
| h. Shared trial order, beyond position: whatever else that one order attaches to after-loud no-sound trials (two-back history, delays) is the same in 14 subjects | a fixed shift that the subject interval cannot see. Section 7 |
| i. Criterion change at a faster scale than a block, caused by the previous sound (for example a more liberal criterion for a few seconds) | either sign. This is part of what a directional label reports; we do not call it perceptual |

## 3. Data and measure
- Data: `datasets/local/sergent2021_decoded` (18 subjects, CC BY 4.0), the `trialinfo` array only.
- False report: a no-sound trial rated ≥ 1 on the 0–10 audibility scale (the cut of round 23 #1).
- True predecessor: the trial before, in the same block, ending within 10 timing samples of this trial's start. This rule, the level codes and the column numbers are imported from the sealed round 24 #3 code (`experiments/after_loud/run.py`). The counts equal those stored by that study's kill test.
- **Loud split: one difference from round 24 #3.** That study compared after −7 or −5 dB with after no sound or −13 dB and left out −11 and −9 dB. The sealed spec for this study splits all trials three against three: loud is −9, −7 or −5 dB, other is no sound, −13 or −11 dB. The spec's split is used, because its trial counts (81 and 63) and its SE arithmetic rest on it. Here "loud" means the upper three levels, with −9 dB near threshold, so D is diluted relative to round 24 #3's split. The two studies' "after loud" are not comparable.
- Trials used: no-sound trials with a true predecessor. Median 146 per subject: 81 after loud and 63 after other (minimum 62 and 49).
- Per subject: D_s = least-squares difference in share, after loud minus after other, with block terms and one linear position-in-block term (minutes into the block).
- Group: D = unweighted mean of D_s over subjects; two-sided 95% t-interval, 17 degrees of freedom.
- Reported beside it, as intervals with no call: the plain difference in share with no terms (shifted by about −0.011 by the block mix; section 6); D for the 14 shared-order subjects; D for the 4 with other orders.

## 4. Calls
The call rests on D alone. Each label states only what the interval shows.

| Label | Condition | What it is evidence for |
|---|---|---|
| MORE-AFTER-LOUD | lower bound > 0, interval not inside ±0.08 | false reports are more common after a loud trial |
| FEWER-AFTER-LOUD | upper bound < 0, interval not inside ±0.08 | they are less common after a loud trial |
| MORE-AFTER-LOUD+WITHIN-8 (or FEWER+) | interval excludes 0 and lies inside ±0.08 | a difference of that sign, smaller than 8 points |
| FLAT-WITHIN-8 | interval lies inside ±0.08 and includes 0 | the difference is under 8 points either way; not that it is 0 |
| INCONCLUSIVE | none of these | nothing |
| INVALID | floor not met | nothing |

- The compound labels (…+WITHIN-8) are a deviation from the spec's label set, as in round 24 #3, so that each label says only what its interval shows.
- **No-effect world:** it earns FLAT-WITHIN-8, which says only that |D| < 0.08. That is true there. It earns a directional label in about 5% of runs (2.5% each way), which is the false-call rate the gates measure.

## 5. What the shared order means for the interval
- **The fact (level codes only, `run.py check`):** 14 of 18 subjects got the same level sequence in every block, with gaps where trials were rejected. The other 4 (S1, S15, S16, S17) got other orders. The order is constrained: P(level given previous level) is 0.11–0.21.
- **The interval is over subjects, not over orders.** It says how far the mean D of new subjects could lie from this one, if they were given this same order. Anything the order itself adds is the same in 14 subjects. It moves the mean and adds nothing to the spread between subjects, so the interval does not widen for it.
- **So a label is a statement about this order.** With effectively one order, no interval over orders can be made from these data.
- **What is done about it:**
  1. The kill test shuffles reports and keeps the real order and the real previous-level labels, so the shared order is in every simulated study (section 6). Round 24 #3 shuffled the order for each subject separately, which hid it.
  2. Block terms and a linear position term remove the part of the order that is a position in the session or the block. From codes and timing, the after-loud label and the position in the block correlate at −0.016 on average (−0.08 to +0.10 by subject). A 3-fold drift in odds over a block would shift the plain difference by about 0.005 at most.
  3. D is reported for the 14 shared-order subjects and for the other 4 (n = 4 gives a wide interval; it is a description).
  4. A directional interval whose nearer bound lies within 0.010 of zero is reported as not separated from a shared-order shift. 0.010 is twice the drift arithmetic above, fixed before the kill test.
- **Measured in the pre-seal review (label-free):** two-back loud share is 0.50 after loud against 0.48 after other. A U-shaped or early-block drift with a 0.2 swing shifts D by at most 0.003 in the shared group, inside the 0.010 margin.
- **Not handled:** other order features (rival h). They are named, not measured.

## 6. Kill test (`killtest.py`; the real contrast is never computed)
- **Pseudo-reports:** within each subject × block, the block's real number of false reports is placed at random on that block's usable no-sound trials. This is a shuffle of reports within subject × block. The code holds per-block totals only; the per-trial real report is loaded in `run` alone.
- **Why this structure:** it keeps each subject's rate, each block's rate (slow criterion drift) and the real shared order, and breaks only the link between a report and the trial before it. Shuffling the previous-level labels instead would give each subject a different pseudo order.
- **Plant:** D is added to the share difference inside every block. Where the block's rate is ≤ 0.5, non-reports in the group that should be higher become reports with probability |D| ÷ (1 − rate); otherwise reports in the other group are removed with probability |D| ÷ rate. The expected difference is D in every block, at any base rate.
- **Drift world:** no effect of the previous level; reports are placed with odds that rise 3-fold from block start to block end, the same for every subject (about 0.19 to 0.41 at the 0.29 base rate).
- **Worlds:** D = 0, +0.08, −0.08, +0.10, and drift. 1,000 studies each. The estimator and call rule are those of `run.py`, unchanged.
- **Gates (the spec's eight, and no others).** Arithmetic: sampling SE 0.0178, computed from the per-block totals and level codes (`run.py check`; the spec's anchor was 0.017). t = 2.110, so the half-width is 0.0375.

| Gate | Rule | Null-world arithmetic | Expected |
|---|---|---|---|
| G1 | plain FLAT-WITHIN-8 ≥ 0.80 at D = 0 | including 0 needs \|D̂\| < 0.0375 (0.95); inside ±0.08 needs \|D̂\| < 0.0425 (z 2.4, 0.98). The first binds. With a half-width one SD high (0.044), inside needs \|D̂\| < 0.036 (z 2.0, 0.95) | about 0.94 |
| G2 | MORE ≥ 0.80 at D = +0.10 | needs D̂ > 0.0375; (0.10 − 0.0375) ÷ 0.0178 = z 3.5 | above 0.999 |
| G3 | MORE ≤ 0.07 at D = 0 | one tail of a 95% interval | 0.025 |
| G4 | FEWER ≤ 0.07 at D = 0 | one tail | 0.025 |
| G5 | MORE ≤ 0.07 in the drift world | one tail, plus a shift under 0.005 ÷ 0.0178 = z 0.3 even with no position term | 0.025 to 0.05 |
| G6 | FEWER ≤ 0.07 in the drift world | as G5 | 0.025 to 0.05 |
| G7 | interval inside ±0.08 ≤ 0.07 at D = +0.08 | truth on the bound: one tail | 0.025 |
| G8 | interval inside ±0.08 ≤ 0.07 at D = −0.08 | truth on the bound: one tail | 0.025 |

- Both detection gates (G1, G2) have an expected rate of at least 0.90, as rule 3 of the spec requires.
- Counting takes the stricter reading each time: G1 counts the plain label only; G2–G6 count the direction in any label; G7–G8 count the interval lying inside ±0.08 in any label.
- If the kill-test SE came out at 0.020, G1 would give about 0.92 and G2 above 0.99. G3–G8 fail only if the interval is miscalibrated (a true rate above about 0.055).
- One run. No gate changes after launch. If a gate fails, the study is dropped with no re-cut.
- A 50-study `smoke` run with another seed (plumbing only, never a verdict) is made before launch; `out/killtest_smoke.json`.
- **Result (single run, 2026-12-08, `out/killtest.json`, log `out/killtest.log`): PASS, all eight gates.**

| Gate | Counted | World | Rate | Rule | |
|---|---|---|---|---|---|
| G1 | plain FLAT-WITHIN-8 | 0 | 0.932 | ≥ 0.80 | PASS |
| G2 | MORE | +0.10 | 0.998 | ≥ 0.80 | PASS |
| G3 | MORE | 0 | 0.025 | ≤ 0.07 | PASS |
| G4 | FEWER | 0 | 0.028 | ≤ 0.07 | PASS |
| G5 | MORE | drift | 0.039 | ≤ 0.07 | PASS |
| G6 | FEWER | drift | 0.020 | ≤ 0.07 | PASS |
| G7 | inside ±0.08 | +0.08 | 0.020 | ≤ 0.07 | PASS |
| G8 | inside ±0.08 | −0.08 | 0.029 | ≤ 0.07 | PASS |

- Kill-test SE 0.018 (SD of the estimate 0.0180 at D = 0; arithmetic 0.0178). Mean estimates: +0.000, +0.081, −0.080, +0.100, and +0.003 in the drift world.
- **Found by the kill test:** the plain difference with no terms averages −0.011 at D = 0, and the same in the drift world. That is the block-mix shift of rival f, under the real order. D, with block terms, does not have it. The plain difference is therefore expected to sit about 0.011 below D, and is a description only.
- The drift world leaves +0.003 in D after the linear position term: under the 0.010 margin of section 5.
- Nothing in `run.py`, `killtest.py` or the gates was changed after launch (hashes taken before launch: `out/prelaunch_sha.txt`). After the run, this file gained the result, and the wording of rival f was corrected from "none on its own" to the measured block-mix shift.

## 7. Floor and guards
- A subject needs at least 20 usable no-sound trials after loud and 20 after other. At least 15 such subjects, or the result is INVALID. From level codes, all 18 qualify.
- No floor on the number of false reports: a subject who never reports a sound has D_s = 0, which is that subject's true difference.
- `run` stops unless all five sealed files match `docs/prereg/HASHES.txt`, the kill test passed with 1,000 studies, the inputs match the manifest, and the totals, eligible set and order groups equal those stored by the kill test. It refuses to overwrite `out/result.json`.
- After the contrast, `run` checks for each subject that reports after loud plus reports after other equal the subject's total, and that the plain difference in share equals the one made from those counts.

## 8. What each outcome means, and what we will not claim
- **MORE-AFTER-LOUD or FEWER-AFTER-LOUD:** under this trial order, the share of no-sound trials rated ≥ 1 depends on the level of the trial before. The previous level was set by the experimenter, so the dependence is caused by the previous trial. We will not claim which part of that trial: its sound, the report it drew (rival d), a repeated response (rival e) or a short criterion shift (rival i).
- **FLAT-WITHIN-8:** over one-trial history, the share changes by less than 8 points. We will not claim that D is 0: a true D up to about 0.04 gives this label.
- **A direction +WITHIN-8:** a difference of that sign and under 8 points. Both parts are reported.
- **INCONCLUSIVE:** no claim.
- **Every label:** the interval is over subjects under one shared order (section 5). A bound within 0.010 of zero is reported as not separated from a shared-order shift.
- Not claimed: that a false report after a loud trial is a percept. Ratings of 1–2 on no-sound trials lack the late pattern (round 23 #1), and this study reads no EEG.
- Not covered: history beyond one trial; trials whose predecessor was rejected; the passive session; ratings ≥ 3 on their own (median 11 per subject).
- The kill-test SE is sampling only. The spec budgets the real SE at 0.022: truth 0 gives the interval inside ±0.08 in 0.87 of runs, truth 0.08 gives MORE in 0.94, truth 0.05 in 0.57.
- One dataset, 18 subjects, 5 trial orders of which one covers 14 subjects.
- Prior art is unverified (the spec's note).

- **Pre-seal notes:** the 0.010 near-zero rule is applied in RESULTS.md, because `result.json` does not compute it; the sealed code is unchanged. `out/killtest.json` stores no code hashes, but the reviewer reproduced it and the smoke file byte for byte from the current code.

## 9. Before sealing
1. Kill test: all eight gates pass (`out/killtest.json`).
2. `python -I run.py check` and `python -I run.py manifest`.
3. Independent review of DESIGN.md, run.py and killtest.py.
4. Write the prereg; seal DESIGN.md, run.py, killtest.py, out/killtest.json and inputs_manifest.txt in `docs/prereg/HASHES.txt`.
5. Only then `python -I run.py run`, once.
