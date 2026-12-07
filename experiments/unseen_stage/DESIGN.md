# Round 22 #2: which stage does an unreported Gabor reach? (DESIGN DRAFT, not sealed)

Status: draft, 2026-12-08. Fable round 22, item 2. Round 22 #1 was dropped at its kill test, so #3 (contamination meter) is dropped too. **The kill test ran once and FAILED one gate (REVERSED in the NULL world 0.073 against ≤ 0.05; section 6). All gates named in the round 22 plan passed. A coordinator ruling is needed; nothing is sealed.** No seen/unseen answer (124/125) has been paired with any trial for this study; `run.py run` has not been run.

## 1. Question
- Round 21 #1 found a side code on unseen trials at 300–600 ms (AUC 0.540). That window straddles two stages whose codes do not transfer to each other (label-free, section 3).
- **Question:** on unseen trials in ds006171, is the side code present in stage M (225–475 ms), in stage L (475–790 ms), or in both?
- Unseen trials only. No seen − unseen contrast is made, and the 300–600 ms total is not re-tested.

## 2. Rivals (stated first)
| Rival | Unseen M | Unseen L |
|---|---|---|
| a. Second stage without report: the stimulus is recoded into the M code yet never reported | above chance | at chance |
| b. Passive trace: only the early sensory pattern lingers or returns at L | at chance | above chance |
| c. Both stages, scaled down in proportion (graded processing) | above chance | above chance |
| d. Contamination: some "unseen" trials were seen but answered no | any pattern | any pattern |
| e. Decoder fit: decoders trained mostly on seen trials may not fit unseen ones | too low | too low |

- **Rival d can no longer be tested.** Study #3 needed #1's kill test to pass, and it did not. Every call below is therefore about trials **answered "no"**, not about trials that were truly not seen. A seen-like minority could produce M-ONLY, L-ONLY or BOTH. This limit is attached to the result as a fixed tag.
- Rival e: decoders trained on unseen trials only are the stated secondary. They add a tag; they change no call.
- **Stage M overlaps the report screen** (onset about 300–330 ms). The screen is the same for both Gabor sides and the same whether the answer will be seen or unseen, so it cannot itself carry side. It can add evoked activity and an early gaze shift to M. Kept trials have no HEOG step > 20 µV before 400 ms (round 19 rule); later looks are possible in the end of M and all of L.

