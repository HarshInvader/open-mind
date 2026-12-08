# Fable round 25 (draft, 2026-12-08; not committed, not sealed)

Four studies. Mix: 3 original, 1 audit. Three use a new open dataset, Eklund, Gerdfeldter & Wiens 2019 ("AAN4"); one uses a sister dataset from the same lab. Score = value × power × chance the kill test passes ÷ hours. Prior art is from 5 web-search summaries, one open-access full text (PMC6747040, read by keyword) and memory: **unverified** unless marked "read". No aware/unaware answer was paired with an EEG trial for this plan, and no EEG was downloaded. Labelled inputs are behaviour totals (ratings counted on their own), response times pooled over trial types, and published group numbers.

## Why this round leaves the disk

- **Nothing on disk is both strong and unused.** The arithmetic for each on-disk candidate is in the dropped list. The Sergent decoded outputs and ds006171 have been cut along every powered contrast; Cohen's no-report block is tied to item 4's known outcome.
- **The new data.** Stockholm University figshare holds six open EEG datasets from one lab (Wiens), all tone or Gabor detection at a fixed, individually set threshold, all **CC BY 4.0** (licence read from the figshare API). Sizes are from the API.

  | Dataset (figshare DOI 10.17045/sthlmuni.…) | What | N | Size | Used below |
  |---|---|---|---|---|
  | **8281406** "AAN4", Eklund, Gerdfeldter & Wiens 2019, Front Psychol | 1,000 Hz tone at threshold; press if heard vs press if not heard, alternating by block; 480 threshold, 60 clearly audible (+10 dB), 60 no-tone trials | 53 logs (52 in the paper) | behaviour 0.5 MB; raw EEG 16.7 GB in 5 zips | #1, #2 (behaviour), #3 (EEG) |
  | **13067018** "LRclick", Eklund, Gerdfeldter & Wiens 2021, Neuropsychologia | 4 ms click at threshold from the left or right; side answer, then a 3-step awareness rating; 360 left, 360 right, 80 no-click | 28 (26 in the paper) | behaviour 0.1 MB; EEG (BIDS, downsampled) 3.8 GB | #4 |
  | 9724280 "AAN3" (2020) | two pitches at threshold, 3-step rating, 720 + 80 catch | 28 | 7.5 GB | not ranked |
  | 7165300 (2019), 5418967 (visual, 2018), 21354195 (2023), 25610217 (2024) | first AAN study; Gabor; detection vs identification; lateralisation retest | – | 1.2 / 9.8 / 6.4 / 19.8 GB | not ranked |

  - **All need download.** The planner fetched only the two behaviour zips and one scripts zip (0.7 MB in total) into `/tmp/r25`; they are untrusted and are not in the repo.
  - **Why AAN4:** the intensity is fixed for the whole session (one level per subject, checked in the logs), so every heard/unheard difference is at one physical stimulus; there are no-tone trials; the response is speeded; and pressing is crossed with the answer.
- **Cohen (OSF 6d5av).** No Cohen study is ranked. Study #1 follows a published Cohen result (round 21 #4) on other data. Derived statistics only; trial data are never redistributed.

Rules used for every study (rounds 23–24, unchanged):
1. Calls use a two-sided 95% t-interval over subjects.
2. False-call gate ≤ 0.07, measured where the truth sits on the bound (arithmetic 0.025).
3. Detection gate ≥ 0.80 only where arithmetic gives ≥ 0.90 at the kill-test SE.
4. Only the listed gates are run. No ratios. Bounds are in the measure's own units, fixed here.
5. Each call label states only what the interval shows. Each study says what its no-effect world earns.

## Planner's label-free anchors (throwaway scripts in `/tmp/r25/scripts`, not in the repo)

**AAN4 behaviour logs** (53 subjects, 600 trials each, 6 blocks: 3 "press if heard", 3 "press if not heard").

