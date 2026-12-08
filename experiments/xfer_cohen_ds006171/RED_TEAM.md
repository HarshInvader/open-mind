Red team verdict: SURVIVES WITH CAVEATS

## Summary in plain words

- The sealed call was computed as the sealed code says. The file hashes in `out/result.json` match the files on disk and the seal record (`docs/prereg/HASHES.txt` lines 214–219, 2026-11-27T00:30:41Z). The result was written about two minutes after the seal.
- I found no label leak, no subject overlap, no tuning on the test set, and no montage error.
- **The late result (300–600 ms) is solid.** AUC 0.607, 29 of 31 subjects above 0.5. It survives every check I ran.
- **The early result (150–300 ms) is real but weak, and it is not shown to be an early signal of its own.**
  - AUC 0.527, 18 of 31 subjects above 0.5, CI lower bound 0.505.
  - It fails if the two usable subjects dropped by the 45% blink rule are put back (AUC 0.518, p = .086).
  - Nothing is left of it once the late decoder's score is regressed out (AUC 0.489).
  - The early decoder separates seen from unseen better on later ds006171 data (0.556 at 450–600 ms) than in its own window (0.527).
  - The sealed run itself tags it "F not excluded".
- So the verdict name "EARLY TRANSFER" is correct by the sealed rule, but it should not be read as "an early awareness signature transfers". The honest reading is: a seen/unseen axis transfers, strongly late, and weakly from 150 ms on, with no evidence that the early part is distinct from the late part or from generic response size.
- The planted kill test failed on its first run (early detection 0.79 against 0.80) and passed on a second run after edits (0.815). This concerns power only. It does not weaken a positive call.

My own checks are in `/tmp/redteam_r20/rt.py` and `rt2.py` (read-only, 50 matchings per subject, so numbers differ from the sealed ones in the third decimal). They are exploratory.

## 1. Leaks via transductive normalisation — OK

- Test z-scoring uses the mean and SD of each subject's kept Gabor trials, with no labels (`run.py:110–114`, `zs_fit` at `run.py:41–42`).
- Why this is harmless for AUC:
  - Subtracting a per-feature mean shifts every trial's decoder score by the same constant within a subject. Within-subject AUC does not change at all.
  - Dividing by a per-feature SD re-weights the decoder. The SD contains a little between-class variance, so it depends weakly on the seen fraction. But it uses no trial's label, so under the null (labels exchangeable given the features) it cannot make AUC exceed 0.5. It also cannot flip the sign.
- Tested directly. Early / late AUC with other references:
  - unseen trials only: 0.527 / 0.604
  - seen trials only: 0.523 / 0.608
  - catch trials only (none of the test trials): 0.525 / 0.601
  - class-balanced within-class SD: 0.526 / 0.607
- Training z-scoring is per Cohen subject over training trials only (`run.py:104–105`).
- Bad-channel interpolation, average reference and trial rejection use no labels (`prep_full.py:122–129`, `149–153`). The spline map is fixed from positions only (`prep_full.py:72`).
- Contrast matching uses labels by design, within hemifield, caliper 0.01 in ln contrast (`run.py:165–173`; `ds006171_van/killtest.py:52–65`). Mean matched Δ ln c is 0.00007.
- Shuffle null of the full matched pipeline, labels permuted within subject, 300 shuffles: false calls 0.027 early, 0.020 late, both 0.007. Null mean AUC 0.501 and 0.500. The authors' three shuffles (`out/posthoc_shuffle_*.json`) all give NO TRANSFER.

## 2. Cohen–ds006171 overlap — OK

