# Round 23 #1: when people report a sound that was not there, does the late "sound" pattern appear?

Status: final for sealing, 2026-12-08 (after independent pre-seal review). No audibility rating has been paired with a decoder output for this study. `run.py run` has not been run. Spec: `experiments/rules/round23_draft.md`, study 1.

## 1. Question
On no-sound trials in Sergent et al. 2021 (active session), is the late decoder output (250–600 ms) higher when audibility is rated ≥ 1 than when it is rated 0?

## 2. Rivals (stated first)
| Rival | Predicts for D |
|---|---|
| a. Report-bound: the late pattern goes with the report of hearing, with or without a sound | clearly > 0; a heard trial at the two faintest levels is worth about 0.27–0.41 |
| b. Stimulus-bound: the late pattern needs a sound; reports without one have another origin | about 0 (the call only bounds D below 0.20; see section 8) |
| c. Scale noise: ratings of 1–2 are imprecise zeros | dilutes toward (b). Dose check: ≥ 3 vs 0, interval only |
| d. Slow drift in both baseline and rating | handled by block-centring (20 blocks) |
| e. Response preparation inside the window | excluded by timing, section 3 |
| f. Timing of the false percept: a no-sound trial has no event at time 0, so an imagined sound need not be locked to it | pushes D toward 0 whatever is true. Not testable here; it limits STIMULUS-BOUND (section 8) |

## 3. Methods reading (done before any labelled look; text: `datasets/local/r16_priorart/sergent2021.txt`)
**When does the rating start?**
- The vowel lasts 200 ms and is "followed by a random delay between 2 and 3 s before a response screen was presented". Results: "the response screen appeared between 2000 ms and 3000 ms".
- The response screen first asks for the vowel (mouse, A or E). The audibility scale comes only "once they had responded to the first question", with a random starting cursor position.
- Participants were asked not to move or blink before the response screen.
- So the rating starts more than 2 s after sound onset. The earliest response screen is at least 1.4 s after the window ends.
- The authors see late patterns return at 1750–2000 ms, "probably in anticipation of the response". That is far outside the window.
- **Decision: the window stays 250–600 ms.** No cut is needed. Decided from the methods text alone.
- Not excluded by timing: covert preparation of the vowel answer. The side of each vowel is fixed within a block, so it could start once a vowel is heard. It is not a rating movement, and the decoder was trained on sound vs no sound, not on side.
- The epoch runs −500 to 2000 ms. The timing columns in the files were not used.

**What does Fig 3C plot at the no-sound level?**
- Nothing. Fig 3C shows mean output at 300–400 ms for "heard" (rating ≥ 3) and "not heard" trials at the sound levels only. Its source-data sheet has five columns per group (−13 to −5 dB); "not heard" at −5 dB is not drawn because 6 subjects had no such trial.
- The no-sound level enters as a prediction only: "not heard" activity "should be equal to that observed when no stimulus is presented".
- The source-data note for Supplementary Fig 3 says the SD for heard trials is missing for one subject because "there were no trials in the 'stim absent - heard' category, so baseline could not be removed". So no-sound trials split by report were used as a baseline, not shown as a result.
- The paper's text never compares no-sound trials rated heard with those rated not heard. The question is open in the paper.

## 4. Data and measure
- Data: `datasets/local/sergent2021_decoded` (18 subjects, CC BY 4.0). Per-sample decoder output `diag` (no sound vs −5 dB, 10-fold, liblinear), 500 Hz.
- Late output: mean of `diag` over 250–600 ms, both ends included. Secondary: 100 to just under 250 ms.
- Unit: the subject's within-block SD of the late output over all no-sound trials. It needs no labels.
- Per subject: D_s = within-block least-squares difference, reported (rating ≥ 1) minus not reported (rating 0), in that unit. Output and label are both centred by block.
- Weight: w_s = sum of squared block-centred labels. It is proportional to the inverse sampling variance and uses labels and blocks only.
- Group: D = weighted mean of D_s. Two-sided 95% t-interval over subjects, with the weighted variance and effective n − 1 degrees of freedom.
- Subjects: at least 10 no-sound trials rated ≥ 1 and at least 10 rated 0. From behaviour totals, 17 of 18 qualify (776 reported trials).