- **Design facts (read, PMC6747040):** fixation cross for 500 ms; the tone starts when the cross goes off; 2,400 ms to respond. No-tone trials have the same cross. 64 channels at 1,024 Hz, nose reference.
- **Presses per subject, median (min–max):** "not heard" presses on threshold tones 135 (20–229); "not heard" presses on no-tone trials 28 (17–30); "heard" presses on threshold tones 100; "heard" presses on no-tone trials 2 (0–7).
- **Response time, pooled over trial types** ("press if not heard" blocks): median 0.695 s; within-block SD of log time 0.29 (0.18–0.57).
- **Null spread for study #1** (trial-type labels shuffled within block on the real times, 400 studies): group mean difference has SD 0.91% and mean +0.05%; median half-width of the t-interval 1.95%; a directional call in 0.0375 (both sides together). An interval inside ±3% occurred in only 0.73, inside ±2.5% in 0.41, so the bound has to be ±4%.
- **Awareness totals (ratings alone):** share of threshold tones rated heard, per subject: median 0.44 (0.12–0.87). False reports on no-tone trials: 247 in total, median 3 per subject, 7 subjects with none.
- **Awareness drifts over the session, at a fixed tone:**
  - variance of the per-block heard rate ÷ binomial variance: median 2.7; above 2 in 66% of subjects, above 4 in 34%;
  - lag-1 autocorrelation of the answer: mean 0.15 (ds006171, with a staircase: 0.045);
  - sum of squared block deviations of the heard rate (centred within instruction): mean 0.041 per subject, of which binomial noise explains 0.012. So about 0.029 is real drift.
- **Null spread for study #2** (no-tone answers shuffled across blocks within instruction, 1,000 studies): the group mean of C (defined in study #2) has SD 0.0028; median half-width 0.0055; a directional call in 0.044.
- **Strata for study #3:** runs of 16 consecutive threshold trials (about 1 minute) keep 0.89 of the heard-vs-unheard information (median; 0.63–0.94). Runs of 8 keep 0.80.
- **Published numbers used as anchors (Table 2 of the paper, read):** heard − unheard at 160–260 ms over 15 central electrodes: −1.45 µV (SD 1.65) on press trials and −1.62 µV (SD 1.88) on no-press trials; their difference has SD 2.52, so the two are uncorrelated across subjects (covariance about −0.05). Pooled: **−1.53 µV, SE 0.173** (√(1.65² + 1.88²) ÷ 2 ÷ √52). With about 90 heard and 112 unheard trials per cell, the implied single-trial SD is about 11.7 µV. Late positivity (350–550 ms): +0.83 and +1.00 µV.
- **Not computed:** response time by trial type or by answer; false reports by block; any EEG.

