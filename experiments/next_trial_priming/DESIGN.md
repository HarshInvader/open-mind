# Round 22 #4: does an unreported Gabor change detection at the same place on the next trial? (DESIGN DRAFT, not sealed)

Status: draft, 2026-12-08. Fable round 22, ranked fourth. Behaviour only. Spec rule: **run the kill test only; if detection at 3 points is below 0.80, drop without a re-cut.** No trial's answer has been paired with the side of the trial before it for this study; `run.py run` has not been run.

## 1. Question
After a Gabor that the observer reported as not seen, is the next Gabor detected more often (or less often) when it appears on the same side than when it appears on the other side? This is the only tested question.

## 2. Rivals (stated first)
| Rival | Same side − other side, after an unseen Gabor |
|---|---|
| a. Location trace helps | > 0 |
| b. Adaptation or inhibition of return | < 0 |
| c. No consequence: the late unseen side code is inert for later behaviour | 0 |
| d. Staircase: contrast is adjusted per side, so a miss raises the next same-side contrast | > 0 with no trace at all, unless contrast is matched |

Rival (d) is checked first (section 4), from the contrast column alone. Whatever the check says, contrast is matched within side (section 3).

## 3. Data and measure
- **Data:** ds006171 (CC0), `datasets/local/r19_ds006171/files/sub-*/eeg/*_task-nocue_events.tsv`, 35 subjects. Only `trial_type`, `onset` and `gabor_contrast` are read. `subjective_r`, `objective_r` and the 121/122 rows are never read.
- **Trial:** a Gabor row (codes 11, 12 left; 21, 22 right). Its answer is the first 124 (seen) or 125 (unseen) row before the next stimulus row, as in `ds006171_r/killtest.py` `counts()`.
- **Pair:** a Gabor trial and the Gabor trial before it. Catch trials in between are allowed (nothing is shown at either place). Both must have an answer, and their onsets must be at most 15 s apart (this removes breaks).
- **Cells:** the earlier trial's answer (unseen: the tested class; seen: the positive control) × same side or other side.
- **Contrast matching within side:** within subject, current side and class, same-side and other-side trials are paired 1:1 on ln contrast (nearest neighbour, random order, caliper 0.02). Ten random matchings are averaged.
- **Raw difference (per subject):** share seen among matched same-side trials − share seen among matched other-side trials, both sides pooled. The ln-contrast difference left inside the pairs is removed with the side's slope (least-squares slope of the answer on ln contrast, all answered trials of that side).
- **D (per subject):** the raw difference minus its mean over 50 shuffles of the subject's own answers within the shuffle cells of section 6 (2 matchings per shuffle). `D_unseen` is the tested measure. `D_seen` is the positive control. A subject needs at least 20 matched pairs.
  - Why: the raw difference is not centred on zero when answers are independent of the trial before. Which trials enter a cell depends on answers, and neighbouring trials on one side have neighbouring contrasts, so a trial's own answer changes who competes with it for a partner. Coin-flip answers gave +1.1 points after "unseen" and −1.5 after "seen" (label-free, 40 repeats, SE 0.2). The shuffle carries the same artefact and no link to the trial before.
  - Found in the 20-run smoke test and fixed before launch. No gate was touched.
- **sub-36** shows each side in blocks, so it has no other-side pairs and drops out by the 20-pair rule (label-free: side codes). 34 subjects remain.
- **Group test:** mean of D over subjects; two-sided sign-flip p (10,000 flips); bootstrap 95% and 90% CI over subjects (10,000 draws). At least 24 subjects.
- **Seeds and counts are fixed in `run.py`.**

## 4. Staircase check (rival d): runs first, label-free
From `gabor_contrast` and the side codes only (`run.py check`, written to `out/staircase.json`):
- for each Gabor, the change in ln contrast from the last Gabor on its **own** side and from the last Gabor on the **other** side;
- per subject: the share of own-side changes that are not zero, the median size of own-side and other-side changes, and the share of own-side changes that go up.

Reading, fixed here:
- **PER-SIDE STAIRCASE** if, in at least 90% of subjects, more than half of own-side changes are not zero and the median own-side change is smaller than the median other-side change. Then rival (d) is live and the unmatched difference would be uninterpretable. Matching is done in any case.
- Otherwise **NO PER-SIDE STAIRCASE**: rival (d) has no mechanism.

This check is not a gate. It cannot drop or pass the study. The direction of a contrast step may reveal the answer of the earlier same-side trial, so only the summaries above are computed. No step is paired with a detection difference.

## 5. Calls (sealed run only)
`sig`: p < 0.05 (two-sided) and the 95% CI excludes 0.
- **SAME-SIDE HELPS:** `D_unseen` is `sig` and above 0.
- **SAME-SIDE HURTS:** `D_unseen` is `sig` and below 0.
- **KEPT, NOT USED:** the 90% CI of `D_unseen` lies inside ±3 points **and** `D_seen` is `sig` (the positive control works).
- **INCONCLUSIVE:** anything else, including a tight null when the positive control is silent, and fewer than 24 subjects.