- Different labs, caps and recordings (BrainVision 63 channels vs BioSemi 128 in Madrid). No shared subjects or files are possible.
- The decoder has no tuned hyperparameter: shrinkage LDA with automatic shrinkage, windows and bins fixed in the draft (`run.py:27`, `106`).
- It is trained on Cohen only (`run.py:97–107`). ds006171 data never enter training of the primary decoder.
- The map rules (drop 4 sites, 15° rule) were fixed from positions and from a present-vs-catch test that uses stimulus codes only (`killtest_montage.py:44–56`).
- Small notes:
  - Per-subject hit and miss counts were read before sealing to size the pseudo-labels (`killtest_planted.py:40`, `95–97`). These are behaviour only, not joined to EEG.
  - The preprocessing constants and the 45% rule come from an earlier label-blind study on the same dataset (`prep_full.py:34`; `ds006171_van/prep.py:23–31`). That study's folder holds only kill-test outputs, so I see no sign its seen/unseen EEG result was known before this seal.
  - `ds006171_van/prep.py` supplies constants but was not in the sealed list (`run.py:32–34`); its first seal entry is 2026-12-07.

## 3. Timing — OK

- ds006171 is locked to the photodiode: the first code 128 within 100 ms after the stimulus trigger (`prep_full.py:104–109`; `ds006171_van/prep.py:25`).
  - The events sidecar wording ("replace each 128 with the next trigger code") is confusing, but the data are clear: each 128 follows its stimulus code by 38–56 ms.
  - Mean lag 40.6 ms, within-subject SD 2.3 ms.
  - The lag does not differ between seen and unseen in the matched pairs (AUC 0.501, CI 0.492–0.509). The photodiode fires before the answer, so it cannot depend on it.
  - At most 3 of 400 trials per subject lack a photodiode (`out/prep_full_v2.log`).
- Cohen is locked to the face-onset trigger (`cohen_fixed_soa/fetch_epochs.py:1–6`, `89`). Display lag is unknown (DESIGN §9.1).
- Resampling keeps the time axis; bins are cut on the true times (`prep_full.py:135–145`; `cohen_feat.py:28–29`).
- A lag mismatch of 10–30 ms is under one 50 ms bin. It can blur the early/late border but cannot create a positive.
- The early call does not hang on the last early bin: 150–250 ms alone gives 0.525 (p = .021).
- Pre-window control: a decoder trained and tested on 0–150 ms gives 0.497.
- Answers are joined by code and onset within 5 ms (`run.py:56–80`). 9 kept Gabor trials have no answer and 3 have no contrast, over all 31 subjects.

## 4. Montage mapping — OK

- ds006171 frame: Fpz is +x, T7 is +y, so right = −y and front = x (`prep_full.py:51–55`; `sub-01_electrodes.tsv`).
- Cohen frame: x = sin θ cos φ (right), y = sin θ sin φ (front) (`prep_full.py:40–48`). This matches the BrainVision convention (Fp1 = −90, −72 gives front-left).
- Nearest ds006171 electrode to Cohen sites, from `out/montage.npz`:
  - Ch1 → Cz (0.0°); Ch35 → Fpz; Ch43 → Oz; Ch39 → T8; Ch47 → T7 (2.0° each)
  - Ch50 → Fp1; Ch36 → Fp2; Ch44 → O1 (4.4° each); Ch8 → Fz; Ch14 → Pz (0.9° each)
- Independent check of front/back: Cohen's raw eye channel 61 couples most with left-frontal scalp sites, as its listed position (left, front, below) predicts.
- A left/right swap would not matter, because features are symmetrised (`killtest_montage.py:26–41`).
- Units do not matter: every feature is z-scored per subject on both sides.
- Map rows sum to 1.
- A wrong map could only lower the AUC. Under the null it cannot raise it.
- Small error in the text: DESIGN §9.1 says 60 positioned Cohen channels. There are 59 (Ch58 also has r = 0). 55 kept is right.

## 5. Stimulus residue and other explanations — CONCERN (early window), OK (late window, as a report/access signal)

