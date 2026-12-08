# Round 25 #4: does a click that was not heard still carry its side in the EEG?

**DRAFT. Not sealed. No heard/unheard answer has been joined to an EEG trial.**
Spec: `experiments/rules/round25_draft.md`, section 4. Data: `DATA.md`.

## 1. Question

In LRclick (Eklund, Gerdfeldter & Wiens 2021, Neuropsychologia 158:107910; 4 ms clicks at threshold, lateralised
left or right over headphones; side answer, then "heard / not heard" rating), can left vs right be decoded on trials
rated "not heard", and is the heard advantage there from the first decodable window?

It is the hearing version of the two ds006171 findings (an unseen Gabor keeps a late side code, 0.540; the seen
advantage starts in the first window). The authors report only that the heard − unheard negativity is larger over
the opposite hemisphere.

## 2. Rivals (from the spec)

- (a) The side code needs hearing: unheard AUC at 0.5.
- (b) The code is there without report.
- (c) "Not heard" answers that were weakly heard: the side answer is above chance on unheard trials if so (the
  authors tabulate it; not read). Secondary: unheard trials with a wrong side answer.
- (d) Eye movements toward the click: HEOG-only decoding as a tag. Note: the recording has one `eog` channel and no
  horizontal EOG pair, so the tag uses F7 − F8 as the horizontal proxy.

## 3. Measure and calls (from the spec)

Unheard-only side AUC, decoders trained on all click trials in the training folds.

- CODE-WITHOUT-REPORT if the lower bound > 0.5.
- BELOW-0.53 if the upper bound < 0.53.
- No-effect world: it earns BELOW-0.53, which says only that.

## 4. Kill test and gates (from the spec; built only if the anchor passes)

Label-free: pseudo-unheard sets at real counts; side segments swapped across sides to thin the code to 0 and to 0.53.

- Gates: BELOW ≥ 0.80 at 0.50; CODE ≥ 0.80 at 0.53; wrong calls ≤ 0.07 at the bounds.
- Null-world arithmetic, valid only if the anchor holds (SE 0.008, half-width 0.0165): BELOW at 0.50 needs
  AUC < 0.5135, z 1.7, passes 0.955. CODE at 0.53 needs AUC > 0.5165, z 1.7, passes 0.955. At SE 0.010 both fall to
  0.83, which is why the anchor is strict.

## 5. ANCHOR (fixed 2026-12-08, before any AUC was computed)

**Rule (spec):** go on only if the all-trial side AUC is ≥ 0.575 AND the SE projected for an unheard-only AUC is
≤ 0.008. Both compared unrounded. If either fails the study is dropped; no re-cut.

What had been looked at when this section was written: the figshare record, the authors' scripts as text, file
names, one recording's header (66 channels: 64 scalp, `MyNas`, `eog`; 256 Hz), the channel-status column (all
"good"), and the SET of event names (`Crit/L|R/A|U/C|I`, `Catch/A|U/I`, values 1–12). No EEG sample, no trial row,
no count.

### 5.1 Prep (`prep.py`; label-blind)

The authors published no bad-channel list, ICA solution or rejected-trial list (their scripts read them from files
that are not in the record), so the rules below are fixed here instead. Authors' settings are kept where they are in
their `preprocess.py`.