## 5. Calls
- **REPORT-BOUND** if the 95% lower bound > 0.08.
- **STIMULUS-BOUND** if the 95% upper bound < 0.20.
- **INCONCLUSIVE** otherwise, and also if both conditions hold (an interval wholly inside 0.08–0.20).
- The call rests on D at 250–600 ms alone.

## 6. Kill test (label-free; `killtest.py`)
- Pseudo-labels are drawn at random among each subject's no-sound trials, at the subject's real count of trials rated ≥ 1. Only that total is read from behaviour.
- Plant: the subject's −5 dB minus no-sound mean wave is added to pseudo-reported trials, scaled so its 250–600 ms mean is D × the subject's SD unit.
- Worlds: D = 0, 0.08, 0.20, 0.30. 1,000 studies each. The estimator and call rule are those of `run.py`, unchanged.
- **Gates (exactly four):**
  1. STIMULUS-BOUND ≥ 0.80 at D = 0.
  2. REPORT-BOUND ≥ 0.80 at D = 0.30.
  3. REPORT-BOUND ≤ 0.07 at D = 0.08.
  4. STIMULUS-BOUND ≤ 0.07 at D = 0.20.
- Arithmetic from the spec (kill-test SE 0.042): gates 1 and 2 expect 0.997 and 0.999; gates 3 and 4 expect 0.025.
- One run. No gate changes after launch. If a gate fails, the study is dropped with no re-cut.
- **Result (single run, 2026-12-08, `out/killtest.json`): PASS.** Gate 1: 0.974. Gate 2: 0.993. Gate 3: 0.021. Gate 4: 0.028. Kill-test SE 0.048 (the spec's anchor was 0.042). Nothing was changed after launch.

## 6b. Notes from the pre-seal review (2026-12-08)
- Gates 3 and 4 test only interval calibration, since pseudo-labels are exchangeable. If the between-subject SD is 0.2, STIMULUS-BOUND power at D = 0 falls to about 0.74.
- The pseudo-labels ignore the block clustering of real ratings. From ratings and blocks only: real weights sum to 402 against 432 in the kill test (SE × 1.04; effective n 15.4 vs 15.7). Not rerun.
- 125 of 360 blocks span two decoder folds (unshuffled 10-fold), so block-centring leaves fold offsets in. This is noise, and the kill test already includes it.
- `out/killtest.json` stores no code hashes. The reviewer reproduced all four worlds exactly in memory with the current code. After that, only the docstrings of `run.py` and `killtest.py` and the `reading` text in `run.py` were edited.

## 7. Floor
- At least 15 eligible subjects, or the result is INVALID.
- `run` stops if the behaviour counts or the eligible set differ from those stored by the kill test.

## 8. What each outcome means, and what we will not claim
- **REPORT-BOUND:** the late pattern appears with a report of hearing when no sound was played. So it is not just a response to the stimulus. We will not claim it reflects experience and not decision; this design cannot separate them.
- **STIMULUS-BOUND:** D (rated ≥ 1 vs 0, locked to nominal onset) is below 0.20. A true D up to about 0.10 gives this call (the kill test's D = 0.08 world gives STIMULUS-BOUND in 64% of runs, and about three quarters of trials rated ≥ 1 are rated 1–2, so a diluted report-bound world predicts D near 0.07–0.10). It does not show that the late pattern is absent or needs a sound; it is read against report-bound only if the dose-check upper bound is also < 0.27. We will not claim false percepts have no late signature: one not locked to time 0 would be missed (rival f). We will not claim ratings of 1–2 are percepts (rival c).
- **INCONCLUSIVE:** no claim. A true D of 0.10–0.18 gives this.
- Secondary, interval only, no call: D at 100–250 ms, and the dose check (≥ 3 vs 0, subjects with at least 5 trials rated ≥ 3).
- The kill-test SE is sampling only. The spec budgets the real SE at 0.055.
- One dataset, 17 subjects, decoder outputs from our port of the authors' pipeline.

## 9. Before sealing
1. Kill test: all four gates pass (`out/killtest.json`).
2. `python -I run.py check` and `python -I run.py manifest`.
3. Independent review of DESIGN.md, run.py and killtest.py.
4. Write the prereg; seal DESIGN.md, run.py, killtest.py, out/killtest.json and inputs_manifest.txt in `docs/prereg/HASHES.txt`.
5. Only then `python -I run.py run`, once.