**Controls that exist and hold**
- Contrast: matched to 0.00007 in ln contrast; unmatched AUCs are the same (0.525 / 0.606).
- Hemifield: matched 1:1 within side (`run.py:169–172`). Late is equal across sides (0.607 / 0.607). Early is 0.515 left (p = .18) and 0.539 right.
- Eyes:
  - posterior-only decoder passes (0.526, p = .010; 0.609) (`run.py:246`);
  - VEOG size does not separate seen from unseen (0.509, p = .18);
  - dropping trials with a horizontal eye step changes nothing (0.525 / 0.603);
  - symmetrised features remove lateral eye and motor fields.
- Response: yes/no sides are random per trial (dataset `eeg.json`). Median answer time from trigger is 0.94 s seen and 1.06 s unseen; 0.6% of answers fall before 0.65 s. RT-matched pairs give the same AUCs (`out/posthoc_appendix.json`: 0.530 / 0.619).
- Trial order: seen trials are slightly earlier in the session (AUC of trial position 0.481) and slightly more often follow a seen trial (0.519). Regressing position, position², previous answer, photodiode lag, VEOG and HEOG out of the score leaves 0.527 / 0.604.

**Not controlled by the sealed design**
- **Orientation.** Vertical Gabors are seen more often than horizontal (52% vs 43%), and matching ignores orientation (AUC of orientation in matched pairs 0.458). This is a physical difference between the classes. It does not drive the result: same-orientation pairs give 0.539 / 0.613.
- **Question screen.** The paper says responses were collected "after a variable period of 250–350 ms". So the question display comes up inside the late window. It is the same for seen and unseen trials, so it cannot create the effect, but the late window holds decision and report preparation. Late transfer is an access/report result, as DESIGN §3 already says. It is not pure awareness.

**Why the early result is a concern**
- The sealed rule tags it "F not excluded": the residual after the present-vs-catch score is 0.505, p = .34 (`out/result.json`; rule at `run.py:244`).
- Unseen Gabors vs correct rejections: 0.508, p = .25.
- Early score with the late decoder's score regressed out: 0.489 (CI 0.467–0.512). Caveat: a true early signal that causes the late one would also be removed by this.
- The early decoder applied to other ds006171 windows:
  - 0–150 ms: 0.487
  - 150–300 ms: 0.527
  - 200–350 ms: 0.542
  - 300–450 ms: 0.532
  - 450–600 ms: 0.556
- Bin by bin (train and test on the same bin): 0.523, 0.541, 0.540 for the three early bins, then 0.586–0.606 late. A smooth rise from 150 ms, with no separate early peak.
- So Cohen's early pattern is not time-specific in ds006171. A generic "bigger response when seen" axis explains the early number as well as an early awareness signature does.

## 6. Kill-test history — CONCERN (process), does not threaten the positive call

**What happened** (file times, local; seal at 06:00:41)
- `killtest_planted_asrun1.*` (05:48:40): early 0.79, late 0.805, false calls 0.025 / 0.01, "KILLTEST FAIL".
- `killtest_planted.*` (05:51:49): early 0.815, late 1.00, false calls 0.02 / 0.05, "KILLTEST PASS".
- DESIGN last edit 05:59:40; `run.py` 06:00:01; `result.json` 06:02:47.

**What changed**
- Bonferroni became Holm (`killtest_planted.py:138–141`).
- The late between-subject spread was set from dz 1.67 instead of reusing the early factor (`killtest_planted.py:101–106`). It came out as zero (`sd_rel_late: 0.0`, `late_dz_reachable: false`), so late detection of 1.00 is optimistic.
- Early moved from 0.79 to 0.815 only through Holm: once late always passes, early needs p < .05, not .025.
- Both edits move toward the text of §5–6, and DESIGN §8 discloses them, including "corrected after seeing 0.79".

**Before sealing and before real labels?** Yes, by file times and by the seal record. The kill tests read only stimulus codes and behaviour counts.

**Does the final kill test match the sealed spec?** Mostly. Differences from `run.py`:
- 5 matchings, not 200; 2,000 permutations; p without the +1 (`killtest_planted.py:45`, `135`);
- z-scoring over kept Gabor trials that have a contrast, not over all kept Gabor trials (`killtest_planted.py:94`, `128`);
- no 20-pair eligibility rule.
- None of these matters much.

