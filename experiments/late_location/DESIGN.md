# Round 21 #1: is the Gabor's location still coded late (300–600 ms) only when it is seen? (DESIGN DRAFT, not sealed)

Status: draft, 2026-12-08. Fable round 21, ranked first. The ocular gate passed. No seen/unseen answer (124/125) has been paired with any EEG trial; `run.py run` has not been run.

## 1. Question
In ds006171 (Melcón et al. 2024, no-cue task, near-threshold lateral Gabors, CC0), is left-vs-right Gabor decoding at 300–600 ms weaker on unseen than on seen trials of matched contrast, by more than it is at 100–250 ms?

## 2. Rivals (stated first)
| Rival | Late seen − unseen | Early seen − unseen | Interaction |
|---|---|---|---|
| a. Late location code only when seen (broadcast, **or** attention moving to the detected location; named together) | > 0, unseen at chance | ≈ 0 | > 0 |
| b. The code persists whether or not it is reported (unconscious maintenance) | ≈ 0, unseen above chance | ≈ 0 | ≈ 0 |
| c. Ocular: gaze drifts to the Gabor, more when seen | > 0 through EOG | – | removed by EOG regression; HEOG-only by class is reported |
| d. Amplitude scaling: seen trials decode better everywhere | > 0 | > 0 | ≈ 0, or slightly < 0 (the early code is the stronger one) |

- The report screen (onset 300–330 ms) is the same for both Gabor sides, and its answer positions are randomised and independent of Gabor side. It cannot create a side code.
- Contrast leak (seen Gabors have slightly higher contrast) is removed by matching.

## 3. Data and preprocessing (all label-blind, already on disk)
- Epochs: `tg_jitter_audit/out/prep_eog/sub-*.npz` (`prep_tg.py --eog`): 128 channels, 64 Hz, −200 to 987 ms, with HEOG and VEOG waveforms and the round 19 rejection rules.
- Trials: kept Gabor trials with a contrast and an answer. The npz holds every stimulus trial in file order, so trial *i* is the *i*-th stimulus row of `events.tsv`. `run.py check` verified this for all 35 subjects (same code sequence, same contrast).
- Channels (primary): the **37 most posterior channels** (most negative x in `electrodes.tsv`), the same list for every subject. This is the set the ocular gate passed on (late AUC after EOG regression 0.568 [0.545, 0.592]).
  - Why not the round 21 anchor set (late 0.525)? The anchor compressed to 20 PCA components and its channel list was throwaway and not saved (unverified). With this pipeline's full-feature shrinkage LDA, the all-trial late AUC is 0.571 on the 37 posterior channels and 0.565 on all 128, so the larger set adds nothing and adds frontal (ocular) channels. All 128 is a secondary.
- Features: mean voltage in 62.5 ms bins, as in the gate. Late: 4 bins, 300–550 ms. Early: 2 bins, 100–225 ms.
- EOG regression, as in the gate: within each training fold, the HEOG and VEOG bins of the same window (plus intercept) are regressed out of every feature; the fitted weights are applied to the test fold. Features are then z-scored with the training fold's mean and SD.

## 4. Primary measure
**Decoding scheme: one common decoder, equal weight to the four side × awareness cells, tested separately on seen and unseen.**
- 5-fold cross-validation over all kept Gabor trials, stratified by side × awareness, repeated twice.
- In each training fold, the class mean for a side is the **unweighted mean of its seen-cell mean and its unseen-cell mean**. The covariance is pooled within the four cells (Ledoit–Wolf shrinkage).
- Test: held-out trials are scored on the common axis. AUC (right vs left) is computed separately in seen and in unseen trials, on contrast-matched trials only.
- Matching: `ds006171_van/killtest.py` `match()`: seen and unseen paired 1:1 within hemifield, log-contrast caliper 0.01, random order. 10 matchings, AUCs averaged. So each class has the same number of left and of right test trials.

