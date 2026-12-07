# Fable round 23 (draft, 2026-12-08; not committed, not sealed)

Four studies, all on data already on disk; zero download. Mix: 3 original, 1 audit. Score = value × power × chance the kill test passes ÷ hours. Prior art is from text searches of two papers on disk plus 3 web-search summaries: **unverified** until full texts are read. No seen/unseen or heard/unheard answer was paired with an EEG trial for this plan. Behaviour totals and published round 21 #1 numbers are the only labelled inputs.

## Why studies died, and what changes here

- **Gates set at the test's own error rate.** Round 22 #1 failed at 0.051 against ≤ 0.05; round 22 #2 at 0.073; round 21 #2 at 0.053–0.056. A 95% interval makes a false call in 2.5–5% of null runs by construction, so "≤ 5%" is close to a coin flip.
- **Detection gates at the design's own power.** Round 21 #2 had power 0.78 against a 0.80 gate.
- **Weak or unbuildable measures.** Ratios with a small denominator (R), latencies, and contrasts worth z ≈ 2.

Rules used for every study below:
1. Calls use a two-sided 95% t-interval over subjects (not a percentile bootstrap, which runs hot at n = 17–30).
2. **False-call gate: ≤ 0.07**, measured in the worst-case world, where the truth sits exactly on the bound. Arithmetic there gives 0.025; at 1,000 simulated studies the Monte Carlo SE is 0.005, so the margin is 9 SE.
3. **Detection gate: ≥ 0.80**, where the design arithmetic gives ≥ 0.90 at the real SE and ≥ 0.99 at the kill test's sampling-only SE.
4. Only the gates listed are run. A gate added later by a builder must come with its own null-world arithmetic, or it is not added.
5. No ratio statistics. Bounds are in the measure's own units and are fixed below from label-free anchors.

## Planner's label-free anchors (throwaway scripts in `/tmp/r23`, not in the repo)

