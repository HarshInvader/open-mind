# Fable round 26 (draft, 2026-12-08; not committed, not sealed)

Four studies. Mix: 3 original, 1 audit. Two are behaviour only and use logs already on disk; two are EEG on prepared files already on disk. Nothing has to be downloaded for the first three; two optional downloads are named (0.1 MB and 8.7 GB, both CC BY 4.0). Score = value × power × chance the kill test passes ÷ hours. Prior art is from 4 web-search summaries (no full text opened) and memory: **unverified** throughout. No heard/unheard answer was paired with an EEG trial for this plan. Labelled inputs are behaviour totals (ratings, side answers and their autocorrelation, counted on their own), EEG averaged by **stimulus code only** (audible, threshold, no sound), and published group numbers. One consequence is disclosed under the anchors: stimulus-code averages plus a published number make one AAN4 contrast foreseeable, so it is not ranked there.

## Why this round stays on the disk

- **Round 25 opened the Wiens-lab data and used only part of it.** Two questions were sealed (#2 false reports, #3 state audit), two were dropped (#1 lapse rival, #4 side decoding at AUC 0.540 against a need of 0.575). The LRclick behaviour log was never analysed: it is the only log on disk with **a fixed physical stimulus, an awareness rating and an objective answer on every trial**, which is what the top pick needs.
- **What round 25 left open.** #3 found that slow state carries no part of the heard-vs-unheard negativity above 0.30 of it. #2 found false reports moving by less than a criterion drift would give, but that call fails the family-wise check (interval upper bound 0.0092 against 0.0106 at 95%; real SE 1.36 × the kill-test SE). So the heard rate at a fixed tone drifts (2.7 × binomial across blocks), and neither the criterion nor a slow EEG state has been shown to carry the drift. Studies #1 and #2 ask the two halves of that question on new subjects; #3 asks it of the sensory response.
- **Lessons applied.**
  - No response-time contrast is ranked (lapse and slow-state rivals sank round 21 #4 v3 and round 25 #1).
  - No kill test uses circular shifts. Round 25 #3 leaked because a statistic summed over all shifts is fixed, so far shifts reveal the near ones. Here every kill test is either a full within-subject shuffle of one variable in which the statistic is linear (the shuffle mean depends on totals only) or a fully synthetic world.
  - Every SE projection includes between-subject variation (round 25 #4 failed on a spec that left it out; round 25 #2's real SE was 1.36 × the kill-test SE). Budgets of 1.3 × and 1.6 × are shown for every call.
  - No dropped question is re-cut (round 19 #3, round 21 #3 rulings). Study #2 repeats a **sealed** study on new subjects; study #4 sits next to a planner-dropped round 25 item, and that is flagged for the coordinator.
- **Datasets, sizes and licences (figshare API, read 2026-12-08; all CC BY 4.0).** Sizes differ from the round 25 draft's table; these are the API totals.

  | Dataset (figshare DOI 10.17045/sthlmuni.…) | What | N | Size | Used below |
  |---|---|---|---|---|
  | **13067018** "LRclick", Eklund, Gerdfeldter & Wiens 2021 | click at a fixed threshold level from the left or right; side answer first (arrow keys, unspeeded), then rating 1–3; 800 trials in 8 blocks; every set of 20 = 9 left + 9 right + 2 no-click | 28 (authors drop 5 and 10: 26) | 3.83 GB, **on disk** (logs, BIDS, prepared epochs) | #1, #2, #4 |
  | **8281406** "AAN4", 2019 | tone at threshold; 480 threshold, 60 audible (+10 dB), 60 no-tone; sets of 10 = 8 + 1 + 1 | 52 | **on disk** (logs, prepared waves, raw BDF) | #3 |
  | 9724280 "AAN3", 2020 | two pitches at threshold, pitch answer and rating, 720 + 80 no-tone | 28 | 8.71 GB (EEG zip 7.5 GB; log zip about 0.1 MB), **not on disk** | optional: logs for #1, #2; EEG for #4 |
  | 7165300 / 5418967 / 21354195 / 25610217 | first AAN study / Gabor 2018 / detection vs identification 2023 / loudspeakers 2024 | – | 2.64 / 13.5 / 10.0 / 20.29 GB | not ranked |

- **Sergent 2021 decoded outputs** (on disk, 18 subjects): used as one arm of #3 and as an interval-only secondary of #1.
- **Cohen (OSF 6d5av): no licence.** No Cohen study is ranked. Results only; no trial-level features are ever committed.

Rules used for every study (rounds 23–25, unchanged):
1. Calls use a two-sided 95% t-interval over subjects.
2. False-call gate ≤ 0.07, measured where the truth sits on the bound (arithmetic 0.025).
3. Detection gate ≥ 0.80 only where arithmetic gives ≥ 0.90 at the kill-test SE.
4. Only the listed gates are run. No ratios. Bounds are in the measure's own units, fixed here.
5. Each call label states only what the interval shows. Each study says what its no-effect world earns. When both bounds hold, the joint label is used.

**Family-wise check (docs/MULTIPLE_TESTING.md).** 12 calls are sealed in rounds 20–25. A new call is also reported at alpha 0.05/13 to 0.05/16 (t critical for 25 degrees of freedom: 2.06 at 95%, 3.19 at 0.05/13, 3.27 at 0.05/16). Each study states its power at that level.

## Planner's label-free anchors (throwaway scripts in `/tmp/r26/scripts`, not in the repo)

**LRclick behaviour log** (ratings, side answers and their order; no EEG).

- **Ratings.** "Clearly heard" (3) is almost never used: median 0 per subject; only 2 of 28 subjects have 25 or more trials of both 2 and 3. So "heard" = rating 2 or 3. Click trials: not heard median 353, heard 364.
- **No-click trials.** 263 false reports in total (260 in the 26); false-report rate mean 0.125, median 0.10; 3 subjects with fewer than 3.
- **Totals (26 subjects).** Heard 0.523. Side correct: 0.725 overall, 0.887 when heard, 0.543 when not heard (SD over subjects 0.063). Heard-but-wrong: median 22.5 per subject.
- **The heard rate drifts at a fixed click.**
  - blocks of 100: variance of the block heard rate 0.0092 against binomial 0.0026 (real 0.0066);
  - sets of 20: variance 0.0249 against binomial 0.0129 (real 0.012, median 0.0074); 65% of subjects above 1.5 × binomial;
  - lag-1 autocorrelation of "heard": 0.122 raw, 0.091 within block.
- **A trap found and avoided.** "Heard" and "correct" on the **same** trial are tied (phi about 0.38) by the trial's own evidence. Any same-trial or same-set correlation of heard rate with accuracy is therefore positive with no drift at all. The measure in #1 uses only pairs of **different** trials.
- **A second trap.** If the criterion carries over from one trial to the next (hysteresis), pairs in which accuracy comes **before** the rating are contaminated (synthetic world: +0.0101). Pairs in which accuracy comes **after** are clean (−0.0009). The measure in #1 uses "heard at trial i, correct at a later trial j" only.
- **Null and planted spreads for study #1** (600 studies each, N 26; ρ⁺ is defined in #1):

  | World | Mean of ρ⁺ | SE of the group mean | FOLLOWS only / BELOW only / joint, at 95% |
  |---|---|---|---|
  | Shuffle of `correct` within subject (real ratings) | 0.0000 | 0.0031 | 0.00 / 0.98 / 0.02 |
  | Criterion drift only (synthetic) | 0.0000 | 0.0031 | same as the shuffle |
  | Criterion drift + hysteresis | −0.0009 | 0.0031 | same |
  | Sensitivity drift, sized to the real set-scale drift | +0.0208 | 0.0048 (between-subject SD 0.0247) | 0.998 / 0.00 / 0.002 |
  | Half of it / a third | +0.0115 / +0.0080 | – | 0.35 / 0.15 / 0.50 (half) |

  The sensitivity world assumes that the d′ for the side moves in proportion to the d′ for detection (fitted trial-level correlation of the two kinds of evidence: median 0.69). The bound 0.021 is that world's mean.
- **Null and planted spreads for study #2** (1,000 studies, N 26; C is defined in #2): shuffle and sensitivity worlds: mean 0, SE 0.0011. Criterion world: mean +0.0071, SE 0.0021 (analytic check: slope φ(z_FA)/φ(z_H) ≈ 0.49 × real set variance 0.012 = 0.0059). Half of it: 0.0036.
- **Not computed:** anything by side; anything paired with EEG.

**AAN4 prepared waves** (52 subjects, 15 central-parietal channels, nose reference; trials grouped by stimulus code only).

- Audible − no-tone: −3.86 µV at 80–140 ms, −4.32 at 160–260, +2.20 at 350–550, −4.43 at 80–260.
- Threshold (all answers) − no-tone: −1.03 µV (SE 0.20) at 160–260; −0.11 (SE 0.19) at 350–550; −0.36 (SE 0.16) at 160–550.
- No-tone single-trial SD: 8.35 µV (160–260), 7.04 (350–550).
- **Disclosure.** Share heard 0.447. With the published heard − unheard (−1.55 µV early; about +0.9 late, electrodes unverified), the missed − no-tone contrast in AAN4 is implied: about −0.34 µV early and −0.51 late (SE about 0.21). AAN4 is therefore **not blind** for that contrast. It is used as a predicted size for #4, which runs on other subjects.
- **State and probe anchors for #3.** Real variance of the local heard rate of threshold tones: 0.0196 for one set of 8 (reliability 0.37), 0.0132 for three sets (reliability 0.48). Null slope of the audible-tone response on the local heard rate (set order fully permuted; 58 audible trials per subject): SE 1.20 µV per unit at 80–260 ms (half-width 2.41; 3.72 at 0.05/16), 1.29 at 80–140, 1.03 at 350–550.
- **False reports.** 224 kept trials (31 subjects with 3 or more). A weighted false-report wave has a null SD of 0.61 µV at 160–260 ms.

**Sergent decoded outputs** (18 subjects; level and rating columns, decoder output grouped by level only). Share rated heard by level: 0.09, 0.15, 0.28, 0.55, 0.87, 0.98. Residual heard-rate state within block (levels 2–5, level removed): variance 0.0047, block-mean reliability 0.39. Loudest level (−5 dB, 152 trials, 0.98 heard) minus no-sound, in no-sound SD units: 2.12 late (250–600 ms), 1.10 early (100–250 ms). Null slope of the loudest-level output on the heard-rate state: SE 0.30 late, 0.25 early.

**LRclick prepared epochs** (average reference, 256 Hz). No-click single-trial SD at 15 central-parietal channels: 2.34 µV (160–260 ms), 1.91 (350–550); 80 kept no-click trials. **The click − no-click difference was not computed**, so #4 is blind there.

## Ranked list

### 1. ORIGINAL, TOP PICK, behaviour only: when a fixed click is heard more often, is it also localised better on later trials? Power about 0.8.
- **Question:** at one physical click level, does a stretch in which the click is rated "heard" more often also give more correct side answers, counting only trial pairs in which the side answer comes later than the rating?
- **Why now:** rounds 24–25 showed the heard rate drifts at a fixed stimulus, and ruled out neither cause. A criterion drift moves reports and leaves forced-choice accuracy alone. A sensitivity drift moves both. LRclick has both answers on every trial, and the side answer is given **before** the rating, so the rating cannot shape it. The log is on disk and unread beyond totals.
- **Data:** LRclick behaviour log, on disk, CC BY 4.0, N 26 (the authors' exclusions, fixed here). **Optional pool:** AAN3 behaviour log (about 0.1 MB, CC BY 4.0, needs download, 28 subjects; pitch answer instead of side). It is pooled only if a label-free structure check passes: identification answer before the rating, one fixed level per stimulus, sets definable from the script, at least 24 usable subjects. The pooling decision is made before either log is run.
- **Rivals (stated first):**
  - (a) criterion drift: reports move, accuracy does not; ρ⁺ = 0;
  - (b) sensitivity drift (arousal, attention, fit of the earphones): both move; ρ⁺ near 0.021;
  - (c) a mix: ρ⁺ between;
  - (d) same-trial dependence: removed by using different trials only;
  - (e) criterion hysteresis: removed by the direction of the pairs; a kill-test world;
  - (f) lapses (random side answers in a stretch that is also rated "not heard"): this **is** a sensitivity drift for the purposes of the question, and the label says only "accuracy follows";
  - (g) side-specific state (one ear drifts): pairs are pooled over sides; a same-side vs other-side split is a secondary.
- **Both outcomes:** ACCURACY-FOLLOWS says the drift in awareness reports at a fixed stimulus is at least partly a drift in what the listener can do with the sound, not only in what they say. BELOW-SENSITIVITY-SIZE says reports drift while later accuracy does not keep up, which, with round 25 #2, would leave the drift to something other than a simple criterion or a simple sensitivity state.
- **Measure and calls:** per subject, within each set of 18 click trials (40 sets), sum over ordered pairs i < j of (heard_i − p̄)(correct_j − ā), divided by the 153 pairs, averaged over sets, divided by √(p̄(1 − p̄)ā(1 − ā)). p̄ and ā are the subject's totals. ρ⁺ is the unweighted mean over subjects.
  - ACCURACY-FOLLOWS if the 95% lower bound > 0.
  - BELOW-SENSITIVITY-SIZE if the upper bound < 0.021. The bound is model-bound (proportional d′), and the label says so in its text.
  - ACCURACY-FOLLOWS-BELOW-SENSITIVITY-SIZE if both hold. INCONCLUSIVE otherwise. An upper bound below 0 is reported as BELOW-SENSITIVITY-SIZE with the sign noted; no rival predicts it.
  - **No-effect world** (pure criterion drift): it earns BELOW-SENSITIVITY-SIZE, which says only that ρ⁺ is under 0.021. That is true there.
- **Kill test (label-free):** `correct` shuffled within subject on the real ratings (the statistic is linear in `correct`, so the shuffle mean is fixed by totals and carries no hint of the real pairing); synthetic criterion, criterion + hysteresis, sensitivity and half-sensitivity worlds fitted to totals only; 1,000 studies each.
  - Gates: BELOW ≥ 0.80 in the shuffle and criterion worlds; FOLLOWS ≥ 0.80 in the sensitivity world; FOLLOWS (alone or joint) ≤ 0.07 in the shuffle, criterion and hysteresis worlds; BELOW (alone or joint) ≤ 0.07 in the sensitivity world.
  - **Null-world arithmetic (kill-test SE 0.0031, half-width 0.0064):** BELOW at 0 needs ρ̂ < 0.0146, z 4.7, passes above 0.99 (measured 0.98 alone + 0.02 joint). FOLLOWS in the sensitivity world (SE 0.0048, half-width 0.0099) needs ρ̂ > 0.0099, z 2.27, passes 0.988 (measured 0.998). False FOLLOWS at 0: 0.025 (measured 0.02–0.03).
- **Power at the real SE:**
  - at 1.3 × SE: BELOW in the criterion world 0.98; FOLLOWS in the sensitivity world 0.97. At 1.6 ×: 0.96 and 0.85;
  - in the half world the three true labels split 0.35 / 0.15 / 0.50, so the study always says something true but the joint label is the weak one;
  - **family-wise (0.05/13 to 0.05/16):** BELOW in the criterion world 1.00 (0.96–0.95 at 1.3 ×). FOLLOWS in the sensitivity world 0.95–0.93 at the kill-test SE, **0.57–0.52 at 1.3 ×** for LRclick alone, and about 0.95 at 1.3 × with AAN3 pooled (N about 54). The BELOW call survives the family-wise level on LRclick alone; the FOLLOWS call needs the pool;
  - chance the kill test passes: about 0.9 (the gates were met by the planner's own run; the risk is the builder's world fits).
- **Secondary (interval only):** ρ⁻ (accuracy earlier than the rating) as the hysteresis reading; same-side vs other-side pairs; block scale; Sergent vowel identification against the level-removed heard state (18 subjects, the level varies trial to trial, so no call).
- **Prior art (unverified):** the visual literature ties spontaneous swings in detection mostly to the criterion (prestimulus alpha: Iemi et al. 2017; Samaha et al. 2017; Wyart & Tallon-Baudry 2009 on baseline shift vs decision bias) and pupil-linked arousal to sensitivity (Pilipenko & Samaha, summary only). Vigilance work argues over criterion vs sensitivity with time on task (See et al. 1995; a recent review, summary only). No behaviour-only test using later-trial accuracy at a fixed auditory stimulus was found. Eklund, Gerdfeldter & Wiens 2021 report side accuracy by rating, not its drift (abstract only).
- **Value 5.5, about 1.5 h. Score 5.5 × 0.8 × 0.9 ÷ 1.5 = 2.6.**

### 2. AUDIT of our own round 25 #2, behaviour only: do reports of a click that was not there rise when the real click is heard more? Power about 0.85.
- **Question:** in LRclick, do false reports on the 2 no-click trials of a set follow the heard rate of the 18 clicks in the same set, at the size a criterion drift gives?
- **Why now:** round 25 #2 called BELOW-CRITERION-SIZE in AAN4 (C +0.0032 [−0.0027, 0.0092] against 0.0106, N 52) and failed the family-wise check. It was at the block scale with 60 no-tone trials. LRclick has 80 no-click trials, a higher false-report rate (0.125) and sets of 20, so the same question can be asked on new subjects at a finer scale with a kill-test SE of 0.0011 against a bound of 0.0071. It is also the other half of #1: together they place the drift on the criterion, the sensitivity, both or neither.
- **Data:** LRclick behaviour log, on disk, N 26. AAN3 log as in #1 (same structure check).
- **Rivals (stated first):** (a) criterion drift: C near 0.0071; (b) sensitivity drift: C = 0; (c) a mix; (d) false reports too rare to carry a drift (3 subjects under 3): they stay in, the measure is a covariance and is zero for them; (e) rating carry-over within a set (a false report raises the next ratings): a kill-test world; if it passes the false-call gate at 0.07 it is listed in the label text, if not the catch trial's two neighbours are left out of its set rate, fixed before sealing.
- **Both outcomes:** FALSE-REPORTS-FOLLOW overturns the direction of round 25 #2 in a second dataset. BELOW-CRITERION-SIZE repeats it, and this time the call can survive the family-wise level.
- **Measure and calls:** per subject, C = mean over the 80 no-click trials of (false report − subject false-report rate) × (heard rate of the 18 clicks in the same set − subject heard rate). Unweighted mean over subjects.
  - FALSE-REPORTS-FOLLOW if the lower bound > 0. BELOW-CRITERION-SIZE if the upper bound < 0.0071. Joint label if both. INCONCLUSIVE otherwise.
  - **No-effect world** (sensitivity drift only, or no drift): it earns BELOW-CRITERION-SIZE, which says only that C is under 0.0071. True there.
- **Kill test (label-free):** false reports shuffled over the no-click trials within subject (C is linear in them); synthetic criterion, sensitivity, half-criterion and carry-over worlds; 1,000 studies each.
  - Gates: BELOW ≥ 0.80 in the shuffle and sensitivity worlds; FOLLOW ≥ 0.80 in the criterion world; FOLLOW (alone or joint) ≤ 0.07 at 0; BELOW (alone or joint) ≤ 0.07 in the criterion world.
  - **Null-world arithmetic (kill-test SE 0.0011, half-width 0.0023):** BELOW at 0 needs Ĉ < 0.0048, z 4.4, passes above 0.99 (measured 0.97 alone + 0.03 joint). FOLLOW in the criterion world (SE 0.0021, half-width 0.0043) needs Ĉ > 0.0043, z 1.33, passes 0.91 (measured 0.994; the SE shrinks with the mean). With the analytic bound 0.0059 instead of 0.0071, BELOW at 0 still passes above 0.99.
- **Power at the real SE:** at 1.3 × (round 25 #2 came in at 1.36 ×): BELOW 0.97, FOLLOW 0.89. **Family-wise:** BELOW at 0 passes 0.99 (0.93–0.92 at 1.3 ×); FOLLOW in the criterion world 0.66–0.59 (0.14–0.10 at 1.3 ×). So a repeat of round 25 #2 would survive the family-wise check here; a reversal would stand at 95% only. Chance the kill test passes: 0.9.
- **Secondary (interval only):** block scale (weaker: FOLLOW 0.85 in the criterion world); AAN4 and LRclick C side by side, each in units of its own bound.
- **Prior art (unverified):** as for round 25 #2 (none found on false reports following the heard rate at a fixed stimulus); the criterion account of spontaneous detection swings is the default in the alpha literature.
- **Governance:** this repeats a sealed study, not a dropped one. It must be sealed **together with #1**: both read the same log.
- **Value 4, about 1.5 h alone (1 h after #1). Score 4 × 0.85 × 0.9 ÷ 1.5 = 2.0.**

### 3. ORIGINAL, EEG, no download: does the brain's response to a clearly audible sound follow the local heard rate of threshold sounds? Power about 0.45.
- **Question:** when threshold sounds nearby in time are being heard more often, is the early response to an always-heard probe sound larger?
- **Why now:** round 25 #3 bounded the slow-state part of the heard-vs-unheard difference, but that says nothing about whether the sensory response itself drifts with the heard rate. The audible tones in AAN4 (+10 dB, 60 per subject) and the loudest level in Sergent (0.98 heard) are probes: heard on almost every trial, so their response cannot differ by awareness, only by state. A sensory-gain state must show on them; a post-sensory or criterion state need not. No answer on the probe trial itself is used.
- **Data:** AAN4 prepared waves (N 52) and Sergent decoded outputs (N 18), both on disk. Results only for Sergent's trial-level outputs, as before.
- **Rivals (stated first):**
  - (a) sensory gain drifts and drives the heard rate: probe slope near 1 gain-world unit;
  - (b) the drift is after the sensory stage or in the criterion: slope 0;
  - (c) saturation: a gain change that matters at threshold is invisible at +10 dB. This rival makes a zero uninformative, which is why no bound call is offered;
  - (d) the probe changes the state (a loud sound makes the next threshold tones easier, round 24 #4 found this flat within 8 points): the local rate uses tones before and after the probe, and a before-only version is a secondary;
  - (e) slow EEG drift unrelated to hearing (impedance, sweat): the measure is a baseline-corrected evoked difference and block terms are removed.
- **Both outcomes:** PROBE-FOLLOWS gives the first evidence in this programme that the heard-rate drift has a sensory part. No call leaves it open; the study does not claim a flat probe.
- **Measure and calls:** per subject, the slope of the single-trial probe response on the local heard rate of threshold sounds (AAN4: mean at 80–260 ms, the probe's own set and one set either side, about 22 tones; Sergent: decoder output at 100–250 ms, level-removed heard state of the block). Each slope is divided by its dataset's gain-world slope, fixed here: AAN4 2.4 µV per unit (0.38 µV/dB × the psychometric slope, × reliability 0.48), Sergent 0.47 per unit. S is the unweighted mean over the 70 subjects.
  - PROBE-FOLLOWS if the 95% interval excludes 0 on the gain side. PROBE-OPPOSES if it excludes 0 on the other side. INCONCLUSIVE otherwise.
  - **No-effect world:** it earns INCONCLUSIVE in 0.95. No bound call exists, so no no-effect world can earn a claim.
- **Kill test (label-free):** set order (AAN4) or block order (Sergent) fully permuted within subject, which keeps every probe response and every local rate and breaks only their pairing; the slope is linear in the rate vector. Plants of 0 and 1 gain-world unit on the real probe trials.
  - Gates: each direction ≤ 0.07 at 0. **No detection gate:** pooled SE is 0.34 gain-world units, so a plant of 1 is detected in 0.80–0.87 by arithmetic, under the 0.90 that rule 3 needs.
  - **Null-world arithmetic:** each direction at 0: 0.025.
- **Power at the real SE:** truth 1 gain-world unit: about 0.8 at the kill-test SE, 0.6 at 1.3 ×. The gain-world size rests on an assumed psychometric slope (6–8% per dB in AAN4, unverified; 14% per dB read from Sergent's own levels). At half that size: 0.3. Taken together about 0.45. **Family-wise: about 0.2.** A call here would stand at 95% only. Chance the kill test passes: 0.6 (only the false-call gates, but two datasets and a scaling step).
- **Secondary (interval only):** late windows (AAN4 350–550 ms; Sergent 250–600 ms, pooled SE about 0.28); N1 alone (80–140 ms); before-only local rate; each dataset alone.
- **Prior art (unverified):** prestimulus state predicting detection is dense (alpha, pupil; see #1). An iScience 2024 study (summary only) reports evoked responses to near-threshold tones scaling with the rating. No test of a supra-threshold probe response against the local heard rate of threshold sounds was found.
- **Value 6, about 3 h. Score 6 × 0.45 × 0.6 ÷ 3 = 0.54.**

### 4. ORIGINAL, EEG: is a missed click different from silence late in the response? Power about 0.4.
- **Question:** in LRclick, does the late response (350–550 ms) to a click rated "not heard" differ from the response on no-click trials?
- **Why now:** stimulus-code averages in AAN4 plus the published heard − unheard number imply a missed tone sits about 0.5 µV **below** silence in the late-positivity window (z about 2.4, not blind, see the disclosure). That is a prediction with a size and a sign that LRclick can test blind: its click − no-click difference has not been computed.
- **Data:** LRclick BIDS, on disk, N 26, re-prepared with the nose reference and the authors' windows (about 1 h of the budget; whether the nose channel is in the BIDS files is the first check). **Optional:** AAN3 EEG (8.71 GB, CC BY 4.0, needs download) would add 28 subjects and cut the SE by about 0.72.
- **Rivals (stated first):**
  - (a) a missed click equals silence late: D = 0;
  - (b) a confident "nothing there" on silence carries a late positivity that an uncertain miss lacks: D below 0, as implied in AAN4;
  - (c) a weak trace of the click: D above 0 late, below 0 early;
  - (d) residue (round 19 #3): some "not heard" clicks were faintly heard. This predicts D **above** 0 late, the opposite of (b), so the sign separates them;
  - (e) the side answer: both trial types require a left/right key press before the rating, so motor activity is matched.
- **Both outcomes:** MISSED-BELOW-SILENCE repeats the AAN4 description blind and points to a decision or confidence signal on silence. MISSED-WITHIN-0.8 bounds any late difference under half the heard-vs-unheard negativity. MISSED-ABOVE-SILENCE would be a trace or residue and is reported as such.
- **Measure and calls:** D = mean at 350–550 ms over the authors' 15 central-parietal channels, clicks rated 1 minus no-click trials rated 1, nose reference; unweighted mean over subjects.
  - MISSED-BELOW-SILENCE / MISSED-ABOVE-SILENCE if the interval excludes 0. MISSED-WITHIN-0.8 if it lies inside ±0.8 µV. INCONCLUSIVE otherwise.
  - **No-effect world:** it earns MISSED-WITHIN-0.8, which says only that |D| is under 0.8 µV. True there.
- **Kill test (label-free):** pseudo "click" sets drawn from the rated-1 click trials themselves (two random halves compared, sizes 80 and the rest), so no click-vs-silence difference is read; plants of 0, ±0.8 and −0.5 µV.
  - Gates: WITHIN ≥ 0.80 at 0; each direction ≤ 0.07 at 0; WITHIN ≤ 0.07 at ±0.8. **No detection gate at −0.5** (arithmetic 0.6).
  - **Null-world arithmetic (kill-test SE 7.04 × √(1/80 + 1/350) ÷ √26 = 0.17, half-width 0.35):** WITHIN at 0 needs |D̂| < 0.45, z 2.6, passes 0.99. Bound worlds 0.025.
- **Power at the real SE (1.3 ×: 0.22, half-width 0.46):** truth 0 → WITHIN 0.88; truth −0.5 → a directional call in 0.58; truth −0.34 → 0.33. Taken together about 0.4. **Family-wise:** WITHIN at 0 about 0.45; direction at −0.5 about 0.19. Neither survives on LRclick alone; with AAN3 the direction reaches about 0.5. Chance the kill test passes: 0.85.
- **Secondary (interval only):** 160–260 ms; 160–550 ms; average reference.
- **Prior art (unverified):** old signal-detection work disagrees on a late positivity for correct rejections (Hillyard, Squires and colleagues 1971–1975: none on signal-absent judgments; later studies with equal probabilities and no cue: present). None was found for the Wiens paradigm; the lab's papers report heard vs unheard only (abstracts). The published late number for AAN4 was taken from a summary and its electrodes are unverified.
- **Governance:** round 25's planner dropped "AAN4: missed − no tone" at the early window for power. This is another dataset and window, with a sign prediction that separates the residue rival. Coordinator to confirm it is not a re-cut.
- **Value 4, about 3 h. Score 4 × 0.4 × 0.85 ÷ 3 = 0.45.**

## Considered and dropped by the planner (arithmetic; label-free anchors and published numbers only)

**Behaviour:**
- **Same-trial or same-set correlation of heard rate with accuracy (the first form of #1).** Trial-level dependence alone gives about 0.38 with no drift. Invalid; replaced by the later-trial measure.
- **Block-scale forms of #1 and #2.** #1 as a block covariance: t about 3.4 in the sensitivity world, family-wise 0.47–0.78 at 1.3 × SE. #2 at block scale: FOLLOW 0.85 in the criterion world, under 0.90.
- **LRclick: is the next click on the same side heard or localised better?** SE 0.015 against a likely 3 points: z 2.
- **LRclick: ear-specific vs central state** (does the heard rate of left clicks follow that of right clicks?). The authors' exclusions and per-side levels confound the inference; no bound could be fixed.
- **Any response-time contrast** (missed vs silence, heard vs unheard speed): the lapse and slow-state worlds gave false calls in 0.73–1.00 in round 25 #1. Not re-cut.

**EEG, on disk:**
- **LRclick: does the negativity grow with the 3-step rating?** Rating 3 is unused (median 0; 2 subjects with 25 of each). Dead.
- **False-report EEG (a "heard" wave with no sound).** AAN4: null SD 0.61 µV against a full-size 1.55, 2.5 SD. With LRclick pooled about 3.6. A bound call needs 6.5 or more.
- **AAN4: missed − no-tone at the early or late window.** Now foreseeable (−0.34 and −0.51 µV, see the disclosure). Not blind; becomes #4's prediction.
- **AAN4: late positivity and slow state (round 25 #3 at the late window).** Foreseeable from the sealed result and the published late size; the precondition passes in about 0.84.
- **AAN4: decoder trained on one response rule, tested on the other.** Both outcomes foreseeable from the published "unaffected by response requirement" intervals.
- **LRclick: does the late side code follow the answer or the click?** The answer is a left or right arrow key, so the late window is motor-confounded; the early window gives z under 2 (side AUC 0.521 early, round 25 anchor).
- **LRclick: unheard correct vs unheard incorrect, early negativity.** Predicted 0.24 µV, z about 1.5. Also a neighbour of round 25 #4.
- **Heard threshold tone vs audible tone (same answer, 10 dB apart).** The rivals do not separate: every account predicts a larger response to the louder tone.
- **Negativity by history, response speed or session half.** SE 0.32–0.47 µV against likely sizes of 0.3–0.5.
- **Prestimulus alpha and heard rate vs accuracy.** Prior art dense (Wöstmann et al. 2019; Iemi et al. 2017; Samaha et al. 2017; unverified); z 2–3.
- **Cross-modal transfer of an awareness decoder.** Prior art (Sanchez et al. 2020; unverified).
- **ds006171, Cohen, ds001810, other Sergent cuts:** nothing new since round 25. Report-screen overlap still limits late claims in ds006171; Cohen has no licence.

**New data:**
- **Loudspeaker lateralisation 2024 (figshare 25610217, CC BY 4.0, 20.29 GB):** over the 20 GB guide, and its natural question is round 25 #4 again (dropped at AUC 0.540). No re-cut.
- **ds006171 cue tasks (52.5 GB):** z 2.2 for the attention rival. Too large for the yield.
- **Detection vs identification 2023 (21354195, 10.0 GB) and Gabor 2018 (5418967, 13.5 GB):** visual, staircased; no fixed-stimulus drift question and no anchor read.
- **MetaMosquito intracranial set:** 8 patients.

## Do first (top pick, #1)

1. Read the published LRclick paper's behaviour section (open text only, about 15 min) for any report of side accuracy against the heard rate over time. If one exists, #1 is not blind: report it as a description and go to #3.
2. Decide the AAN3 pool before any run: fetch only the AAN3 log zip (about 0.1 MB) into its own empty folder under `datasets/local/`, read the task script and headers, and apply the structure check in #1. Record pool or no pool.
3. Write the label-free kill tests for #1 and #2 in one loader (within-subject shuffles and the synthetic worlds; 1,000 studies each; about 40 min, 1 process). Check every gate listed.
4. If the gates pass, write both preregs and **seal #1 and #2 together** before either is run, with the family-wise line (m = 13 and 14) in each. If #1 fails a gate, drop it with no re-cut and seal #2 alone; if #2 fails, the reverse.
5. Then #3 (no download). #4 only after the coordinator's ruling on the re-cut question and on the AAN3 EEG download.

## Coordinator rulings (2026-12-08)
1. **AAN3 behaviour log (about 0.1 MB, CC BY 4.0): approved.** Whether to pool it is decided by the draft's label-free structure check, written down and run before any labelled analysis, and recorded in the DESIGN before sealing. **AAN3 EEG (8.71 GB): deferred** until #4 is reached and its kill test is specified.
2. **#2 is allowed.** It is a test of round 25 #2's sealed result on new subjects, not a re-cut of a dropped question. #1 and #2 read the same logs: both are built, reviewed and sealed before either is run.
3. **#4 is allowed, last in order.** The "no re-cut" rulings (round 19 #3, round 21 #3) forbid the same contrast on the same data after a drop. #4 is a different dataset and window, with a sign prediction fixed in advance. Its predicted size comes from AAN4, which is no longer blind for that contrast; it must say so, and LRclick's click − no-click difference must stay uncomputed until it is sealed.
4. **Model-based bounds** (#1: 0.021; #2: 0.0071) are re-derived by the builder and checked by the pre-seal review before sealing. If the re-derivation changes a bound, the new value and its arithmetic go in the DESIGN before any kill test runs.
5. #3 has no detection gate, by the 0.90 rule. Its power is low (about 0.45, family-wise about 0.2), so it is built only if #1 and #2 are done or dropped.

## Coordinator decision (2026-12-08): #3 and #4 shelved
- **#3:** built, kill test passed. Label-free `check` puts power at about 0.25 (family-wise about 0.1), and a time-trend rival can mimic PROBE-FOLLOWS. Shelved before sealing; see `experiments/probe_follows_state/DESIGN.md`.
- **#4:** not built. Power about 0.4, neither call survives family-wise on LRclick alone, and its size forecast comes from non-blind AAN4. Shelved. The 8.7 GB AAN3 EEG download is not made.
- Round 26 is closed: #1 and #2 run (both red-teamed, SURVIVES WITH CAVEATS), #3 and #4 shelved.
