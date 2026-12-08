# Fable round 24 (draft, 2026-12-08; not committed, not sealed)

Four studies, all on data already on disk; zero download. Mix: 3 original, 1 audit. Score = value × power × chance the kill test passes ÷ hours. Prior art is from 4 web-search summaries, one text search of the Sergent paper on disk, and memory: **unverified** until full texts are read. No heard/unheard, seen/unseen or correct/incorrect answer was paired with an EEG trial for this plan. Labelled inputs are behaviour totals (ratings and vowel answers counted on their own) and published results of rounds 20–23.

## What this round builds on, and what it cannot build on

- **Held in round 23:** (A) in ds006171 the seen advantage is there from the first decodable window (about 120–165 ms) and survives within 39 s strata; (B) in Sergent 2021, low-rated reports of a sound that was not there lack the late pattern (D +0.046, upper bound 0.148).
- **All four studies follow (B).** They use the Sergent late decoder output, the strongest measure on disk (no sound vs −5 dB AUC 0.87), and ask what does go with the late pattern when the report does not.
- **No powered zero-download follow-up to (A) was found.** The arithmetic for each candidate is in the dropped list. The direct test of (A)'s main rival (attention happening to be at the Gabor's place) is the two cue tasks of ds006171: CC0, **needs download**, 24.7 GB and 27.8 GB. That is not small, so it is not ranked.
- **Cohen (OSF 6d5av), publishable from today.** No Cohen study is ranked: every powered Cohen contrast on disk is used or dropped (list below). Derived statistics only; trial data are never redistributed.