## 3. Data and label-free anchors
- `tg_jitter_audit/out/prep_eog/sub-*.npz`: 128 channels, 64 Hz, HEOG and VEOG waveforms. CC0, on disk.
- Trial set as round 21 #1: kept Gabor trials with a contrast. 30 of 35 subjects have ≥ 100.
- Features: the 37 most posterior channels, 62.5 ms bin means. **Stages: E 100–225 ms (2 bins), M 225–475 ms (4 bins), L 475–790 ms (5 bins; the last ends at 787.5 ms).** All bins of a stage are one feature vector.
- EOG: HEOG **and** VEOG bins of the same stage are regressed out of every feature, fitted inside the training fold. Both pairs are needed: on look-free trials VEOG carries Gabor side and HEOG does not (round 22 #1 side finding).
- Label-free values from `run.py check` (all trials, no answer read; `out_check.log`):
  - Stage AUC: E 0.592 (SE 0.019), M 0.555 (0.011), L 0.549 (0.010).
  - Transfer (train → test, per-bin decoders): M → M 0.518, L → L 0.522, E → E 0.570; M → L 0.497, L → M 0.498, E → M 0.502, M → E 0.505; L → E 0.532 (0.012), E → L 0.514 (0.008). So M has its own code and L re-uses the early pattern, as the planner found. This is a description; all 30 subjects have been looked at.
  - Coin-flip pseudo-unseen halves (about 150 trials): group CI half-width 0.026 for a stage and 0.022 for M − L.

## 4. Measure
- Per subject: 5 folds × 2 repeats, stratified by side × awareness. Per training fold and stage, one shrinkage-LDA side decoder from **all** Gabor trials (awareness is not used by the decoder).
- **A_M, A_L:** right-vs-left AUC of held-out scores on **unseen trials only**, mean over repeats. A_E is reported as description.
- Group tests over subjects, seed 20261215:
  - "above chance": one-sided sign-flip p < 0.05 **and** bootstrap 95% CI above 0.5;
  - "M stronger than L" (or the reverse): sign-flip p < 0.025 **and** bootstrap 95% CI of the difference above 0 (two-sided 0.05).

## 5. Calls (fixed; tested in this order)
1. **INCONCLUSIVE** if fewer than 24 eligible subjects.
2. **REVERSED** if either stage is significantly **below** chance. Reported as an anomaly.
3. **BOTH** if M and L are each above chance. Tag "unequal" if the difference is also significant.
4. **M-ONLY** if M is above chance, L is not, and M is stronger than L. **L-ONLY** is the mirror.
5. **INCONCLUSIVE** otherwise. The result still states which single stage, if any, is above chance.

- A one-stage call needs the difference test because "L not significant" alone is not evidence that L is weaker.
- There is no "neither" call: no equivalence bound was set, and the public 0.540 makes that outcome unlikely.

## 6. Kill test (label-free, `killtest.py`; 1,000 runs, one process, seed 20261214)
Pseudo-unseen sets at each subject's real unseen count share (behaviour totals from `ds006171_r/killtest.py` `counts()`; no trial is paired with an answer). Planting touches pseudo-unseen trials only.
- **Thin to k:** the stage's segment (posterior features and both EOG pairs together) of a random 1 − k share of the pseudo-unseen trials is permuted among those trials whatever their side. The set keeps k of the stage's side code, with real noise. **Erase** = thin to 0.
- The plan says "swapping that stage's segment across sides in 41% of trials" gives 0.59 strength. That holds only if the swapped trials end with no code. A swap strictly to the opposite side would give 0.18. The side-blind permutation used here gives 0.59.

| World | Labels | Planted on pseudo-unseen | Gates (fixed before the run) |
|---|---|---|---|
| M_ONLY | random | L erased, M untouched | M-ONLY ≥ 0.80; L-ONLY ≤ 0.05; BOTH ≤ 0.05 |
| L_ONLY | random | M erased, L untouched | L-ONLY ≥ 0.80; M-ONLY ≤ 0.05; BOTH ≤ 0.05 |
| BOTH | random | M and L each thinned to 0.59 | one-stage call ≤ 0.05 |
| NULL | random | M and L erased | one-stage call ≤ 0.05; BOTH ≤ 0.05 |
| AMP | follow contrast and 290–600 ms posterior amplitude (pseudo-unseen = lower contrast, smaller amplitude; never side) | M and L each thinned to 0.59 | one-stage call ≤ 0.05 |
| LAPSE | come in runs along the session (smoothed noise) | M and L each thinned to 0.59 | one-stage call ≤ 0.05 |

- A one-stage call is M-ONLY or L-ONLY. REVERSED must stay ≤ 0.05 in every world.
- The BOTH call rate in the BOTH world is **reported, not gated**: the plan's own arithmetic puts it near 0.55.
- A 4-run smoke test on a separate seed was made first, for timing only (1.3 s per run; `out_smoke.log`). No gate, constant or call was changed after it.
- Rule: if any gate fails, the study is dropped. No re-cut and no second run.

Results (1,000 runs, 1,328 s; 30 eligible subjects in every run; median 167 pseudo-unseen trials; `out/killtest.json`, `out_killtest.log`):

| World | M-ONLY | L-ONLY | BOTH | REVERSED | INCONCLUSIVE | mean A_M | mean A_L |
|---|---|---|---|---|---|---|---|
| M_ONLY | **0.911** | 0.000 | 0.021 | 0.040 | 0.028 | 0.554 | 0.498 |
| L_ONLY | 0.000 | **0.889** | 0.032 | 0.032 | 0.047 | 0.499 | 0.548 |
| BOTH | 0.036 | 0.007 | 0.387 | 0.000 | 0.570 | 0.525 | 0.522 |
| NULL | 0.015 | 0.004 | 0.002 | **0.073** | 0.906 | 0.499 | 0.498 |
| AMP | 0.031 | 0.007 | 0.328 | 0.000 | 0.634 | 0.524 | 0.520 |
| LAPSE | 0.034 | 0.012 | 0.408 | 0.000 | 0.546 | 0.525 | 0.522 |

**Kill test: FAIL, on one gate.**
- Passed: M-ONLY detection 0.911 and L-ONLY detection 0.889 (≥ 0.80); wrong-stage calls 0.000; false one-stage calls BOTH 0.043, NULL 0.019, AMP 0.038, LAPSE 0.046 (≤ 0.05); false BOTH at most 0.032.
- **Failed: REVERSED in the NULL world, 0.073 (gate ≤ 0.05).** REVERSED was within the gate in the other five worlds (at most 0.040).
- Why it failed: REVERSED fires if **either** stage is below chance at one-sided 0.05. With both stages erased that is two chances at 0.05, so about 0.07–0.10 is expected by construction. The gate was written without that arithmetic. It was fixed before the run, so it stands.
- The REVERSED gate is this study's own addition; the round 22 plan asked only for the detection and false one-stage gates, all of which passed. Whether that matters is the coordinator's decision, not the builder's.
- Not gated, as stated: the BOTH call is reached in only 0.39 of BOTH-world runs (plan's estimate 0.55). If both stages are present at 0.59 strength, the most likely outcome is INCONCLUSIVE (0.57).
- BOTH-world false one-stage calls lean to M-ONLY (0.036 against 0.007), and the same in AMP and LAPSE.
- SD over runs of the group mean: 0.009–0.010 per stage, 0.013 for M − L (plan: 0.011 and 0.016).
- Nothing was changed after the launch: `run.py`, `killtest.py` and this file had the hashes in `out_prelaunch_sha.txt` when the run ended. This results block and section 10 were added afterwards.

Limits of the kill test:
- Thinning scales a stage's code in the same way for every trial type. A real unseen code could differ in pattern, not only in strength; rival e's secondary covers part of that.
- In one-stage worlds the intact stage is at full all-trial strength (about 0.55), as in the plan's arithmetic. If the true unseen code is weaker, power is lower than shown.
- AMP links labels to a side-neutral amplitude. A label that follows the lateralised signal itself is what the study measures, not a confound.
- The worlds share labels and folds within a run (M_ONLY, L_ONLY, BOTH, NULL), so their rates are not independent of each other.

## 7. Floor and fallbacks (stated in advance)
- Subject eligibility: ≥ 100 kept Gabor trials (label-free: 30 of 35); every side × awareness cell ≥ 15.
- Floor: 24 eligible subjects, else INCONCLUSIVE. No rule is relaxed to reach it.
- Reported whatever the call, changing no call:
  - unseen-only decoders (rival e), with their own call;
  - A_M and A_L on unseen trials with no detected look (HEOG step > 20 µV in 300–790 ms; `eye_location` detector, whose check passed). This is a secondary, never a gate;
  - HEOG-only and VEOG-only decoding of side on unseen trials, per stage;
  - stage-to-stage transfer on unseen trials and A_E. **Not powered** (predicted z about 1): description only;
  - seen-trial stage AUCs as context. No seen − unseen test is made.
- No other window, bin size, channel set or decoder is tried after the answers are read.

## 8. What each outcome means, and what we will not claim
- **M-ONLY:** on trials answered "no", the stimulus's side is carried in the second-stage code, and more strongly than in the late stage. We will **not** claim the late stage is absent, and we will not claim attention without awareness: rival d is untested.
- **L-ONLY:** on trials answered "no", the side code is in the late stage, which re-uses the early pattern, and more strongly than in M. We will **not** claim a passive trace is the mechanism; a late re-entry fits too.
- **BOTH:** each stage carries side on trials answered "no". This fits graded processing. We will **not** claim the two stages are equally scaled unless the difference CI is reported with it, and we will not claim it rules out a late all-or-none gate.
- **INCONCLUSIVE / REVERSED:** no claim beyond the stated single-stage fact, if any.
- **In every case:**
  - "unseen" means answered no. A seen-like minority (rival d) is **not excluded** and could explain any call;
  - stage M overlaps the report screen; stage L overlaps the period of looks. EOG regression removes the eye's own potential, not what a gaze or attention shift does to posterior EEG;
  - one dataset, one lab, no eye tracker; all 30 subjects were already looked at label-free;
  - the stage boundaries come from the planner's label-free transfer table on the same data.
- Prior art (unverified, search summaries and memory): King, Pescetelli & Dehaene 2016; Salti 2015; Woodman & Luck 2003. None separates a second-stage code from a recurring early pattern on unseen, unmasked stimuli. Full texts must be read before any novelty wording.

## 9. Before sealing
1. Independent pre-seal review of this file, `run.py` and `killtest.py`.
2. Read King 2016 and Salti 2015 in full; note here what they did on unseen trials.
3. `python -I run.py manifest`, then seal every file in `run.py` `FILES_SEALED` (this file, `run.py`, `killtest.py`, `late_location/run.py`, `eye_location/run.py`, `eye_location/out/lookcheck.json`, the two imported kill tests, the two prep scripts, `out/killtest.json`, `inputs_manifest.txt`).
4. `run.py run` stops unless: every file is sealed; the kill test passed; no `out/result.json` exists; every input hash matches the manifest; each subject's seen and unseen totals equal `counts()`.

## 10. Status after the kill test (2026-12-08)
- The kill test failed one gate fixed before the run. The rule written in section 6 is drop on fail, with no re-cut and no second run.
- The failed gate is not one of the plan's gates, and its 0.05 limit could not be met by construction in a world with both stages erased. That is recorded as a design error in this file, not as a reason to change the gate here.
- The builder has not dropped or sealed the study and has not changed any gate. The ruling is the coordinator's.
- Whatever the ruling: no trial was paired with an answer, and `out/result.json` does not exist.

## 11. Decision: DROPPED before sealing (2026-12-07 22:40Z, coordinator thread)
- **Why:** the REVERSED ≤ 5% gate was fixed in this file before the run and failed in the null world (0.073). Section 6 says to drop on any failed gate.
- **No exception:** this rule was written before the run. Counting only the plan's gates now, after seeing which gate failed, would be a re-cut.
- **Also noted:** in the both-stages world, the BOTH call came in only 0.39 of runs (the plan expected 0.55).
- Nothing is sealed, and no answer was read.