Why this scheme:
- A decoder trained on trials in their natural proportions leans towards whichever class has more trials or the stronger code, and then favours that class at test. Equal cell weights remove the hit-rate part of this bias. If seen and unseen carried different but equally strong patterns, the common axis would serve both equally.
- Pooling covariance within cells keeps the large seen-vs-unseen ERP difference (the late positivity) out of the noise estimate.
- Training within class (the alternative) is free of the bias but halves the training set, where the all-trial late AUC is only 0.57. It is the pre-stated **secondary**: one decoder per class, both classes cut to the same training count per side, each tested on held-out trials of its own class.
- Remaining bias, stated: if the unseen code exists but points in a different direction and is weaker, the common axis follows the seen pattern and under-reads it. The within-class secondary is the check (section 7).

Per subject:
- D_late = AUC(seen, late) − AUC(unseen, late); D_early likewise.
- **I = D_late − D_early** (window × awareness interaction; the control for rival d).

## 5. Statistics and calls
- Group tests over subjects: one-sided sign-flip test (10,000 flips) and bootstrap CIs (10,000 resamples). "Significant" below means p < 0.05 **and** the 95% CI lower bound above 0. Seed 20261209.
- **SEEN-ONLY:** I significant, and D_late significant. Both are needed: I alone could come from a negative D_early.
  - Tag "unseen late code present but weaker (graded, not absent)" if the unseen late AUC is significantly above 0.5.
- **PERSISTS:** not SEEN-ONLY, the **90% CI of D_late lies inside (−0.05, +0.05)**, and the unseen late AUC is significantly above 0.5.
  - Tag "seen significantly higher, within bound" if the 90% CI of D_late lies wholly above 0. The call stays PERSISTS, but the reading is "a small seen advantage, under 0.05 AUC", not "no difference".
  - The bound 0.05 was fixed before the full kill test. It is about one third of the difference a seen-only world predicts (0.068 / 0.47 ≈ 0.145: the whole all-trial code carried by the 47% of trials that are seen), and below the half-strength world's difference (about 0.08).
  - Equivalence is tested on D_late, not on I. Rival d pushes D_late up, so it can only block a PERSISTS call.
- **INCONCLUSIVE:** anything else, or fewer than 24 eligible subjects.

## 6. Kill test (label-free, `killtest.py`)
Pseudo-seen labels are drawn at random at each subject's real hit rate (behaviour totals only). The full pipeline of `run.py` runs on them. 500 runs, one process.
- **EQUAL:** data untouched. Gate: not called SEEN-ONLY in ≥ 95%.
- **SEEN-ONLY (gating):** the late features (EEG and EOG together) of pseudo-unseen trials are permuted among the pseudo-unseen trials, so their late side code is exactly zero with real noise. The deleted code is then given back to the pseudo-seen trials: ±(C/2)(n_unseen/n_seen)·T is added, where T is the leave-one-subject-out group mean right-minus-left late pattern and C is one constant, found by bisection so that the world's all-trial late AUC equals the untouched data's. Gate: detection ≥ 0.80, and called PERSISTS in ≤ 5%.
- **SWAP (floor, reported):** the permutation alone. It is not a possible world: it deletes half of the observed code, so its all-trial late AUC is 0.512 against the observed 0.571. A real seen-only world has to put the whole observed code into the seen trials.
  - Coordinator ruling (2026-12-08): the calibrated SEEN-ONLY world is accepted as the gate, with SWAP reported as a floor. The original spec named the plain swap; under it, detection is 0.498.
- **HALF (reported):** half of the pseudo-unseen trials permuted, C/2.

Results (500 runs, median 101 matched pairs, 30 subjects, C = 0.95):

| World | SEEN-ONLY | PERSISTS | INCONCLUSIVE | mean D_late | mean I |
|---|---|---|---|---|---|
| EQUAL | 0.022 | 0.908 | 0.070 | -0.000 | +0.002 |
| SEEN-ONLY (gating) | 1.000 | 0.000 | 0.000 | +0.158 | +0.160 |
| SWAP (floor) | 0.498 | 0.006 | 0.496 | +0.040 | +0.042 |
| HALF | 0.920 | 0.000 | 0.080 | +0.067 | +0.069 |