**Sergent 2021 decoded outputs** (`datasets/local/sergent2021_decoded`, 18 subjects, CC BY 4.0; sound-level codes only for EEG; ratings counted on their own):
- No sound vs −5 dB, AUC of the window-mean decoder output: 100–250 ms 0.741 (SE 0.021); 250–350 ms 0.821; 350–600 ms 0.865 (0.014); before onset 0.514.
- Mean output by level, in no-sound SD units (no sound, −13, −11, −9, −7, −5 dB): 250–600 ms 0, 0.10, 0.20, 0.65, 1.40, 1.97; 100–250 ms 0, 0.04, 0.11, 0.26, 0.69, 1.02.
- **Behaviour totals, no-sound trials** (median 152 per subject): rated ≥ 1 on the 0–10 audibility scale, median 45 (29%); rated ≥ 3 (the authors' "heard" cut), median 11. Per subject, rated ≥ 1: 51, 49, 58, 39, 12, 12, 4, 32, 58, 21, 41, 59, 42, 70, 28, 48, 77, 79. So 17 subjects have ≥ 10, and there are about 780 such trials in total.
- Heard (≥ 3) / unheard medians at −13, −11, −9, −7 dB: 24/130, 44/108, 86/68, 138/12.
- **Null spread:** random pseudo-labels among no-sound trials at each subject's real count, block-centred, inverse-variance weighted over 17 subjects: group SE 0.042 SD units (both windows). Budget with between-subject spread: 0.055.
- Within-level random split, levels −13 to −7 dB pooled: group SE 0.025. Budget 0.030.

**ds006171** (`tg_jitter_audit/out/prep_eog`, 30 subjects, median 304 kept Gabor trials; side codes and contrast only; 37 posterior channels, EOG regressed within folds, shrinkage LDA, 5-fold):
- All-trial side AUC by window: 37–100 ms 0.497 (SE 0.013); **100–162 ms 0.587 (0.019), z 4.6; 162–225 ms 0.597 (0.013), z 7.7**; 100–225 ms 0.612 (0.017); 225–287 ms 0.529; −100–0 ms 0.510.
- Random 47/53 pseudo-seen split: group sampling SE of the difference 0.012 per window; of the window interaction 0.013. The real seen − unseen SE in round 21 #1 was 0.0176, so real SEs are budgeted at 1.5 × sampling.
- **Behaviour totals (events files only, 35 subjects):** median trial spacing 2.43 s. Answer autocorrelation: lag 1 +0.045, lag 4 +0.031, lag 8 +0.009, lag 32 −0.016. **Ln contrast differs by a median 0.089 between session halves, against a within-subject SD of 0.14.** The staircase turns slow sensitivity drift into contrast drift.
- Pair information (Σ n_seen·n_unseen/(n+1) over same-side strata): no strata 88.9; 32-trial strata 77.3; **16-trial strata (39 s) 67.0**; 8-trial strata 50.3. Seen trials have 2.9% higher contrast than unseen ones inside 16-trial strata; at the known contrast slope this is worth about 0.003 AUC.

## Ranked list

### 1. ORIGINAL, TOP PICK: when people report a sound that was not there, does the brain's late "sound" pattern appear? Power about 0.92.
- **Question:** on no-sound trials in Sergent 2021, is the late decoder output (250–600 ms) higher when audibility is rated ≥ 1 than when it is rated 0?
- **Data:** decoded outputs on disk, 17 subjects with ≥ 10 such trials. Zero download. CC BY 4.0, so it ranks below a CC0 near-tie; none exists here.
- **Rivals (stated first):**
  - (a) report-bound: the late pattern goes with the report of hearing, with or without a sound;
  - (b) stimulus-bound: the late pattern needs a sound, and reports without one have another origin;
  - (c) scale noise: ratings of 1–2 are imprecise zeros, which dilutes toward (b). So ≥ 3 vs 0 is reported as a dose check (SE about 0.08; not gated);
  - (d) slow drift in both baseline and rating: handled by block-centring (20 blocks);
  - (e) response preparation: read the methods for when the rating starts, and cut the window before it.
- **Both outcomes:** REPORT-BOUND says the late signature is not a response to the stimulus; it cannot separate experience from decision. STIMULUS-BOUND would be the surprise: the "bifurcated" late state would not be what a "heard" report rests on.
- **Measure and calls:** D = mean late output on no-sound trials rated ≥ 1 minus rated 0, block-centred, in no-sound SD units. REPORT-BOUND if the 95% lower bound > 0.08. STIMULUS-BOUND if the upper bound < 0.20. Otherwise INCONCLUSIVE. Reference size: a heard trial at the two faintest levels is worth about 0.27–0.41 (0.10/0.37 and 0.20/0.485).
- **Kill test (label-free):** pseudo-labels among no-sound trials at each subject's real count; the −5 dB minus no-sound mean wave is added, scaled, to pseudo-reported trials. Worlds D = 0, 0.08, 0.20, 0.30; 1,000 studies each.
  - Gates: STIMULUS-BOUND ≥ 0.80 at D = 0; REPORT-BOUND ≥ 0.80 at D = 0.30; REPORT-BOUND ≤ 0.07 at D = 0.08; STIMULUS-BOUND ≤ 0.07 at D = 0.20.
  - **Null-world arithmetic (kill-test SE 0.042):** D = 0: needs D̂ < 0.118, z 2.8, passes 0.997. D = 0.30: needs D̂ > 0.162, z 3.3, passes 0.999. Bound worlds: 0.025 each against 0.07. Both calls cannot fire together while the interval is wider than 0.12 (it is 0.16–0.22).
- **Power at the real SE (0.055):** truth 0.30 → 0.98; truth 0.27 → 0.93; truth 0 → 0.95. A truth of 0.10–0.18 gives INCONCLUSIVE. Chance the kill test passes: about 0.8.
- **Secondary (interval only, no call):** the same D at 100–250 ms. A positive value fits false alarms driven by noise on the sensory axis.
- **Prior art (unverified):** the paper's text never mentions false alarms; its Fig 3C splits heard and not-heard by level at 300–400 ms, and whether the no-sound level is plotted for "heard" must be read. One web hit compares speech-absent false alarms with hits, response-locked, not with correct rejections (Front. Neurosci. 2021, PMC8047478). Two near-threshold papers say false alarms were too rare to analyse.
- **Value 6.5, about 2 h. Score 6.5 × 0.92 × 0.8 ÷ 2 = 2.4.**

### 2. AUDIT: is the seen advantage at "matched contrast" a slow-state effect made by the staircase? Power about 0.95.
- **Claim audited:** at a fixed stimulus, a seen − unseen difference is trial-specific (our round 21 #1: early side code +0.127; the same logic in fixed-threshold designs generally). The flaw: the staircase lowers contrast in sensitive periods. A contrast-matched pair then takes its seen trial from a sensitive period and its unseen trial from an insensitive one, minutes apart.
- **Question:** inside 39 s strata (16 trials, same hemifield), is the 100–225 ms side code still stronger on seen than on unseen trials?
- **Data:** ds006171 (CC0), same prep and decoder as round 21 #1. This is a new estimator on a contrast that has been seen once.
- **Rivals:** (a) trial-specific: the within-stratum difference stays near 0.127; (b) slow state: it falls toward 0; (c) local contrast: worth 0.003, and signed evidence is residualised on ln contrast within side; (d) state changes faster than 39 s are not excluded, so 8-trial strata are reported.
- **Both outcomes:** TRIAL-SPECIFIC removes the cheapest deflation of every fixed-contrast result on this dataset and sets the estimator for study 3. SLOW-STATE is a warning for staircase designs, ours included.
- **Measure and calls:** D_w = stratified seen − unseen side AUC. TRIAL-SPECIFIC if the 95% lower bound > 0.042 (one third of 0.127). SLOW-STATE if the upper bound < 0.085 (two thirds).
- **Kill test (label-free):** pseudo-answers from a logistic model of contrast plus a planted slow latent state; the code is thinned by swapping the early segment across sides. Trial-specific world: thinning follows the pseudo-answer. Slow world: thinning follows the latent state only, tuned so the contrast-matched difference is 0.127. Two bound worlds (0.042, 0.085).
  - Gates: correct call ≥ 0.80 in each pure world; wrong call ≤ 0.07 in each bound world.
  - **Null-world arithmetic (kill-test SE about 0.014):** trial-specific needs D̂ > 0.069, z 4.1; slow needs D̂ < 0.058, z 4.1. Bound worlds 0.025.
- **Power at the real SE (0.018; strata keep 67/88.9 of the information):** truth 0.127 → 0.997; truth 0 → 0.997; truth 0.03 → 0.86. Chance the kill test passes: about 0.75 (the slow world is the hard part to build).
- **Prior art (unverified):** one search found fixed-threshold seen/unseen studies stressing physically identical stimuli, and none that models staircase × drift or matches neighbouring trials.
- **Value 6, about 2.5 h. Score 6 × 0.95 × 0.75 ÷ 2.5 = 1.7.** Ranked above study 3 because study 3 needs its estimator.

### 3. ORIGINAL: is a stimulus that will be seen already coded better in the first response? Power about 0.85.
- **Question:** in ds006171, does the seen − unseen difference in the side code exist at 100–162 ms, or only from 162 ms?
- **Data:** ds006171 (CC0). Both windows end before the report screen (250–350 ms). Run only if study 2 does not return SLOW-STATE; it uses study 2's stratified estimator.
- **Rivals:** (a) first-pass: the first decodable response is already stronger when seen (gain or prestimulus state decides); (b) later-only: the first response is equal and the difference starts with the 160–225 ms negativity; (c) gaze offset before onset: prestimulus HEOG toward the stimulus side, seen vs unseen, reported; (d) decoders dominated by seen trials: within-class decoders as the secondary.
- **Both outcomes:** FIRST-PASS contradicts "early stages are identical for seen and unseen" in an unmasked design. LATER-ONLY dates the divergence to the awareness-negativity window, with information as the measure.
- **Measure and calls:** D1 at 100–162 ms, D2 at 162–225 ms. FIRST-PASS if D1's lower bound > 0.03. LATER-ONLY if D1's upper bound < 0.065 and D2's lower bound > 0.03. The 37–100 ms window (all-trial AUC 0.497) is the negative control.
- **Kill test (label-free):** pseudo-seen sets; proportional world (both windows thinned on pseudo-unseen), later-only world (only the second window thinned), bound worlds D1 = 0.03 and 0.065. Gates as in study 2.
- **Power arithmetic:** the proportional world predicts D1 = 0.127 × 0.087/0.112 = 0.098 and D2 = 0.110. Real SE budget 0.020 (the first window varies more between subjects, SD 0.104).
  - FIRST-PASS needs D̂1 > 0.069: z 1.45, power 0.93. LATER-ONLY needs D̂1 < 0.026 at truth 0: z 1.3, power 0.90. A truth near 0.05 gives INCONCLUSIVE.
  - Kill-test SE 0.014: 0.99 and 0.99; bound worlds 0.025. Chance the kill test passes: about 0.75.
- **Prior art (unverified):** Salti 2015 and King 2016 give time-resolved seen/unseen decoding with masks (unread). Our Cohen P1 flag (+0.32 µV, p .03) points the same way but is weak. No hit tests location information in the first response at matched contrast without a mask.
- **Value 7, about 3 h alone, 1.5 h after study 2. Score 7 × 0.85 × 0.75 ÷ 3 = 1.5.**

### 4. ORIGINAL: at the same sound level, is the early response larger when the sound is heard? Power about 0.7.
- **Question:** in Sergent 2021, at −13 to −7 dB, is the 100–250 ms decoder output higher on heard (≥ 3) than unheard trials? This is study 3's question in hearing, and a direct test of the paper's "early activity is preconscious".
- **Data:** as study 1; 18 subjects.
- **Rivals:** (a) linked: early evidence feeds the report; (b) not linked at this resolution. Both the unimodal and the bifurcation account allow (a), so only the size is informative. That is why it ranks last.
- **Measure and calls:** D_e = within-level, block-centred heard − unheard, pooled by inverse variance. LINKED if the lower bound > 0. NOT-LINKED if the upper bound < 0.08.
- **Kill test (label-free):** within-level pseudo-labels at real counts, plants 0, 0.08, 0.12. Gates: LINKED ≤ 0.07 at 0 (arithmetic 0.025); NOT-LINKED ≥ 0.80 at 0 (kill-test SE 0.025: needs D̂ < 0.031, z 1.24, 0.89; this is the thin one); LINKED ≥ 0.80 at 0.12 (z 2.8, 0.997).
- **Power at the real SE (0.030):** truth 0.10 → 0.91; truth 0 → NOT-LINKED 0.76. The real size is not on record.
- **Prior art (unverified):** Sergent 2021 Fig 3B shows heard vs not-heard potentials at −7 dB only; read which early samples are marked.
- **Value 4, about 2 h, or 1 h after study 1. Score 4 × 0.7 × 0.8 ÷ 2 = 1.1.**

## Considered and dropped by the planner (arithmetic; label-free anchors only)

- **Prestimulus alpha phase audit on ds006171:** powered (z 3.1 at a 10% hit-rate modulation), but Melcón 2024, the dataset's own paper, already reports no phase effect.
- **Seen advantage as lower noise, not higher gain:** noise would need a 4.2-fold SD ratio to explain 0.668 vs 0.541. Only one outcome is possible.
- **Is the seen code a scaled-up unseen code (train on unseen, test on seen)?** The unseen early code is 0.541 (z 2.6), too weak to train on.
- **Does a seen location reach frontal sensors before 250 ms?** Predicted 0.028 against an SE of 0.017, z 1.6.
- **Seen/unseen decoder across hemifields:** the bilateral early signal is weak (public VAN z 2.5; round 20 #1 planted gate 0.30).
- **Study 2 with caliper-matched neighbours (≤ 8 trials, 0.01 ln contrast):** only 53 pairs per subject, power 0.87. Replaced by strata.
- **Study 1 with ≥ 3 as the primary cut:** about 240 trials in total, SE 0.08, stimulus-bound power 0.76. Kept as the dose check.
- **A ratio index (false alarm − correct rejection) / (hit − miss):** a ratio; this is how the R studies died.
- **Cohen P1 as a second first-pass test:** +0.32 µV [−0.13, 0.75], z about 1.4.
- **Confidence Database (OSF s46pr, CC0, needs download): confidence in "no" by stimulus strength.** No counts on disk, so no power arithmetic; prior art dense (Kanai 2010, Meuwese 2014, Mazor 2020; from memory).
- **ds001810:** decoder 0.53, as before.

## Do first (top pick, #1)

1. Read Sergent 2021's methods for the timing of the rating and for what Fig 3C plots at the no-sound level (text on disk: `datasets/local/r16_priorart/sergent2021.txt`; about 20 min).
2. Write the label-free kill test: pseudo-labels among no-sound trials at each subject's real count, block-centred, four planted worlds, 1,000 studies each (decoder outputs only; about 30 min, 1 process).
3. If all four gates pass, write the prereg and seal. If one fails, drop with no re-cut and go to study 2.