**Weak points**
- The pass margin is 0.015 with a Monte Carlo SE of 0.028. The pass is not distinguishable from the fail. If the as-run version is the one that counts, the kill test failed and the study should not have been sealed as powered.
- The as-run script was overwritten, so the first run cannot be reproduced from disk. The `asrun1` files and `killtest_planted.py` share the same time stamp.
- `killtest_planted.py` is not in the sealed file list (`run.py:32–34`).
- `killtest_planted_smoke.json` (05:48:50) carries the to-spec fields, so the smoke file on disk was made after the edits. DESIGN §8 says the smoke run used the earlier script.

**Does the verdict survive under the as-run rule?** Yes. The kill test's failing part was power (missed detections). False calls passed in both versions (≤ 0.05). With Bonferroni on the real data, early p = .0143 < .025 and late p = .0001, so both windows still pass.

**Was anything re-cut?** Yes, in a harmless way. The features were prepared again at 05:55–05:59, after both kill tests (`out/feat_v1` vs `out/feat`; `prep_full.py` edited 05:55:21). DESIGN §9.1 says "nothing is re-prepped", which is not accurate. I compared all 35 files: every array present in v1 is identical in v2. The new version only adds `trig`, `veog_pp` and `heog_step`. The kill tests therefore ran on the same features as the real run.

## 7. Anything else — CONCERN (early robustness and naming)

- **Exclusion sensitivity.** The 45% VEOG rule is label-blind, written before sealing, and is the source paper's own rule. It is legitimate. But sub-13 and sub-14 have 30 and 47 matched pairs, enough for the 20-pair rule, and their early AUCs are 0.436 and 0.323. With them in (n = 33), early is 0.518, CI 0.494–0.543, p = .086, and the call would be LATE ONLY. Late stays at 0.602.
- **Early effect size.** dz 0.41; t-test p = .015; Wilcoxon p = .024; worst leave-one-out p = .029. Stable to single subjects, but small.
- **Holm** is coded correctly (`run.py:226–229`). The p-value uses (1 + k)/(1 + n) (`run.py:127`).
- **Naming.** "EARLY TRANSFER" is the label for "both windows pass" (`run.py:230–231`). It reads stronger than the evidence for the early window, given the F tag.
- **Posterior set.** The "posterior" check uses 14 of 32 groups (y < −0.25), a broad set. It rules out frontal eye artefacts, not a broad late-style positivity.
- **Shuffle nulls.** Shuffle 2 has late p = .032 with a CI above 0.5. That is one of six tests, in line with chance; my 300-shuffle null confirms the false-call rate.
- **Cosmetic.** DESIGN's title still says "DESIGN DRAFT, not sealed", and the three scripts say "DRAFT, not sealed" in their docstrings, though their hashes are sealed.
- **No code bug found** that changes a number. I reproduced early 0.527 (p = .015) and late 0.608 (p = .0001) with independent matchings.
- **Limits of this review.** I did not read git history, so the timeline rests on file times and the local seal record.

## What would change the verdict

**To DOES NOT SURVIVE**
- Evidence that ds006171 seen/unseen EEG results were seen before the seal, or that the files were edited after it.
- A Cohen display lag large enough (more than about 50 ms) to move Cohen's late activity into its "early" bins.

**To SURVIVES (no caveats) for the early window**
- A fresh dataset where the early decoder's score still separates seen from unseen after the late score, or a present-vs-absent score, is regressed out.
- The early AUC peaking in its own window, not rising toward later ones.
- The result holding with the blink-heavy subjects included.

**What should change in the write-up now**
- State the result as "late transfer, solid; early transfer, weak and not separable from the late or generic-amplitude axis".
- Report the n = 33 sensitivity result.
- Report the orientation imbalance and the same-orientation check.
- Correct "nothing is re-prepped" and "60 positioned channels".
- Say plainly that the kill test passed only on its second run, within Monte Carlo error of the threshold.