Kill test: **PASS** (EQUAL no-difference 0.978; SEEN-ONLY detection 1.000). The calibrated SEEN-ONLY world's all-trial late AUC is 0.561 on fresh draws, slightly under the observed value, so it is not over-planted by that measure. Run time 10 min.
Limits of the kill test:
- Random pseudo-labels are independent of contrast and of the EEG. Real seen trials have higher contrast and a larger late positivity. The published matched-pair counts for this dataset (round 20 #1, median 117 pairs) are close to the kill test's, so the matching yield is realistic.
- The planted pattern is the same for every subject, so the SEEN-ONLY world understates between-subject spread in the added code.
- **Power assumes D_early = 0.** Every world leaves the early window untouched. A real early awareness effect on the side code at 100–225 ms (seen trials decoding better early) raises D_early, lowers I, and would turn a true seen-only world INCONCLUSIVE. The call then reads "seen higher in both windows", which rival d also predicts.
- **Label–amplitude null (AMP-NULL, `killtest.py ampnull`, reported, not gating).** Data untouched; pseudo-seen labels follow contrast (weight 0.2) and late posterior amplitude (weight 0.3) plus noise, never side. This gives a seen − unseen gap of 5.6% in contrast before matching and 2.9 µV in late posterior amplitude. Expected late-only term from the review: about +0.018. Measured over 200 runs: mean D_late +0.012, D_early +0.001, I +0.012; **false SEEN-ONLY calls 0.055** (11 of 200), PERSISTS 0.795, INCONCLUSIVE 0.150. So label-linked amplitude alone adds about +0.012 AUC to D_late and I, and false calls sit at about the nominal 5%, not below it. A SEEN-ONLY call with D_late near 0.02 would not be distinguishable from this term; the planted seen-only difference is 0.158 and the half-strength one 0.067.

## 7. Subject floor and fallbacks (stated in advance)
- Subject eligibility: ≥ 100 kept Gabor trials (label-free; 30 of 35 pass), every side × awareness cell ≥ 15 trials, and a median of ≥ 10 matched pairs in each hemifield.
- Floor: ≥ 24 eligible subjects, else INCONCLUSIVE. No rule is relaxed to reach the floor.
- Secondaries, reported whatever the call, and never replacing the primary:
  1. Within-class decoders (section 4). If the call is SEEN-ONLY but the within-class mean D_late is ≤ 0, the tag "decoder bias not excluded" is added.
  2. All 128 channels, same pipeline.
  3. HEOG/VEOG-only late decoding by class, no regression. If its seen − unseen difference is significant, SEEN-ONLY carries the tag "ocular not excluded". If it is above chance on unseen trials, PERSISTS carries the same tag.
  4. Mean matched log-contrast difference, and matched pairs per subject.
- No other window, channel set, decoder, or bound will be tried after the answers are read.

## 8. What each outcome means, and what we will not claim
- **SEEN-ONLY:** the late location code depends on the report. This contradicts generic unconscious maintenance of location for an unmasked Gabor. We will **not** claim conscious broadcast: an attention shift to a detected location predicts the same result, and the two are not separable here. With the "graded" tag the claim is "weaker when unseen", not "absent".
- **PERSISTS:** location information outlives the stimulus without report, within ±0.05 AUC. We will not claim the codes are identical, nor that the unseen code is unconscious processing of the same kind as King 2016 (different stimulus, no mask, EEG).
- **INCONCLUSIVE:** no claim in either direction. A half-strength unseen code is the likeliest reason, and the estimates and CIs are reported.
- In all cases: one dataset, one lab, a report task. Absence of an unseen code is a bound set by the unseen late AUC's CI, not a proof.
- Prior art (unverified until read in full): Salti 2015 (location decoding, seen > unseen from 270 ms, MEG, masked); King 2016 (unseen orientation maintained). To read before sealing.

## 9. Sealing
Files to seal (`run.py` `FILES_SEALED`): this file, `run.py`, `killtest.py`, `ocular_gate.py`, `ds006171_van/killtest.py`, `ds006171_r/killtest.py`, `tg_jitter_audit/prep_tg.py`, `ds006171_van/prep.py`, `inputs_manifest.txt`. The manifest (`run.py manifest`) lists the sha256 of every `prep_eog/*.npz`, every events and electrodes TSV, and `rules/evidence.py`; `run.py run` recomputes it and stops on any difference. It also stops if `out/result.json` exists, and asserts, before measuring, that each subject's seen and unseen totals from the 124/125 join equal the hits and misses of `ds006171_r/killtest.py` `counts()` (answer polarity). `run.py run` refuses to start unless each one's current hash is in `docs/prereg/HASHES.txt`.