1. Channels: the 64 scalp channels and `eog`; `MyNas` (nose) dropped (authors' exploratory pipeline).
2. Filters on the continuous data: high-pass 1 Hz, Butterworth 4th order, two-pass (authors); low-pass 30 Hz, MNE
   default FIR (authors, there applied to epochs).
3. Events: the authors' BIDS event times are taken as click onset (their own epoching does). Of an event only its
   `value` is read and it is collapsed at once to side: 1–4 → left, 5–8 → right, 9–12 → catch. The awareness and
   accuracy parts of the code are never kept. Required: 800 events, 360 left, 360 right, 80 catch.
4. Bad channels (no answer involved), found on epochs −100..600 ms of all 800 trials after subtracting the
   across-channel median per sample and regressing out the `eog` channel (minus that median) as in rule 6: a scalp channel is bad if its SD is > 3× or < 0.2× the median channel SD, or
   if its peak-to-peak exceeds 150 µV on more than 15% of epochs. Bad channels are spherical-spline interpolated
   (biosemi64 positions). More than 6 bad channels: subject excluded.
5. Reference: average of the 64 scalp channels (authors' exploratory analysis).
6. Blinks: no ICA. The `eog` channel (minus the scalp average) is regressed out of every scalp channel, one
   coefficient per channel fitted on the samples inside the 800 trial epochs (−100..600 ms).
7. Epochs −100..600 ms, baseline −100..0 ms.
8. Rejected trials: peak-to-peak > 150 µV on any scalp channel in −100..600 ms.
9. Subject excluded if fewer than 400 of the 720 click trials are kept.

**Amendment to rule 4, made before any AUC was computed.** As first written the channel check ran before the blink
regression. On the first subject prepared (sub-01) it flagged 8 frontal channels (Fp1, AF7, AF3, Fpz, Fp2, AF8, AF4,
AFz) because of blinks and excluded the subject, although only 4 of 800 trials failed rule 8 after the regression.
That was a defect of the rule, seen in channel names and trial counts only. The check now runs after a provisional
blink regression. Nothing else changed.

**Amendment to rule 6, made before any AUC was computed.** As first written the coefficients were fitted on the
whole recording. Three subjects (5, 15, 21) then kept 0 of 800 trials. Cause, from amplitudes only: one channel each
(Iz, T7, POz) has huge artefacts in the breaks between blocks (SD 2,000–6,700 µV outside the trial epochs, 5 µV
inside them, like its neighbours), which gave that channel a coefficient near −40 to −60 and so wrote 40–60× the
blinks into it. The coefficients are now fitted on the trial epochs only. Nothing else changed. After this the prep
rules are frozen: whatever they give goes to the anchor.

### 5.2 All-trial AUC (`anchor.py`)

- Subjects: the authors' sample of 26 (`analysis.py`: subjects 5 and 10 excluded, on behaviour), minus any excluded
  by 5.1. All 28 are reported as a description that decides nothing.
- Trials: every kept click trial (left, right). Label: the side code only.
- Features: all 64 scalp channels × 8 bins of 62.5 ms covering 100–600 ms (512 features). One window, chosen to
  span the authors' early (130–260 ms) and late (350–550 ms) components and the late_location windows.
- Decoder: as `experiments/late_location/run.py` (`lw_dir`, `auc`, copied): per fold, z-score each feature on the
  training trials, shrinkage LDA (Ledoit–Wolf covariance pooled within side), score the held-out trials.
- Folds: 5, stratified by side, random; 2 repeats; seed 20261208.
- Per subject: AUC of the pooled out-of-fold scores, mean of the 2 repeats. **Anchor number 1: the unweighted mean
  over subjects.** Threshold ≥ 0.575.
- Descriptions that decide nothing: the same for 100–225 ms (2 bins) and 300–550 ms (4 bins); F7 − F8 alone
  (8 bins, rival d tag); all 28 subjects.

### 5.3 Projected SE of the unheard-only AUC (`anchor.py`)

The SE in the spec's arithmetic is the standard error of the group mean (SD over subjects ÷ √N; half-width
2.06 × SE at 25 df). It depends on how many unheard trials each subject has, so one number per subject is read:
**the count of click trials rated "not heard"** (event values 3, 4, 7, 8 in `events.tsv`; the function returns the
count only). Nothing else about the ratings is read: not which trials, not the split by side, not the side answer.

Is a count label-free enough? Yes for this purpose: it is a behavioural total (the paper tabulates the same rates),
it is not joined to any EEG trial, and no heard/unheard contrast can be formed from it. What it cannot give is the
left/right split of unheard trials or which of them were rejected; both are assumed proportional (thresholds were
set per side). A lopsided split would make the real SE a little larger than projected.

Procedure, per world:

- n_u(s) = round(count(s) × kept click trials(s) ÷ 720). A subject enters if n_u(s) ≥ 30 (about 15 per side, the
  late_location minimum cell). Fewer than 24 entering subjects: the SE is not estimable and the anchor FAILS.
- A pseudo-unheard set is n_u(s) kept click trials drawn at random without replacement, using the subject's real
  out-of-fold scores from 5.2 (repeat 1). The decoder is the real one, trained on all click trials.
- The code is thinned by swapping side: each drawn trial's side is flipped with probability q, which moves a
  subject's AUC from A to 0.5 + (A − 0.5)(1 − 2q). World 0.50: q = 0.5. World 0.53: q = (1 − 0.03 ÷ (Ā − 0.5)) ÷ 2,
  Ā the mean all-trial AUC of the entering subjects.
- 2,000 draws per world, seed 20261208. In each draw: SD over subjects of the pseudo-unheard AUCs ÷ √N. The world's
  SE is the mean over draws.
- **Anchor number 2: the larger of the two worlds' SEs.** Threshold ≤ 0.008.
- Description that decides nothing: the Hanley–McNeil SE at AUC 0.5 from the same counts split evenly.

### 5.4 Judgement calls

- One window (100–600 ms) for the anchor. The late part can also carry preparation of the left/right side answer;
  that belongs to rival (c) and to the windowed analysis, not to the anchor.
- No ICA; EOG regression and a 150 µV rejection instead.
- The authors' 26 subjects (an exclusion made on behaviour, published in their script).
- Folds stratified by side only (stratifying by awareness would read the answers).

## 6. Decision (2026-12-08): ANCHOR FAILS. The study is dropped. No re-cut.

`out/anchor.json`, `out/anchor.log`; run once, with section 5 as written above.

| Anchor number | Value | Threshold | |
|---|---|---|---|
| All-trial side AUC, 100–600 ms, 26 subjects | **0.5397** (SE over subjects 0.0081) | ≥ 0.575 | FAIL |
| Projected SE of the unheard-only AUC (larger world) | **0.00834** (world 0.53; world 0.50: 0.00641) | ≤ 0.008 | FAIL |

- The side code on all click trials is real but small (0.540, about 4.9 SE above 0.5; 22 of 26 subjects above 0.5),
  well short of 0.575. An unheard-only code could then be at most a fraction of 0.04 above chance, so 0.50 and 0.53
  cannot be told apart at this sample size.
- The SE at chance (0.0064) matches the Hanley–McNeil figure from the counts (0.0064). In the 0.53 world it is
  0.0083 because subjects differ in how strong their code is (all-trial AUC from 0.48 to 0.65), which the spec's
  arithmetic did not include.
- Descriptions, deciding nothing: early 100–225 ms 0.521; late 300–550 ms 0.529; F7 − F8 alone 0.511; all 28
  subjects 0.545.
- Unheard click trials per subject (the one number read about the ratings): 131 to 520 of 720, median 353.
- No kill test, `run.py` or manifest was built. No heard/unheard answer was joined to an EEG trial at any point.
- The two prep amendments in 5.1 were made before any AUC existed and are recorded there. No other choice was
  revisited after the anchor ran.

## Decision (2026-12-08): DROPPED at the anchor, no re-cut
- All-trial side AUC 0.540 (gate ≥ 0.575) and projected unheard-only SE 0.0083 (gate ≤ 0.008). Both fail.
- No heard/unheard label was joined to EEG. Only one per-subject count of unheard click trials was read, for the SE projection. No kill test was built, and nothing was sealed or run.
- Descriptions, deciding nothing: early 0.521, late 0.529, all 28 subjects 0.545. Lateral clicks at threshold give a side code too small for this question at this sample size.
