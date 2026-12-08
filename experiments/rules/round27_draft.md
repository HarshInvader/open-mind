# Fable round 27 (draft, 2026-12-08; not committed, not sealed)

Two sealed studies and one description with no call. Mix: 2 original (#1 sealed, #3 description only), 1 audit (#2). Both sealed studies are EEG, share one preparation, and need one download: the AAN3 EEG (8.71 GB, CC BY 4.0), which round 26 deferred. Score = value × family-wise power × chance the checks pass ÷ hours. Prior art is from 8 web-search summaries, one open thesis read by keyword (Gerdfeldter 2025, DiVA) and memory: **unverified** throughout. No answer was paired with an EEG trial for this plan. Labelled inputs are behaviour totals (counts of answer types per subject and per set), published group numbers, and the sealed and red-team numbers of rounds 25–26.

**Why only two sealed studies.** The brief for this round is that no main call may have family-wise power under 0.6. With 14 sealed calls the next ones are judged at alpha 0.05/15 to 0.05/18, which needs an effect of about 4.4 kill-test SEs once the 1.3 × allowance is applied (3.1 for the critical value, 0.25 for power 0.6, × 1.3). Every candidate was put through that arithmetic. Two pass. More than twenty do not, and are listed with their numbers.

## Why this round asks what the negativity tracks

- **Where rounds 25–26 ended.** The heard rate at a fixed sound drifts. False reports follow it by a third to two thirds of the criterion size (rounds 25 #2, 26 #2). Accuracy co-moves with it, but about 85% of that runs through the later trial's own rating (round 26 #1 red team), so it does not show a sensitivity drift. The EEG probe (round 26 #3) and missed-vs-silence (round 26 #4) were shelved on power.
- **What survives the family-wise arithmetic is a different kind of contrast.** Splits of the awareness negativity by history, speed or state predict a fraction of it and die at 1.5–2 SE. A contrast survives only when a rival predicts the **whole** negativity (about 1.55 µV in AAN4, 9 SE) and another predicts none. Two trial types do that, and neither has been read:
  - **heard but wrong:** the sound was rated "heard" and its side or pitch was named wrongly (median 22 per subject in LRclick, 33 in AAN3);
  - **false report:** "heard" on a trial with no sound (240, 260 and 399 trials in AAN4, LRclick and AAN3).
- **Together they ask one question:** does the negativity go with the report "heard" whatever was there (then both carry it), with a sound that was correctly taken in (then neither does), or with a sound plus the report (then heard-but-wrong carries it and a false report does not)?
- **Lessons applied (rounds 25–26).**
  - Power is stated at the family-wise level first, at 1.3 × the kill-test SE, for every call. The 1.3 × is checked against a label-free anchor for between-subject variation (below): it comes to 1.07–1.18 × here.
  - Slow trends and criterion drift are removed by design, not by a secondary: both primaries compare trials **inside** short strata (sets of 20 trials; blocks of 100 for false reports). Both rivals are also kill-test worlds.
  - No kill test uses real answers paired with EEG, so nothing can leak. Worlds are built from pseudo-labels at the real counts on the real EEG noise, with planted sizes.
  - Labels say only what the interval shows. Neither study claims "report-bound" or "stimulus-bound" in its label.
- **Datasets, sizes and licences (figshare API, read 2026-12-08; all CC BY 4.0).**

  | Dataset (figshare DOI 10.17045/sthlmuni.…) | What | N | Size | Used below |
  |---|---|---|---|---|
  | **9724280** "AAN3", Eklund, Gerdfeldter & Wiens 2020 | two pitches at a fixed threshold level; pitch answer, then rating 1–3; 720 tones + 80 no-tone | 28 | logs on disk; **EEG 8.71 GB record (EEG zip about 7.5 GB), not on disk** | #1, #2 |
  | **13067018** "LRclick", 2021 | click at a fixed threshold level, left or right; side answer, then rating 1–3; 720 clicks + 80 no-click | 26 | on disk (logs, BIDS, prepared epochs) | #1, #2 |
  | **8281406** "AAN4", 2019 | tone at threshold, heard / not heard; 480 threshold, 60 audible, 60 no-tone | 52 | on disk (logs, raw, prepared waves) | #2 |
  | 7165300 "AAN1/2", Eklund & Wiens 2019 | tone at threshold with rating; 80 no-tone trials, false reports 6–9% (search summary) | not read | 2.64 GB (EEG zip 1.16 GB, logs inside it) | optional pool for #2 |
  | 25610217 loudspeakers 2024 | 13 loudspeakers, **roving staircase** throughout (thesis) | 56 (37 final) | 20.29 GB (logs 0.36 MB) | not ranked |
  | 21354195 detection vs identification 2023; 26879077 digits and letters 2026; 5418967 Gabor 2018 | visual, opacity set by running staircases | 43; 58; 35 | 10.0; 11.94; 13.5 GB | not ranked |

- **Sergent 2021 decoded outputs** (on disk, 18 subjects): description only this round. With 17 degrees of freedom the family-wise critical value is 3.44–3.49, so a call needs about 6.4 kill-test SEs.
- **Cohen (OSF 6d5av): no licence.** Not ranked. Results only.

Rules used for every study (rounds 23–26, unchanged):
1. Calls use a two-sided 95% t-interval over subjects.
2. False-call gate ≤ 0.07, measured where the truth sits on the bound (arithmetic 0.025).
3. Detection gate ≥ 0.80 only where arithmetic gives ≥ 0.90 at the kill-test SE.
4. Only the listed gates are run. No ratios of two estimated quantities. Bounds are fixed here, in units of a published constant.
5. Each call label states only what the interval shows. Each study says what its no-effect world earns. When both bounds hold, the joint label is used.
6. **New this round:** no study is sealed unless its main call has family-wise power ≥ 0.6 at 1.3 × the kill-test SE, re-computed by the builder from the label-free check.

**Family-wise check (docs/MULTIPLE_TESTING.md).** 14 calls are sealed in rounds 20–26. New calls are reported at alpha 0.05/15 to 0.05/18. Two-sided t critical values:

| Degrees of freedom | 95% | 0.05/15 | 0.05/16 | 0.05/18 |
|---|---|---|---|---|
| 17 (Sergent) | 2.11 | 3.41 | 3.44 | 3.49 |
| 52 (#1) | 2.01 | 3.08 | 3.10 | 3.14 |
| 83 (#2) | 1.99 | 3.02 | 3.04 | 3.08 |

All family-wise powers below use the 0.05/18 column.

## Planner's label-free anchors (throwaway scripts in `/tmp/r27/scripts`, not in the repo)

**The unit: 1 full negativity.** Each dataset's published heard − unheard difference at its own window and channels, as a fixed constant A. AAN4: 1.55 µV at 160–260 ms (round 25 #3, sealed; r 0.994 with the authors). LRclick and AAN3: to be read from the papers' open result files before the build (not read yet). Every measure below is a difference of trial means divided by A, so "1" means the whole negativity and "0" means none. A is a constant, not an estimate from the run, so this is not a ratio in the sense of rule 4.

**Single-trial strength.** AAN4: A ÷ the no-tone single-trial SD = 1.55 ÷ 8.35 = 0.186 (round 26 anchor). **Assumed the same in LRclick and AAN3.** This is the main unknown of the round: LRclick's prepared epochs are average-referenced (no-click SD 2.34 µV) and its published size in that reference has not been read. The builder's first step measures it label-free (published A ÷ no-sound SD in the same pipeline). If it is lower, the powers below fall in proportion.

**Counts (behaviour totals; no EEG).**

| | LRclick (26) | AAN3 (28) | AAN4 (52) |
|---|---|---|---|
| No-sound trials | 80 | 80 | 60 |
| False reports: total, rate, median per subject | 260, 0.125, 8 | 399, 0.178, 13 | 240, 0.077, 3 |
| Subjects with ≥ 3 false reports | 23 | 27 | 34 |
| Heard-but-wrong: median (min) per subject | 22.5 (9) | 33 (6) | – (no identification answer) |
| Heard-and-right / not heard, median | 337 / 353 | 288 / 398 | – |

- AAN3 subject 1 has accuracy 0.242 (reversed keys; round 26 red team). For this subject "wrong" means right. Rule fixed here: a subject with overall accuracy under 0.40 is left out of #1 (53 subjects remain). The subject stays in #2, which uses no identification answer.
- **Projected kill-test SEs, in units of A** (per-subject variance = (1/n₁ + 1/n₂) ÷ 0.186², with the two trial counts taken inside strata; subjects weighted by their effective trial count):

  | Contrast | Subjects | Unweighted SE | Weighted SE |
  |---|---|---|---|
  | #1 heard-but-wrong − not heard, inside sets of 20 | 53 | 0.179 | **0.141** |
  | the same, LRclick alone / AAN3 alone | 26 / 27 | 0.250 / 0.254 | 0.200 / 0.199 |
  | #2 false report − correct "no", inside blocks, ≥ 3 false reports | 84 | 0.246 | **0.215** |
  | the same without AAN3 | 57 | 0.319 | 0.284 |

  Stratifying costs 10% of the SE in #1 (0.128 → 0.141) and 4% in #2.
- **Between-subject variation (label-free anchor from sealed, published numbers).** AAN4's per-subject negativity has SD 1.27 µV over 52 subjects (interval [−1.90, −1.21]). Trial noise accounts for 0.78 µV of it (8.35 × √(1/210 + 1/260)). The real between-subject SD is therefore about 1.0 µV = 0.65 A. In a world where the tested trial type carries the full negativity this adds 0.65/√N to the SE: #1 becomes √(0.141² + 0.089²) = 0.167 (**1.18 ×**); #2 becomes √(0.215² + 0.084²) = 0.231 (**1.07 ×**). In a zero world it adds nothing. The 1.3 × budget covers both.
- **What is and is not blind.**
  - AAN4's heard − unheard difference is known (−1.55 µV). Its false-report wave has never been computed (round 26 computed only a null SD).
  - LRclick and AAN3: no answer has been paired with EEG by this programme. The published heard − unheard sizes will be read; no published split by false report or by wrong answer was found (unverified; the papers were not opened).
  - Round 26's red team found, on the logs, that accuracy among "heard" trials does not follow the earlier heard rate (−0.0001 [−0.0015, +0.0013]). So heard-but-wrong trials are not known to cluster in liberal stretches. This is behaviour only and exploratory; the design does not rely on it.
- **Not computed:** anything pairing an answer with EEG; anything by side or pitch.

## Ranked list

### 1. ORIGINAL, TOP PICK, EEG: when a sound is heard but named wrongly, is the awareness negativity still there? Family-wise power 0.99 in either pure world.
- **Question:** in LRclick and AAN3, do trials rated "heard" with a wrong side or pitch answer carry the same early negativity (against "not heard" trials) as trials rated "heard" with the right answer?
- **Why now:** the negativity is the lab's candidate correlate of hearing. Their contrast uses heard-and-right trials only, so it cannot say whether the negativity goes with hearing *something* or with taking in *what it was*. Heard-but-wrong trials split the two, and the rivals differ by the whole effect. Counts are 22–33 per subject, which the pooled sample turns into an SE of 0.14 A.
- **Data:** LRclick EEG (on disk) and **AAN3 EEG (needs download, 8.71 GB, CC BY 4.0)**. N 53. LRclick alone has family-wise power 0.70 weighted and 0.40 unweighted, with a critical value of 3.3; the pool is the design.
- **Rivals (stated first):**
  - (a) the negativity goes with the report "heard" (detection): H = 1;
  - (b) it goes with correctly taken-in content: H = 0;
  - (c) it scales with the strength of the evidence, and wrong answers come from weaker evidence: H between 0 and 1. Not computed here; it needs a model of how EEG maps to evidence;
  - (d) key slips (heard and right, wrong key): H = 1. Not separable from (a); the label does not claim detection;
  - (e) heard-but-wrong trials are false "heard" reports from a liberal stretch, and the EEG differs between stretches (criterion drift with a slow EEG state, or a session trend): a positive H with no trial-level link. Removed by comparing inside sets of 20 trials (about 80 s). A kill-test world;
  - (f) rating-gated answering (people answer carefully only when they rate "heard"): this changes how many wrong answers there are, not their EEG. A kill-test world, to show it earns no false call;
  - (g) state faster than a set (carry-over over 1–2 trials, round 26 #2 red team): not removed. The label text says "inside 80-second stretches".
- **Both outcomes:** WRONG-CARRIES at full size says the negativity belongs to hearing something, not to getting it right; it would match the visual result that the negativity is stronger at the detection than the identification threshold (Wiens et al. 2023, summary only). BELOW-FULL says a "heard" report is not enough: the negativity needs the content to be taken in, or strong evidence. Either way #2 then tells whether a sound is needed at all.
- **Measure and calls:** per subject, inside each set of 20 trials that holds both kinds, the mean over 160–260 ms (each dataset's own published window and channels) of heard-but-wrong trials minus not-heard sound trials; sets combined with weights n₁n₂/(n₁ + n₂); divided by A. H is the mean over subjects, weighted by each subject's summed set weight (fixed from the logs before any EEG is read).
  - WRONG-CARRIES if the 95% lower bound > 0. BELOW-FULL if the upper bound < 1. WRONG-CARRIES-BELOW-FULL if both. INCONCLUSIVE otherwise.
  - **Precondition:** the run's own heard-and-right − not-heard difference, same strata, must have a 95% lower bound above 0.5 A. If not, the label is NO-CONTRAST and no other call is made.
  - **No-effect world** (wrong trials look like not-heard trials): it earns BELOW-FULL, which says only that heard-but-wrong trials carry less than the whole negativity. True there.
- **Kill test (label-free):** no real answer is paired with EEG. Each subject's real epochs get pseudo-labels at the real per-set counts (drawn afresh each study), a planted negativity of A on pseudo-heard-and-right trials with between-subject SD 0.65 A, and a plant of 1, 0 or 0.6 A on pseudo-wrong trials. Extra worlds:
  - DRIFT: the share of "heard" and of wrong answers varies by set and falls over the session at the real sizes (logs only), and the EEG carries a slow state sized so that the between-set part of the heard − not-heard contrast is 0.30 µV (round 25 #3's bound), plus a linear session trend; plant 0 on wrong trials;
  - GATED: criterion drift with rating-gated answers; plant 0;
  - 1.3 × and 1.6 × SE versions of the pure worlds.
  - Gates: BELOW-FULL ≥ 0.80 at plant 0; WRONG-CARRIES ≥ 0.80 at plant 1; WRONG-CARRIES (alone or joint) ≤ 0.07 at plant 0, in DRIFT and in GATED; BELOW-FULL (alone or joint) ≤ 0.07 at plant 1.
  - **Null-world arithmetic (SE 0.141, half-width 0.283):** BELOW-FULL at 0 needs Ĥ < 0.717, z 5.1, passes above 0.99. WRONG-CARRIES at 1 (SE 0.167 with between-subject spread, half-width 0.335) needs Ĥ > 0.335, z 4.0, passes above 0.99. False calls at the bounds: 0.025. DRIFT: the stratified measure removes set-level and slower terms, so 0.025.
- **Power at the real SE:**
  - **family-wise, 1.3 × SE (0.183):** plant 1 → WRONG-CARRIES 0.99; plant 0 → BELOW-FULL 0.99; at 1.6 × both 0.90. Unweighted mean instead of weighted: 0.88;
  - middle world (plant 0.6): WRONG-CARRIES 0.55 family-wise, 0.90 at 95%; the joint label about 0.5 at 95%. A truth near the middle gives a one-sided or tentative result;
  - if the single-trial strength in LRclick and AAN3 is 0.13 instead of 0.186, the SE is 0.20 and the pure-world family-wise power is 0.75;
  - chance the checks pass: 0.65 (the strength check, a new EEG preparation, and the weighted interval's false-call gate).
- **Secondary (interval only):** late positivity (350–550 ms), same contrast; each dataset alone; unweighted mean; heard-but-wrong minus heard-and-right directly; Sergent, heard (rated ≥ 3) vowels named wrongly vs rightly on the late decoder output (18 subjects, description).
- **Prior art (unverified):** visual work separates detection from identification with the negativity (Koivisto and colleagues 2017; Wiens et al. 2023: stronger at the detection threshold; change-blindness "sensing" studies, Busch et al. 2009). Eklund et al. 2020 (AAN3's paper) asks whether the negativity is confounded by performance and concludes it is not; from summaries it compares heard and unheard trials at matched correctness. Whether it reports heard-but-wrong trials is **not known**: read it first (Do first, step 1). No auditory analysis of heard-but-wrong trials was found in one search.
- **Value 6.5, about 3.5 h (half the shared preparation + 2 h). Score 6.5 × 0.9 × 0.65 ÷ 3.5 = 1.1.**

### 2. AUDIT of a published claim and of our round 23 #1, EEG: does a report of a sound that was not there carry the awareness negativity? Family-wise power about 0.7.
- **Claim audited:** a 2025 NeuroImage study from Turku (summary only) reports the negativity on hallucinated tones after conditioning, with the late positivity absent, and reads it as showing the negativity is a correlate of experience proper. The generic flaw: very few false reports per subject, produced by a conditioning procedure. Our own round 23 #1 found the opposite direction for the late pattern in Sergent (false reports carried 5% of it; STIMULUS-BOUND, INCONCLUSIVE family-wise).
- **Question:** in three datasets with spontaneous false reports, is the 160–260 ms response on no-sound trials rated "heard" more negative than on no-sound trials rated "not heard", by the size of the full negativity?
- **Data:** AAN4 (prepared, on disk), LRclick (on disk), **AAN3 EEG (the same download as #1)**. Subjects with at least 3 false reports: 84. Without AAN3 the family-wise power is 0.34, so AAN3 is required. **Optional:** AAN1/2 (2.64 GB, CC BY 4.0, needs download; N and structure not read) would lift the power to about 0.9 if it adds about 35 usable subjects.
- **Rivals (stated first):**
  - (a) the negativity goes with the report or the internal evidence: F = 1. An equal-variance detection model in which the EEG reads the evidence gives about 1.2 (difference of conditional means: 1.95 on no-sound trials against 1.60 on sound trials, at heard 0.45 and false reports 0.10);
  - (b) the negativity needs a sound: F = 0;
  - (c) false reports are slips or guesses with no percept: F = 0. Not separable from (b); the label claims neither;
  - (d) a false percept is not locked to the moment a sound would have come: F near 0 although (a) is true. The builder checks from the task scripts whether a cue marks that moment; if none does, the BELOW-FULL label text says "time-locked";
  - (e) false reports cluster in liberal stretches (round 26 #2: they follow the set heard rate; 56% of that is between blocks) and the EEG has a slow state or trend: removed by comparing inside blocks of 100 trials; a kill-test world. Arithmetic for what is left inside blocks: a false report raises the expected local heard rate by C ÷ (F̄(1 − F̄)) = 0.0038 ÷ 0.13 = 0.03; even a state of 1 A per unit of heard rate would add 0.03 A;
  - (f) motor: in AAN4 a false report means a key press under one instruction and none under the other. The difference is taken inside instruction, then combined. In LRclick and AAN3 both trial types end with the same two key presses.
- **Both outcomes:** FALSE-REPORT-CARRIES repeats the Turku result with spontaneous false reports in three datasets, and with #1 it would tie the negativity to the report. BELOW-FULL contradicts the published reading at its stated size and agrees with round 23 #1: the negativity then needs a sound.
- **Measure and calls:** per subject, inside each block (and instruction, AAN4), mean at 160–260 ms of no-sound trials rated "heard" minus no-sound trials rated "not heard"; blocks combined with weights n₁n₂/(n₁ + n₂); sign set so that the direction of the negativity is positive; divided by A. F is the mean over subjects with at least 3 false reports, weighted by the summed block weight.
  - FALSE-REPORT-CARRIES if the 95% lower bound > 0. BELOW-FULL if the upper bound < 1. Joint label if both. INCONCLUSIVE otherwise, or if fewer than 70 subjects are eligible.
  - **No-effect world** (false reports look like correct "no" trials): it earns BELOW-FULL, which says only that false-report trials carry less than the whole negativity. True there.
- **Kill test (label-free):** pseudo false-report labels drawn among each subject's real no-sound epochs at the real per-block counts; plants of 0, 1, 1.2 and 0.5 A (plants above 0 with between-subject SD 0.65 A). Extra worlds: DRIFT (pseudo false reports drawn with the real between-block and within-block clustering from the logs; EEG slow state and session trend at measured sizes + 2 SE; plant 0); 1.3 × and 1.6 × SE.
  - Gates: BELOW-FULL ≥ 0.80 at 0; CARRIES ≥ 0.80 at 1; CARRIES (alone or joint) ≤ 0.07 at 0 and in DRIFT; BELOW-FULL (alone or joint) ≤ 0.07 at 1.
  - **Null-world arithmetic (SE 0.215, half-width 0.428):** BELOW-FULL at 0 needs F̂ < 0.572, z 2.66, passes 0.996. CARRIES at 1 (SE 0.231) needs F̂ > 0.46, z 2.34, passes 0.99. False calls at the bounds: 0.025.
- **Power at the real SE:**
  - **family-wise, 1.3 × SE (0.28):** plant 1 → CARRIES 0.69; plant 0 → BELOW-FULL 0.69; plant 1.2 → CARRIES 0.89. At 1.6 ×: 0.43. With all subjects who have at least 1 false report (99): 0.72. Unweighted: 0.57, **under the bar; the weighted mean is part of the design**;
  - at 95%, 1.3 ×: 0.94 in either pure world;
  - half world (0.5): 0.10 family-wise. A half-size truth is INCONCLUSIVE; the study says so in advance;
  - chance the checks pass: 0.6.
- **Secondary (interval only):** late positivity (350–550 ms), the direct counterpart of round 23 #1 (as its own call it has family-wise power 0.27 at AAN4's late strength of 0.13, so it is not a call); each dataset alone; N1 window (80–140 ms); AAN4 by instruction.
- **Prior art (unverified):** the Turku 2025 study above; a 2021 Frontiers study of speech illusions in noise (early negativity and late positivity on false alarms; summary only); a recent paper on listening errors reporting a negativity on false alarms against correct rejections (summary only); Squires, Squires & Hillyard 1975 (high-confidence false alarms carry a P3 equal to hits; abstract). None used the Wiens datasets; the lab's own papers use no-sound trials for behaviour only (summary).
- **Governance:** round 26's planner dropped "false-report EEG" by arithmetic on AAN4 + LRclick (3.6 SD). Nothing was looked at. This is that question with a third dataset and a fixed full-size bound. Coordinator to confirm it is new data and not a re-cut. It must be **sealed together with #1** (same epochs, same logs).
- **Value 5.5, about 3.5 h (half the shared preparation + 2 h). Score 5.5 × 0.7 × 0.6 ÷ 3.5 = 0.66.**

### 3. ORIGINAL, description only, no call, not in the family: can sensitivity drift be told from criterion drift when answers are rating-gated?
- **The planner's answer: not with accuracy, on any dataset found.**
  - If people answer the identification question well only when they rate "heard", accuracy is a function of the rating. Whatever moves the rating (criterion or sensitivity) then moves accuracy by the same amount. The "part not through the later trial's rating" (round 26 #1 red team: +0.0049, 15%) measures how gated the answers are, not what drifts.
  - **What is immune to gating:** false reports on no-sound trials. A criterion moves them; sensitivity does not; no accuracy is involved. In detection-model terms, C ÷ (criterion-size C) estimates Var(criterion) ÷ Var(criterion + sensitivity) when the two are uncorrelated.
  - **Where that stands (all non-blind):** AAN4 0.30 [−0.25, 0.87]; LRclick + AAN3 0.66 [0.36, 0.96]. Weighted together 0.58 (SE 0.13); at the family-wise level [0.18, 0.98]. A gated mix of about 0.6 criterion and 0.4 sensitivity predicts ρ⁺ of 0.6 × 0.028 + 0.4 × 0.045 = 0.035 (observed 0.032) and a direct part of 0.4 × 0.014 = 0.0056 (observed 0.0049). So one reading fits all four numbers: **answers mostly rating-gated, and roughly three fifths of the drift in the criterion.** This is post hoc on seen data and is not a result.
- **What would test it, and why none is ranked:**
  - new subjects for C: the per-subject SD is 1.1 criterion units, so a positive call at 0.6 needs 64 subjects for family-wise power 0.6, and "below 1" needs 143. The only fixed-level dataset left is AAN1/2 (about 40 subjects, unverified): 0.29;
  - the direct part on new subjects: 300 subjects for 0.61;
  - accuracy among "not heard" trials following the heard rate (+0.0026, exploratory): 180 subjects for 0.65;
  - the other Wiens datasets (loudspeakers 2024, headphone cues 2025, detection vs identification 2023, digits 2026) run a staircase throughout, so there is no fixed stimulus;
  - a stimulus-coded EEG read-out: 1.4–2.0 SE (dropped list).
- **What to do (about 1 h, no seal):** write the table above into `docs/RESEARCH_STATE.md` and the two round 26 RESULTS files as a joint reading, marked post hoc, with the three sample sizes that would test it. State the design that could: a fixed-level task with 30–50% no-sound trials, or a two-interval forced choice with a rating, in 150 or more subjects. No such open dataset was found in the searches.
- **Value 4, about 1 h. No power figure applies; no score.**

## Considered and dropped by the planner (arithmetic; behaviour totals, label-free anchors and published or sealed numbers only)

Family-wise power is at 0.05/18 and 1.3 × SE unless stated.

**The open question of round 26 #1 (see #3):**
- **False reports follow the heard rate, new subjects (AAN1/2 logs):** about 40 subjects, per-subject SD 1.1 criterion units: positive call at 0.6 → 0.29.
- **Pooled estimate of the criterion share over AAN4 + LRclick + AAN3:** all three already read. Foreseeable: 0.58, family-wise [0.18, 0.98].
- **Direct part, or accuracy among "not heard" trials, on new data:** 300 and 180 subjects needed; none exist.
- **Is the session-long fall in "heard" a criterion change (do false reports fall too)?** Criterion size −0.055 against an SE of 0.016 over 106 subjects: 0.34. Half the sample is non-blind (red team: −0.009 [−0.054, +0.036]).
- **Sergent: at a matched rating, does a louder vowel get named better (a test of gating)?** 18 subjects (critical value 3.49); rating noise alone produces a level effect, so the rivals do not separate.
- **Threshold-sound response against the heard rate of the other sounds in the set** (the shelved round 26 #3 with 8 × the trials): predicted −1.55 × reliability 0.42 = −0.65 µV per unit against an SE of 0.48 (AAN4): z 1.4, power 0.02; pooled over 106 subjects z 2.0, power 0.06.

**Behaviour:**
- **Do false reports have content (side or pitch of the previous heard sound)?** 12 false reports per subject, half after a heard sound: SE 0.021–0.03; a family-wise call needs a 9–13 point effect. No size on record; response repetition is not separable.
- **AAN4: after a clearly audible tone, is the next threshold tone heard more?** FLAT-WITHIN-5 has power 0.82, but a 3-point effect only 0.24, prior art is dense (sequential effects in detection) and round 24 #4 already found it flat in Sergent. Value under 4.
- **AAN4: is the drift a press-propensity drift (it would flip sign with the instruction)?** Audible tones are missed on 2.4% of trials, which caps lapses far below the block-to-block drift (3.7 × binomial, round 25 #2). One outcome only.
- **Confidence Database (CC0):** no dataset found with a fixed stimulus, no-stimulus trials and an awareness rating; state-switching and "confidence leak" prior art is dense (from memory).
- **Any response-time contrast:** as in rounds 21 and 25 (lapse worlds). Not re-cut.

**EEG:**
- **False-report EEG without AAN3:** SE 0.284 × 1.3: 0.34. With AAN3 it is #2.
- **False reports at the late window as its own call (audit of round 23 #1):** AAN4's late strength is 0.9 ÷ 7.04 = 0.13 (size unverified): 0.27. Kept as #2's secondary. If the builder's label-free check shows a late strength of 0.19 or more in the pool, it may be proposed as a new spec next round, not added to this one.
- **Missed sound − silence (shelved round 26 #4):** late direction on LRclick + AAN3 about 0.5 (round 26); early, the AAN4-implied size is 0.22 A against 0.118: direction 0.10, WITHIN-0.5 0.22. Not re-cut.
- **Unheard-and-right vs unheard-and-wrong (round 24 #1 in the Wiens data):** BELOW-0.5 has power 0.96 at 0 but 0.53 at the 0.17 A that residual hearing predicts; it is also the stated question of the AAN3 paper, so likely published.
- **LRclick: on heard-but-wrong trials, does the lateralised part follow the click or the answer?** Published lateralisation 0.7 µV with SE 0.14 on about 340 trials; on 22 trials the SE is 0.55: z 1.3.
- **Staircase audit of the visual negativity (detection vs identification 2023 + digits 2026, 101 subjects):** 21.9 GB together, over the guide. Round 23 #2 found no staircase part in ds006171 and a 1-step opacity gap predicts the same here: one outcome likely.
- **Loudspeakers 2024:** 20.29 GB, over the guide; the authors found no overall negativity; roving staircase.
- **Probe response and local heard rate (round 26 #3):** no added data exists that would lift it; stays shelved.
- **Splits of the negativity by history, speed, session half, or prestimulus alpha:** 1.5–2 SE or dense prior art, as in round 26.
- **ds006171, Cohen, ds001810, Sergent:** nothing reaches 4.4 kill-test SEs that has not been run. Sergent's 18 subjects need 6.4.
- **Turku hallucination data:** availability and licence not found in the summaries; not checked further.

## Do first (top pick, #1)

1. **Read before anything else (open text only, about 30 min):** Eklund et al. 2020 (AAN3) and Eklund et al. 2021 (LRclick), results and open result files, for (a) the published heard − unheard size, window and channels in each (the constants A), and (b) any reported wave for heard-but-wrong trials or for false reports. If (b) exists for either study, that study is not blind: report it as a description and go to the other.
2. **Strength check, label-free, before any download:** LRclick's no-click single-trial SD in the authors' pipeline against its published A. Recompute the weighted SEs of #1 and #2 with the real figure (AAN3 assumed equal to LRclick). **If #1's family-wise power at 1.3 × is under 0.6, stop: do not download.** If only #2 falls under, drop #2 and go on with #1.
3. **Coordinator rulings needed first:** the AAN3 EEG download, the weighted mean, and #2's governance point (list below).
4. Fetch the AAN3 EEG zip and its EEG scripts into a new empty folder under `datasets/local/`, hash against figshare, prepare with the authors' pipeline, label-blind (stimulus codes only). Repeat the strength check on AAN3.
5. Write both kill tests in one loader (pseudo-labels at real counts; the DRIFT and GATED worlds; 1,000 studies each). Check every gate, and the false-call rate of the weighted interval in particular.
6. If the gates pass, write both preregs and **seal #1 and #2 together** before either is run, each with its family-wise line. A study that fails a gate is dropped with no re-cut; the other is sealed alone.
7. #3 can be written at any time; it reads nothing new.

## Coordinator decisions needed

1. **AAN3 EEG download (8.71 GB, CC BY 4.0).** Under the 20 GB guide, deferred in round 26. Both sealed studies need it; neither reaches 0.6 family-wise without it (#1 on LRclick alone reaches 0.70 only with the weighted mean, at a critical value of 3.3).
2. **Weighted mean over subjects.** Rounds 23–26 used unweighted means. Here trial counts differ 10-fold between subjects (3 to 30 false reports). Weights are fixed from the logs before EEG is read. #1 passes either way (0.88 unweighted); #2 passes only weighted (0.69 against 0.57).
3. **#2 and the "no re-cut" rule.** Round 26's planner dropped false-report EEG on arithmetic, with no look. #2 adds a third dataset. Confirm it is allowed.
4. **Optional: AAN1/2 (2.64 GB, CC BY 4.0)** as a fourth dataset for #2 (power about 0.9 instead of 0.7). Its N and trial structure are unverified; a structure check on its logs would decide, as for AAN3 in round 26.
5. **The 0.186 assumption.** Every power figure rests on LRclick and AAN3 having AAN4's single-trial strength. Step 2 tests it before any cost. If it fails for both studies, round 27 has no sealed study, and that is the honest outcome.

## Coordinator rulings (2026-12-08)
1. **AAN3 EEG download: approved** (8.71 GB, CC BY 4.0), but only after Do-first step 2 passes for #1. Untrusted-download rules apply: a new empty folder, hashed against figshare, and read with `python -I`.
2. **Weighted mean: approved.** Weights must be fixed from the logs and hashed before any EEG epoch is read. The unweighted mean is reported as an interval only, never a call. The kill test must show the weighted interval's false-call rate ≤ 0.07 in every world.
3. **#2: allowed** as a retest of a sealed result on new data (the same ruling as round 26 #2). Nothing sealed on false-report EEG beyond round 23 #1 was ever looked at with labels. Round 23 #1's verdict stands unchanged whatever #2 finds, and #2 is labelled as a retest.
4. **AAN1/2: a label-free structure check of the logs only** (2.64 GB is allowed if logs can't be fetched alone). Add it to #2 only if it adds ≥ 30 usable subjects of matched design, decided before the kill test. Otherwise it is not used.
5. **Prior art and the 0.186 strength check come first** (Do-first steps 1–2). If #1 falls under 0.6 family-wise, round 27 seals nothing, and that is recorded as the outcome.
6. #3 (description only) is written last and stays outside the family.