Rules used for every study (round 23's, unchanged):
1. Calls use a two-sided 95% t-interval over subjects.
2. False-call gate ≤ 0.07, measured where the truth sits on the bound (arithmetic 0.025).
3. Detection gate ≥ 0.80 only where arithmetic gives ≥ 0.90 at the kill-test SE.
4. Only the listed gates are run. No ratios. Bounds are in the measure's own units, fixed here.
5. Each call label states only what the interval shows. Each study says what its no-effect world earns.

## Planner's label-free anchors (throwaway scripts in `/tmp/r24`, not in the repo)

**Sergent 2021 decoded outputs** (`datasets/local/sergent2021_decoded`, 18 subjects, CC BY 4.0). Late output = mean of `diag` over 250–600 ms, in no-sound SD units. Levels: no sound, −13, −11, −9, −7, −5 dB.

- **Late output by level (level codes only):** mean 0, 0.10, 0.20, 0.65, 1.41, 1.98; within-block SD 0.93, 1.01, 1.06, 1.18, 1.21, 1.09.
- **Behaviour totals, median trials per subject** (n; rated 0; rated 1–2; rated ≥ 3):

  | Level | n | rated 0 | rated 1–2 | rated ≥ 3 |
  |---|---|---|---|---|
  | no sound | 152 | 103 | 32 | 11 |
  | −13 dB | 156 | 97 | 36 | 24 |
  | −11 dB | 156 | 74 | 30 | 44 |
  | −9 dB | 154 | 42 | 23 | 86 |
  | −7 dB | 152 | 6 | 6 | 138 |
  | −5 dB | 151 | 0 | 1 | 148 |

- **Vowel identification (behaviour only; pooled share correct, chance 0.5):**

  | Level | rated 0 | rated 1–2 | rated ≥ 3 |
  |---|---|---|---|
  | no sound (nominal vowel) | 0.48 | 0.52 | 0.48 |
  | −13 dB | 0.52 | 0.61 | 0.69 |
  | −11 dB | 0.51 | 0.64 | 0.87 |
  | −9 dB | 0.52 | 0.74 | 0.94 |

  - Below the authors' "heard" cut (rated < 3) at −13 to −9 dB: 0.555 correct (SE 0.010 over subjects), median 305 such trials per subject. Rated 0 only: 0.516 (SE 0.008).
  - So about 11% of below-cut trials are identified beyond guessing, and they make up about 20% of the correct ones (0.11 / 0.555).
  - Ratings of 1–2 on real sounds are not imprecise zeros: identification is 0.61–0.74.
- **Size of a "heard" trial** (level mean ÷ share rated ≥ 3, assuming unheard trials sit at 0): 0.63, 0.73, 1.18, 1.63 at −13 to −7 dB. Weighted over below-cut trials at −13 to −9 dB: 0.77. Weighted by heard/unheard balance at −11 to −7 dB: 1.1.
- **Null spreads** (random subsets and pseudo-labels at each subject's real counts; block and level terms; 400–500 simulated studies):
  - correct vs incorrect among below-cut trials, −13 to −9 dB: group SE 0.033;
  - rated 1–2 vs rated 0, −13 and −11 dB: 0.041;
  - heard vs unheard, −11 to −7 dB: level terms only 0.033; inside level × block cells 0.034 (0.87 of the information kept); the difference of the two 0.014;
  - previous trial loud (−7, −5 dB) vs quiet (no sound, −13 dB), targets at −11 to −7 dB (median 130 and 156 trials): 0.033; the same on no-sound trials: 0.045.
  - Real SEs are budgeted at 1.3 × sampling (round 23 #1 ran at 1.14 ×).
- **Trial order (level codes and timing columns only):** 94% of trials have their true predecessor in the same block. A no-sound trial follows −9, −7 or −5 dB in a median 81 trials and no sound, −13 or −11 dB in 63. P(level | previous level) ranges 0.11–0.21, so the order is constrained, perhaps shared across subjects.
- **Not computed:** any late output split by rating or by answer; the false-report rate by previous level; the late output by previous level.

## Ranked list

### 1. ORIGINAL, TOP PICK: when a faint vowel is rated "not heard" but named correctly, is the late pattern there? Power about 0.92.
- **Question:** in Sergent 2021, among trials rated below the heard cut (< 3) at −13 to −9 dB, is the late output (250–600 ms) higher when the vowel is identified correctly than when it is not?
- **Why now:** round 23 #1 found reports without the late pattern. This asks the converse: is there performance, below the report cut, with it?
- **Data:** decoded outputs on disk, 18 subjects, about 305 below-cut trials each. Zero download. CC BY 4.0; no CC0 near-tie exists.
- **Rivals (stated first):**
  - (a) the late pattern goes with knowing the vowel, whatever the rating: identified trials carry a heard-size pattern, D about 0.15 (0.20 × 0.77);
  - (b) identification below the cut happens without the late pattern: D about 0;
  - (c) faint hearing rated low: trials rated 1–2 drive both. Not separable from (a) by the primary. The rated-0 subset would separate them but is blind (expected D ≤ 0.05 against an SE of 0.05), and is reported as an interval only;
  - (d) vowel bias: a listener who always answers "a" is correct on every "a". Handled by vowel × level terms;
  - (e) slow drift in both: block terms;
  - (f) response preparation: the answer screen comes ≥ 2 s after onset (round 23 #1 DESIGN.md §3).
- **Both outcomes:** LINKED-BELOW-CUT means the late pattern does not stop at the authors' heard cut; the "not heard" class of the bifurcation figure contains trials with it. BELOW-FULL-SIZE means vowels are named above chance without a heard-size late pattern: identification without the signature.
- **Measure and calls:** D = correct − incorrect late output, within-subject least squares with block and vowel × level terms, weighted as in round 23 #1.
  - LINKED-BELOW-CUT if the 95% lower bound > 0.
  - BELOW-FULL-SIZE if the upper bound < 0.15.
  - INCONCLUSIVE otherwise, and if both hold.
  - **No-effect world:** it earns BELOW-FULL-SIZE, which says only that D is under 0.15. That is true there.
- **Kill test (label-free):** a random subset of each level's trials at the subject's real below-cut count; pseudo-correct labels at the real count; the −5 dB minus no-sound wave added, scaled, to pseudo-correct trials. Worlds D = 0 and 0.15; 1,000 studies each.
  - Gates: BELOW-FULL-SIZE ≥ 0.80 at 0; LINKED ≥ 0.80 at 0.15; LINKED ≤ 0.07 at 0; BELOW-FULL-SIZE ≤ 0.07 at 0.15.
  - **Null-world arithmetic (kill-test SE 0.033, t 2.11):** at 0, needs D̂ < 0.080, z 2.4, passes 0.99. At 0.15, needs D̂ > 0.070, z 2.4, passes 0.99. Bound worlds 0.025 each. If the kill-test SE came out at 0.040, the two detection gates would still give 0.95.
- **Power at the real SE (0.043):** truth 0 → 0.92; truth 0.15 → 0.92. A half-size truth (0.075) gives INCONCLUSIVE. Chance the kill test passes: about 0.8.
- **Secondaries (intervals only, no call):** the same D at 100–250 ms; rated 1–2 vs rated 0 at −13 and −11 dB (does a low rating carry the late pattern when a sound is there? SE about 0.05); the rated-0 subset.
- **Prior art (unverified):** the paper's text reports identification only as a psychometric curve; no split of EEG by identification was found in a text search. One intracranial study asks for identification of unheard sounds ("deaf hearing", PMC12020874; 40% correct, chance level not seen). In vision, unaware-correct vs unaware-incorrect ERPs exist (Lamy 2009; Salti 2015; from memory).
- **Value 6.5, about 2 h (round 23 #1's code is reused). Score 6.5 × 0.92 × 0.8 ÷ 2 = 2.4.**

### 2. AUDIT: is the late heard-vs-unheard difference at a fixed sound level made by drift over a 3-hour session? Power about 0.97.
- **Claim audited:** at a fixed level, heard and unheard trials differ in the late pattern because of what happened on that trial (Sergent 2021, Fig 3; the logic of every fixed-stimulus contrast). The flaw: sessions last 2.5–3 h. If alertness drifts, heard trials come from alert blocks and unheard trials from tired ones.
- **Question:** inside 7-minute blocks, is the heard − unheard late difference at −11 to −7 dB as large as across the session?
- **Data:** as study 1. Round 23 #2's estimator, on a second dataset and modality.
- **Rivals:** (a) trial-specific: the within-block difference D_w stays near 1.1; (b) session drift: it falls toward 0; (c) states faster than 7 min: not excluded; half-block cells (3.5 min) are reported.
- **Both outcomes:** TRIAL-SPECIFIC removes the cheapest deflation of the paper's main contrast and confirms block terms as the estimator for studies 1 and 3. SESSION-DRIFT is a warning for every long near-threshold session.
- **Measure and calls:** D_w = heard (≥ 3) − unheard late output inside level × block cells. TRIAL-SPECIFIC if the lower bound > 0.37 (one third of 1.1). SESSION-DRIFT if the upper bound < 0.73 (two thirds). The gap D_all − D_w is reported with its interval (sampling SE 0.014).
  - **No-effect world** (heard = unheard everywhere): it earns SESSION-DRIFT wrongly, so the run first requires D_all's lower bound > 0.73. If that fails the result is NO CONTRAST and neither call is made.
- **Kill test (label-free):** pseudo-ratings from level plus a planted slow latent state; the −5 dB wave added by pseudo-rating (trial world) or by latent state only (drift world, tuned so D_all is 1.1). Bound worlds 0.37 and 0.73.
  - Gates: correct call ≥ 0.80 in each pure world; wrong call ≤ 0.07 in each bound world.
  - **Null-world arithmetic (kill-test SE 0.034):** trial world needs D̂_w > 0.44, z 19; drift world needs D̂_w < 0.66, z 19. Bound worlds 0.025.
- **Power at the real SE (budget 0.08, for a large effect that varies between subjects):** truth 1.1 → above 0.99; truth 0 → above 0.99; truth 0.6 → INCONCLUSIVE. Chance the kill test passes: about 0.85.
- **Honest prior:** TRIAL-SPECIFIC is likely (about 0.9), so the value is modest; the gap's interval is the main product.
- **Order:** this run reads heard/unheard late outputs. Seal study 1 first.
- **Prior art (unverified):** not searched beyond the paper; the methods text on disk does not mention detrending or block terms.
- **Value 4, about 1.5 h. Score 4 × 0.97 × 0.85 ÷ 1.5 = 2.2.**

### 3. ORIGINAL, label-free: is the late pattern to a threshold sound larger or smaller just after a loud one? Power about 0.7.
- **Question:** at −11 to −7 dB, does the late output differ when the previous trial was loud (−7 or −5 dB) from when it was quiet (no sound or −13 dB)?
- **Data:** as study 1. Level codes and trial order only: no rating is read at any stage, so nothing is unblinded and the passive session could repeat it later.
- **Rivals:** (a) fixed signature: within ±25% (±0.19 of the 0.76 mean); (b) surprise: larger after quiet; (c) expectation or lingering ignition: larger after loud; (d) carry-over of the previous trial's own late wave: the same contrast on no-sound trials (SE 0.06) and on the −400 to 0 ms window are reported, and each sets a tag if its interval excludes 0.
- **Both outcomes:** a history effect says the "bifurcation" pattern depends on context, as the P300 does. FLAT says it behaves as a fixed marker over one-trial history.
- **Measure and calls:** D = late output after loud − after quiet, with level, block and position-in-block terms. AFTER-LOUD-LARGER if the lower bound > 0. AFTER-LOUD-SMALLER if the upper bound < 0. FLAT-WITHIN-25% if the interval lies inside ±0.19.
  - **No-effect world:** it earns FLAT-WITHIN-25%, which is what it shows.
- **Kill test (label-free):** previous-level labels permuted within block; plants 0, ±0.19, +0.25. Gates: FLAT ≥ 0.80 at 0; LARGER ≥ 0.80 at +0.25; each direction ≤ 0.07 at 0 (gated separately); FLAT ≤ 0.07 at ±0.19.
  - **Null-world arithmetic (kill-test SE 0.033):** FLAT at 0 needs |D̂| < 0.120, z 3.6, passes 0.999. LARGER at 0.25 needs D̂ > 0.070, z 5.5. Each direction at 0: 0.025. Bound worlds 0.025.
- **Power at the real SE (0.043):** truth 0 → 0.98; truth 0.19 (25%) → 0.99; truth 0.11 (15%) → 0.6. The real size is not on record; taken as 0.7. Chance the kill test passes: about 0.85.
- **Governance flag:** round 21 #2 asked a history question about the late positivity in ds006171 (previous answer, Pz) and was dropped at its kill test. This is another dataset, a stimulus factor and a decoder measure. If the coordinator counts it as the same study, strike it.
- **Prior art (unverified, from memory):** P300 sequence effects are dense (Squires 1976; Gonsalvez & Polich 2002). None found for a near-threshold "ignition" pattern.
- **Value 5, about 1.5 h. Score 5 × 0.7 × 0.85 ÷ 1.5 = 2.0.**

### 4. ORIGINAL, behaviour only: is a sound that was not there reported more often just after a loud one? Power about 0.6.
- **Question:** on no-sound trials, does the share rated ≥ 1 differ after −9, −7 or −5 dB from after no sound, −13 or −11 dB?
- **Why now:** round 23 #1 says low-rated false hearing has no late pattern. This tests one other origin: the trial before. The previous level is set by the experimenter, so the effect is causal.
- **Data:** ratings and level codes, 18 subjects, about 146 usable no-sound trials each. No EEG.
- **Rivals:** (a) carry-over: more false reports after loud; (b) contrast: fewer; (c) neither, within 8 points (base rate 29%); (d) drift within a block lined up with a shared trial order: block and position terms, and a kill-test world for it.
- **Measure and calls:** D = unweighted mean over subjects of the difference in share. MORE-AFTER-LOUD if the lower bound > 0. FEWER-AFTER-LOUD if the upper bound < 0. FLAT-WITHIN-8 if the interval lies inside ±0.08.
  - **No-effect world:** it earns FLAT-WITHIN-8 only.
- **Kill test (label-free):** pseudo-ratings drawn at each subject's real per-block totals, independent of the previous level; plants 0, ±0.08, +0.10; one world with a planted within-block drift. Gates: FLAT ≥ 0.80 at 0; MORE ≥ 0.80 at +0.10; each direction ≤ 0.07 at 0 and in the drift world; FLAT ≤ 0.07 at ±0.08.
  - **Null-world arithmetic (SE 0.017 = √(Σ p(1−p) ÷ 35.4) ÷ 18, from the per-subject totals):** FLAT at 0 needs |D̂| < 0.044, z 2.6, passes 0.99. MORE at 0.10 needs D̂ > 0.036, z 3.8. Others 0.025.
- **Power at the real SE (0.022):** truth 0 → 0.87; truth 0.08 → 0.94; truth 0.05 → 0.57. Taken as 0.6. Chance the kill test passes: about 0.85.
- **Governance flag:** round 19 rejected a one-line "previous-trial criterion" idea as underpowered, with no dataset or arithmetic on record. If that covers this, strike it.
- **Prior art (unverified):** in vision, false alarms rise with the previous trial's contrast (PMC13002333); serial dependence in detection (Murai & Whitney 2021). No auditory near-threshold hit in one search.
- **Value 5, about 1.5 h. Score 5 × 0.6 × 0.85 ÷ 1.5 = 1.7.**

## Considered and dropped by the planner (arithmetic; label-free anchors only)

**Follow-ups to (A), ds006171:**
- **Cue tasks (attention as the cause of the first-pass advantage):** CC0, needs download, 24.7 GB + 27.8 GB. Even on disk, the predicted fall of D (0.09 → 0.03) has z 2.2 against a paired SE of 0.027.
- **Steady gaze offset:** the 0.5 µV HEOG offset is about 0.03° at 5° eccentricity. Only one outcome is possible.
- **Does the location code predict the report better than generic amplitude at 120–165 ms?** Predicted 0.565 vs 0.527, gap 0.03 against an SE of 0.015.
- **Random foreperiod (800–1200 ms) as a readiness lever:** a 3-point change in seen rate maps to 0.003 AUC.
- **Fast state from the previous trial:** answer autocorrelation at lag 1 is +0.045 and the staircase biases it.
- **Decoder trained on pooled trials:** already answered by the within-class secondaries of rounds 21 #1 and 23 #3.
- **Seen advantage vs response time within seen trials:** SE 0.027 against a likely 0.03–0.05.

**Follow-ups to (B), Sergent:**
- **A false percept not locked to time 0:** `diag` uses one classifier per time point, so a pattern at another time is scored by the wrong classifier. Not testable from the files on disk.
- **Rated 1–2 vs rated 0 with a sound, as its own study:** predicted 0.14 against a real SE of 0.053, z 2.7. Kept as study 1's secondary.
- **Identification at rating 0 only:** 6% identified share; predicted D ≤ 0.05.
- **Study 3 with the no-sound contrast subtracted:** SE rises to 0.077; 25% gives z 2.5. Replaced by a tag.

**Cohen, now publishable:**
- **First-pass in masked faces (P1):** z 1.4 (dropped in round 23).
- **False alarms:** 69 in total.
- **Slow-state audit of the VAN:** the arousal control already gave retained 1.03 [0.90, 1.17].
- **All-SOA report epochs:** needs download, 1.12 GB, no stated licence; the only question they open (class amplitude across SOA) separates no rivals.
- **Early transfer inside 39 s strata:** the effect is 0.527 against an SE of 0.011–0.016.

**New datasets:** Rodríguez-San Esteban et al. 2025 (Sci Rep 15:7888; presence decoding for seen and unseen targets): no data link found, unverified.

## Do first (top pick, #1)

1. Read the Fig 3C sheet of `datasets/local/sergent2021_source/source_data.xlsx` and the paper's results for any split by identification (about 15 min; published group numbers only).
2. Write the label-free kill test: random subsets at each subject's real below-cut counts, pseudo-correct labels at real counts, block and vowel × level terms, worlds D = 0 and 0.15, 1,000 studies each (decoder outputs and totals only; about 30 min, 1 process).
3. If all four gates pass, write the prereg and seal. Seal study 2 before either is run. If a gate fails, drop with no re-cut and go to study 2.