## 6. Kill test (label-free)
**What it may touch.** Shuffling within cells needs the trial sequence and the answers. The kill test uses the answers **only as material to permute**. The loader permutes each subject's answers within side × contrast bin before it returns them, so the real order never reaches the measurement. **The kill test never computes or prints the real same-side vs other-side difference.** Only the planted difference is ever evaluated.

Each of 1,000 runs, per subject:
1. Answers are shuffled among the answered Gabor trials within subject × side × contrast bin (4 quantile bins of ln contrast within subject and side). Side sequence, contrast sequence and timing stay real. Any link between an answer and the trial before it is destroyed.
   - Each bin is split once more by the parity of the trial's order on its side, and answers are permuted inside each half. Reason: a permutation is without replacement, so inside one cell an unseen answer raises the chance of "seen" on every cell-mate by about rate ÷ (n − 1). The two trials of a same-side pair usually share a bin and the two trials of an other-side pair never do, so an undivided bin plants a same-side difference of about +1 point by itself. With the parity split the two trials of a same-side pair are always in different halves. Fixed before launch; no gate was touched.
2. Three worlds from the same shuffle: 0, +1.5 and +3 points planted. Going through the trials in order, a trial that follows an unseen Gabor on the same side (by the shuffled, already planted answers) and is itself unseen is switched to seen with probability planted size ÷ (1 − the cell's seen rate). This raises the same-side detection rate by the planted size.
3. The whole measurement of `run.py` runs (matching, null centre from 50 further shuffles, `D_unseen`, group test, call).

**Gates. These are the spec's two gates and nothing else. Fixed before any run.**
| Gate | Pass |
|---|---|
| Detection at +3 points: share of runs called SAME-SIDE HELPS | ≥ 0.80 |
| False calls at 0: share of runs called SAME-SIDE HELPS or SAME-SIDE HURTS | ≤ 0.05 |

Everything else (the +1.5 world, mean and SD of D, pair counts, share of runs with the 90% CI inside ±3 points) is reported and gates nothing. **A fail on either gate drops the study without a re-cut.** No gate changes after launch.

Known limits of the kill test, stated before it runs:
- In the shuffled world the same-side trials carry no extra contrast. In the real data, if the staircase is per side, they sit about one step higher, so fewer pairs fall inside the caliper. The kill test's power is therefore an upper bound.
- The planted change is the same in every subject.

## 7. What each outcome means
- **Kill test fails:** the study is dropped. Nothing is learned about priming.
- **Kill test passes, then (sealed run):**
  - SAME-SIDE HELPS: an unreported Gabor has a behavioural consequence at its place.
  - SAME-SIDE HURTS: a consequence of the opposite sign (adaptation, inhibition of return, or the drift named in section 8).
  - KEPT, NOT USED: the side code of an unseen Gabor leaves no trace of 3 points or more in the next detection, while a seen Gabor does.
  - INCONCLUSIVE: no statement.

## 8. What we will not claim
- Not that the EEG side code causes any effect found here. No EEG is read.
- Not awareness of the unseen Gabor. "Unseen" is the observer's own answer; a seen-but-unreported minority is not excluded.
- A negative D is not proof of inhibition. With a per-side staircase, a miss also marks a moment when that side's threshold was high, and matching on contrast does not remove a slow drift of sensitivity on one side.
- A positive D is not proof of a location trace beyond attention: the observer may attend to the side shown last.
- A null is a bound of 3 points with these 35 subjects, not identity.
- Nothing about the positive control beyond "a seen Gabor shifts the next same-side detection".
- The kill test's power is not the real power (section 6, limits).

## 9. Sealing
`run.py run` requires this file, `run.py`, `killtest.py`, `ds006171_r/killtest.py`, `out/killtest.json` and `inputs_manifest.txt` to be sealed in `docs/prereg/HASHES.txt`, refuses to overwrite `out/result.json`, and asserts the answer polarity against `counts()`.

## Decision: DROPPED before sealing (2026-12-07, coordinator thread)
- **Kill test:** failed both of the spec's gates. Detection at a planted 3-point change was 0.482 (gate ≥ 0.80). False calls at 0 were 0.068 (gate ≤ 0.05).
- **Rule applied:** the spec's rule is drop with no re-cut. Nothing is sealed, and no real same-side difference was computed.
- **Staircase check:** contrast follows a per-side staircase in all 35 subjects (rival d is live).
- **Pre-launch fixes:** the 20-run smoke tests showed a +1.1-point bias with nothing planted. The fixes were splitting shuffle cells by trial parity and centring on the within-cell null. These fixes were made before launch, and no gate was changed.