**LRclick behaviour log** (headers and the authors' analysis script only): columns `cond` (left, right, catch), `obj_key` (side answered), `sub_key` (1 not heard, 2 weakly, 3 clearly), `correct`. 807 lines per subject. No totals were computed.

## Ranked list

### 1. ORIGINAL, TOP PICK: does a tone that was not heard change how fast people say "not heard"? Power about 0.75.
- **Question:** in the "press if not heard" blocks of AAN4, is the press slower (or faster) after a threshold tone that was missed than after no tone at all?
- **Why now:** round 21 #4 found that an unseen masked face made the "no" answer 0.9% **faster** (Cohen). The reading was left open: the mask gives a head start, the two displays differ, and time was counted from the mask. AAN4 has no mask, one timing cue shared by tone and no-tone trials (the cross going off), and a speeded press. It is the clean test.
- **Data:** AAN4 behaviour logs, 0.5 MB, CC BY 4.0, **needs download**. 53 subjects. Behaviour only.
- **Rivals (stated first):**
  - (a) all-or-none: a missed tone leaves nothing; the two times are equal;
  - (b) graded evidence near the criterion: missed tones sit closer to the criterion than silence does, so the press is slower. The size is not on record: the heard-vs-unheard gap in the paper is 73 ms (about 10%);
  - (c) the missed tone alerts: faster, as in Cohen, but here with no mask to explain it;
  - (d) slow state: missed tones cluster in inattentive stretches where every press is slow. Handled by block terms and, as a secondary, by comparing each no-tone trial with the threshold trials in its own set of 10;
  - (e) fast guesses and lapses: a kill-test world, as in round 21 #4 v3;
  - (f) rule slips after the instruction switches: the first 10 trials of each block are dropped.
- **Both outcomes:** SLOWER gives a missed tone a graded trace in the decision. FASTER repeats the Cohen result where the head-start and mask-timing rivals cannot apply. EQUAL-WITHIN-4 bounds any trace at 40% of the heard-vs-unheard gap.
- **Measure and calls:** M = mean log time (missed tone) − mean log time (no tone, "not heard"), in %, with block terms; unweighted mean over subjects.
  - SLOWER if the 95% lower bound > 0. FASTER if the upper bound < 0.
  - EQUAL-WITHIN-4 if the interval lies inside ±4%.
  - INCONCLUSIVE otherwise.
  - **No-effect world:** it earns EQUAL-WITHIN-4, which says only that |M| is under 4%. That is true there.
- **Kill test (label-free):** trial-type labels shuffled within block on the real times; plants 0, ±4% and a lapse world; 1,000 studies each.
  - Gates: EQUAL ≥ 0.80 at 0; SLOWER ≥ 0.80 at +4; each direction ≤ 0.07 at 0 and in the lapse world; EQUAL ≤ 0.07 at ±4.
  - **Null-world arithmetic (kill-test SE 0.91, half-width 1.95):** EQUAL at 0 needs |M̂| < 2.05, z 2.25, passes 0.976. SLOWER at +4 needs M̂ > 1.95, z 2.25, passes 0.988. Each direction at 0: about 0.019 (measured 0.0375 for both). Bound worlds 0.025.
- **Power at the real SE** (the null spread was measured on the real times, so the budget is only 1.1 ×: SE 1.0, half-width 2.15): truth 0 → 0.94; truth ±4 → 0.97; truth ±2 → a directional call in about 0.5. Chance the kill test passes: about 0.9.
- **Secondary (interval only):** the same M in the other Wiens logs that have no-tone trials and a timed answer (AAN3, LRclick: about 0.1 MB each; whether their answers are speeded is unverified).
- **Prior art (unverified):** the paper's text reports only heard vs unheard times (681 vs 754 ms; read). The authors' R script computes a mean time for no-tone trials per subject, but no comparison was found in the text; the supplement was not opened. Older work on response time by hit, miss and correct rejection exists (Waszak, Cardoso-Leite & Gorea 2007; from memory).
- **Value 5.5, about 1.5 h (round 21 #4's code is reused). Score 5.5 × 0.75 × 0.9 ÷ 1.5 = 2.5.**

### 2. ORIGINAL, behaviour only: when the same tone is heard more in some blocks, do reports of a tone that was not there rise too? Power about 0.6.
- **Question:** in AAN4 the tone never changes, yet the heard rate drifts between blocks (2.7 × binomial). Do false reports on no-tone trials drift with it?
- **Why now:** every fixed-stimulus contrast in this project (rounds 21–24) and the whole awareness-negativity literature compare "heard" with "unheard" at one stimulus. Whether the variation is willingness to say yes or real sensitivity decides how those contrasts are read. Round 23 #1 and round 24 #4 ask about false reports on single trials; this asks about slow state. It does not use the previous trial.
- **Data:** AAN4 logs, as study 1. 53 subjects, 247 false reports, 60 no-tone trials each.
- **Rivals (stated first):**
  - (a) criterion drift: false reports move with the heard rate, by 0.365 per unit of heard rate (equal-variance signal detection at this dataset's rates: heard 0.44, false reports 0.077; φ(1.43) ÷ φ(0.13));
  - (b) sensitivity drift (alertness, earphone fit): false reports stay flat;
  - (c) a mixture: in between, likely INCONCLUSIVE;
  - (d) rule slips: a block with wrong-rule presses moves both rates. Tag: the share of clearly audible tones rated "not heard" in the block (2–3% on average);
  - (e) the instruction itself shifts both rates (published: heard 43.1% vs 46.4%, false reports 6.4% vs 9.0%). Handled by centring within instruction.
- **Both outcomes:** FALSE-REPORTS-FOLLOW says part of the "heard" class at a fixed tone is made by willingness to say yes. BELOW-CRITERION-SIZE says the drift is in sensitivity, so heard-vs-unheard contrasts are not criterion contrasts at the block scale.
- **Measure and calls:** per subject, C = Σ over blocks of (false-report rate in the block) × (heard rate on threshold tones in the block, centred within instruction). Group mean, t-interval. Pure criterion drift predicts C = 0.365 × 0.029 = **0.0106**; that bound is fixed here.
  - FALSE-REPORTS-FOLLOW if the lower bound > 0.
  - BELOW-CRITERION-SIZE if the upper bound < 0.0106.
  - INCONCLUSIVE otherwise, and if both hold.
  - **No-effect world:** it earns BELOW-CRITERION-SIZE, which says only that the co-movement is smaller than pure criterion drift predicts. True there.
- **Kill test (label-free):** null: no-tone answers shuffled across blocks within instruction. Criterion world: synthetic answers at each subject's real totals, with block criterion shifts sized to give the measured real drift (0.029).
  - Gates: BELOW ≥ 0.80 at 0; FOLLOW ≥ 0.80 in the criterion world; FOLLOW ≤ 0.07 at 0; BELOW ≤ 0.07 in the criterion world.
  - **Null-world arithmetic (SE 0.0028, half-width 0.0055):** BELOW at 0 needs Ĉ < 0.0051, z 1.80, passes 0.964. FOLLOW in the criterion world needs Ĉ > 0.0055, z 1.80, passes 0.964. FOLLOW at 0: 0.022 per side (measured 0.044 for both). BELOW in the criterion world: 0.025.
- **Power at the real SE (1.15 ×, 0.0032):** pure worlds 0.90 each; a half-and-half mixture is INCONCLUSIVE. Prior that the truth is near a pure world: about 0.6. Chance the kill test passes: about 0.85 (the criterion world has more Poisson spread than the null).
- **Limits:** seven subjects have no false reports and add only zeros. Unequal-variance detection predicts a larger slope (about 0.46), so the bound is the cautious one.
- **Prior art (unverified, from memory, one search):** vigilance work splits decrements into sensitivity and bias (See et al. 1995); prestimulus alpha is tied to criterion (Iemi et al. 2017). No block-drift test in the awareness-negativity datasets was found.
- **Value 5, about 1.5 h. Score 5 × 0.6 × 0.85 ÷ 1.5 = 1.7.**

### 3. AUDIT: how much of the auditory awareness negativity sits in slow state? Power about 0.9.
- **Claim audited:** at an unchanged tone, the heard − unheard negativity at 160–260 ms marks awareness on that trial (Eklund & Wiens 2019; five datasets since). The flaw: with one fixed level for 35 minutes, the heard rate drifts (anchors above). An attentive stretch gives both more "heard" answers and a larger attention-related negativity in the same window.
- **Question:** inside 1-minute strata, is the difference as large as across the session?
- **Data:** AAN4 raw EEG, **16.7 GB, CC BY 4.0, needs download**; not small. All 52 subjects are needed: with the first 30 (9.5 GB) the main gate falls to 0.78.
- **What is foreseeable, and what is not:**
  - **Foreseeable:** most of the difference is trial-level. For block drift to make all of −1.53 µV, block-mean amplitude would have to move by about 5 µV (0.37 ÷ 0.073) in a baseline-corrected window. So this audit does not ask "trial or drift".
  - **Not foreseeable:** the share. An attention state worth 1 µV across states with heard rates 0.3 and 0.6 gives 0.30 µV (20%). Rounds 23 #2 and 24 #2 found none, but in data with a staircase or mixed levels, where the heard rate hardly drifted. Honest prior for a share under 10%: about 0.6.
- **Measure and calls:** D_all = heard − unheard with instruction terms only; D_w = the same inside 16-trial strata; G = D_all − D_w, signed so that positive is in the direction of the negativity.
  - Run only if |D_all|'s lower bound > 0.75 µV; otherwise NO-CONTRAST and no call.
  - STATE-PART if G's lower bound > 0.
  - NO-STATE-PART-ABOVE-0.30 if G's upper bound < 0.30 µV.
  - INCONCLUSIVE otherwise. D_w is reported with its interval.
  - **No-effect world** (heard = unheard): NO-CONTRAST. It earns no claim.
- **Kill test (label-free):** each subject's own answer sequence shifted by ≥ 50 trials against the EEG, with the clearly-audible-minus-no-tone wave added by pseudo-answer (trial world, G = 0) or partly by a planted slow state (G = 0.30).
  - Gates: NO-STATE-PART ≥ 0.80 at G = 0; STATE-PART ≥ 0.80 at G = 0.30; STATE-PART ≤ 0.07 at 0; NO-STATE-PART ≤ 0.07 at 0.30; precondition met ≥ 0.80 in both.
  - **Null-world arithmetic:** SE(G) = 0.173 × √(1 ÷ 0.886 − 1) = 0.062; half-width 0.125. At G = 0 needs Ĝ < 0.175, z 2.8, passes 0.997. At 0.30 needs Ĝ > 0.125, z 2.8, passes 0.997. Bound worlds 0.025. Precondition: needs |D̂_all| > 1.10, z 2.5, passes 0.994.
- **Power at the real SE (1.3 ×, 0.081):** 0.955 at G = 0 and at 0.30; a truth of 0.15 is INCONCLUSIVE. Chance the kill test passes: about 0.8 (the 11.7 µV noise figure is inferred, not measured).
- **Prior art (unverified):** none found; the papers do not mention block or time terms in the text read.
- **Value 5, about 5 h with the download and a label-blind prep. Score 5 × 0.9 × 0.8 ÷ 5 = 0.7.**

### 4. ORIGINAL: does a click that was not heard still carry its side in the EEG? Power about 0.35.
- **Question:** in LRclick, can left vs right be decoded on trials rated "not heard", and is the heard advantage there from the first decodable window?
- **Why now:** it is the hearing version of the two ds006171 findings (an unseen Gabor keeps a late side code, 0.540; the seen advantage starts in the first window). The authors report only that the heard − unheard negativity is larger over the opposite hemisphere.
- **Data:** LRclick EEG, **3.8 GB, CC BY 4.0, needs download**. 26–28 subjects, 720 lateral clicks each.
- **The anchor decides whether this study exists.** After download, decode side on all click trials from stimulus codes only. Go on only if the all-trial AUC is ≥ 0.575 and the SE for an unheard-only AUC is ≤ 0.008. Chance: about 0.4 (lateral clicks at threshold give small lateralised responses).
- **Rivals:** (a) the side code needs hearing: unheard AUC at 0.5; (b) the code is there without report; (c) "not heard" answers that were weakly heard: the side answer is above chance on unheard trials if so (the authors tabulate it; not read). Secondary: unheard trials with a wrong side answer; (d) eye movements toward the click: HEOG-only decoding as a tag.
- **Measure and calls:** unheard-only side AUC, decoders trained on all click trials in the training folds.
  - CODE-WITHOUT-REPORT if the lower bound > 0.5.
  - BELOW-0.53 if the upper bound < 0.53.
  - **No-effect world:** it earns BELOW-0.53, which says only that.
- **Kill test (label-free):** pseudo-unheard sets at real counts; side segments swapped across sides to thin the code to 0 and to 0.53.
  - Gates: BELOW ≥ 0.80 at 0.50; CODE ≥ 0.80 at 0.53; wrong calls ≤ 0.07 at the bounds.
  - **Null-world arithmetic, valid only if the anchor holds (SE 0.008, half-width 0.0165):** BELOW at 0.50 needs AUC < 0.5135, z 1.7, passes 0.955. CODE at 0.53 needs AUC > 0.5165, z 1.7, passes 0.955. At SE 0.010 both fall to 0.83, which is why the anchor is strict.
- **Power:** 0.4 that the anchor holds × about 0.85 at the real SE. Taken as 0.35.
- **Prior art (unverified):** Eklund, Gerdfeldter & Wiens 2021; a 2024 retest by the same lab (figshare 25610217). No decoding of side on unheard trials was found in one search.
- **Value 6.5, about 3.5 h (1 h if the anchor fails). Score 6.5 × 0.35 ÷ 3.5 = 0.65 before the kill test; about 0.5 after it.**

## Considered and dropped by the planner (arithmetic; label-free anchors and published numbers only)

**On disk:**
- **Sergent: do unheard sounds carry any late pattern (rated 0 with a sound vs rated 0 with none)?** An audit of the paper's "unheard equals absent". Powered (SE about 0.037), but **foreseeable from facts already public**: the −13 dB mean is 0.10, 15% of those trials are rated ≥ 3 at a heard size of 0.6–0.87, and rated 1–2 sit 0.11 above rated 0. That leaves rated-0 trials at −0.06 to −0.02. It would add a formal bound only. Offered as a swap for #3 if the 16.7 GB download is refused (about 1 h); it is in the same family as the dropped round 19 #3, on other data.
- **Sergent: does the late pattern fall within a 5-minute block?** Label-free and powered for FLAT (0.999), but no rival separates and decoder folds confound any longer trend. Value under 4.
- **Sergent: late pattern vs rating among heard trials.** Rejected in round 19 because every rival predicts the same slope; that still holds.
- **Sergent: early (100–250 ms) response after a loud trial.** Predicted 5–10% of an early response of about 0.3, against an SE of 0.04.
- **Cohen no-report block (label-free by design):** every contrast is item 4's double difference again or is tied to its known outcome. The epochs end too early for a late-positivity test.
- **Cohen, dose in round 21 #4 (17 vs 33 ms):** SE of the difference 0.66%, no predicted size.
- **ds006171:** nothing new. The cue tasks (24.7 + 27.8 GB) remain the only test of the attention rival.
- **ds001810:** closed line (decoder 0.53).

**New data, EEG:**
- **AAN4: does a missed tone leave any negativity (missed − no tone)?** Limited by 51 no-tone trials: SE 11.7 × √(1/220 + 1/47) ÷ √52 = 0.26 µV. The graded prediction is 0.46 × 1.53 = 0.70 µV, so the no-effect world earns its call in only 0.75 (needs D̂ < 0.18, z 0.68). Fails the 0.90 rule. A stimulus-evoked trace would also not separate graded awareness from residue (the round 19 #3 objection).
- **AAN4: is the heard advantage there before 160 ms?** The answer can be read off the paper's Figure 2. Not blind.
- **AAN4: "unaffected by the response requirement".** The published intervals already answer it: the difference is 0.17 [−0.53, 0.87] µV early and −0.16 [−0.68, 0.36] µV late, so "unaffected" holds only within about 35–75% of the effects. Foreseeable; no run needed.
- **AAN4: negativity vs speed of the "heard" press:** halves of 50 trials give SE 0.32 µV against a likely 0.5.
- **AAN3: naming the pitch without hearing it (round 24 #1 in a second lab).** Predicted 0.18 × 1.5 = 0.27 µV against an SE of 0.24. **Prior-art note for round 24 #1:** Eklund, Gerdfeldter & Wiens 2020 ("Is auditory awareness negativity confounded by performance?") asks a close question; it was not in round 24's list. Unverified beyond the abstract.
- **Cohen late decoder carried into AAN4:** the late positivity there is +0.9 µV on 11.7 µV noise; a transfer AUC of about 0.52 gives z 1.7–3.
- **Sergent passive session (OSF aw3t5, CC BY 4.0, needs download, 12.4 GB):** the report-free question is the paper's own result; an audit of it is foreseeable from the paper.
- **Leuven inattentional-blindness EEG (Mendeley 10.17632/5gv576648z.1, CC BY 4.0, 30 subjects, 256 channels, 3 sessions; size not read):** a fifth dataset for Hutchinson et al. 2026's "late meta-stable code without report". Awareness is known only per session and group, about 15 per group. No anchor; unverified.
- **Not small or not checked:** Doll, Dykstra & Gutschalk 2024 (heiDATA CCOAS7, CC BY 4.0, 53.8 GB); Ruuskanen et al. 2025 (OSF 9p563, pupil and EEG, licence and size not read).

**New data, behaviour:**
- **After a clearly audible tone, is the threshold tone heard more often?** Round 24 #4 in another dataset; that study is in pre-seal review.
- **Confidence in "no" for misses vs correct rejections (Confidence Database, CC0):** prior art dense (Mazor and colleagues; from memory).

## Do first (top pick, #1)

1. Read the AAN4 paper's results and supplement for any published comparison of "not heard" times on threshold vs no-tone trials (about 15 min; published text only). If one exists, the study is not blind: report it as a description and go to #2.
2. Fetch `AAN4_beh_data_and_R_scripts.zip` (0.5 MB) into `datasets/local/` and write the label-free kill test: trial-type labels shuffled within block on the real times, plants 0, ±4% and the lapse world, 1,000 studies each (about 30 min, 1 process).
3. If all gates pass, write the prereg and seal. Study #2 uses the same logs; seal it before either is run, because #1's run reads answers by trial type. If a gate fails, drop with no re-cut and go to #2.
