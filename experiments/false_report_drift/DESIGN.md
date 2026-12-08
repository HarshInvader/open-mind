# Round 25 #2: when the same tone is heard more in some blocks, do false reports rise too? (DESIGN DRAFT, not sealed)

Status: draft, 2026-12-08. Fable round 25, study 2 (`experiments/rules/round25_draft.md`). Behaviour only. No no-tone answer has been paired with its block for this study; the real C has not been computed; `run.py run` has not been run. **Kill test: PASS** (all four gates; section 6). Not sealed.

## 1. Question
In AAN4 (Eklund, Gerdfeldter & Wiens 2019) the threshold tone never changes, yet the heard rate drifts between blocks. Do false reports on no-tone trials drift with it? This is the only tested question. It does not use the previous trial.

## 2. Rivals (stated first)
| Rival | C |
|---|---|
| a. Criterion drift: willingness to say "heard" moves between blocks | false reports move with the heard rate by 0.365 per unit (equal-variance detection at heard 0.44, false reports 0.077: φ(1.43) ÷ φ(0.13)). C = 0.365 × 0.029 = **0.0106** |
| b. Sensitivity drift (alertness, earphone fit) | 0: false reports stay flat |
| c. A mixture | in between: a half-and-half mixture (C 0.0053) is called FOLLOW or BELOW about 0.38 each, INCONCLUSIVE 0.25 |
| d. Rule slips: a block with wrong-rule presses moves both rates | > 0 with no criterion change |
| e. The instruction shifts both rates (published: heard 43.1% vs 46.4%, false reports 6.4% vs 9.0%) | > 0 if not removed |
| f. Press-propensity drift: "heard" is the press recoded by instruction, so a block-level drift in willingness to press (or in omissions) moves both rates in both instructions with no perceptual criterion change | > 0 |

- **Handled by the measure:** e (the heard rate is centred within instruction, so only the three blocks of one instruction are compared).
- **Tagged, not removed:** d. Tag = the share of the block's 10 clearly audible tones rated "not heard" (mean 0.024; 17% of blocks have any). Secondary C on untagged blocks (section 4).
- **Not handled:** c and f. A half-and-half mixture is called FOLLOW or BELOW about 0.38 each (synthetic check by the pre-seal review). Each label is literally true there (C > 0, or C < 0.0106), and neither identifies a pure world. Rival f is not separable from criterion drift here. The rival-d tag sees omissions only in press-if-heard blocks: in press-if-not-heard blocks an omission on an audible tone scores "heard", so the tag means different things by instruction (share 0.016 vs 0.033).

## 3. Data
- AAN4 behaviour logs, figshare 10.17045/sthlmuni.8281406, CC BY 4.0. Provenance and hashes: `experiments/aan4_miss_rt/DATA.md` (same zip, already on disk; nothing new was downloaded). 53 logs; subject 50 is left out, as by the authors and as in study 1, so **52 subjects**.
- Six blocks of 100 trials, three per instruction, alternating. Each block: 80 threshold tones, 10 clearly audible, 10 no-tone (checked in every block).
- All trials are used. The spec names no trial drop.
- Label-free facts (`run.py check`, `out/check.log`):
  - heard rate 0.431 / 0.464; false reports 240 in 3,120 no-tone trials (0.064 / 0.090); 7 subjects have none; median 3 per subject (max 15). The spec's 247 is for 53 logs.
  - Heard-rate drift = mean over subjects of Σ over blocks of (centred heard rate)²: **0.0406**. Binomial share 0.0110. **Above binomial: 0.0296**, the spec's 0.029.

## 4. Measure (per subject)
1. **C (the only tested measure)** = Σ over the six blocks of (false-report rate in the block, out of 10) × (heard rate on the block's 80 threshold tones, centred within instruction).
2. Group: unweighted mean over the 52 subjects, two-sided 95% t-interval. A subject with no false reports has C = 0 and stays in.
3. Secondary, interval only, never a call: **C on clean blocks** (rival d): blocks with no audible tone rated "not heard"; heard rate re-centred over an instruction's clean blocks; an instruction needs ≥ 2.

## 5. Calls (bound 0.0106, fixed in the spec)
- **FALSE-REPORTS-FOLLOW:** lower bound > 0.
- **BELOW-CRITERION-SIZE:** upper bound < 0.0106. Says only that the co-movement is smaller than pure criterion drift predicts.
- **INCONCLUSIVE:** otherwise, and if both hold. Also below 40 subjects (cannot happen here).
- So FOLLOW is called only when the interval is above 0 and reaches 0.0106; an interval wholly inside (0, 0.0106) is INCONCLUSIVE.
- **No-effect world:** it earns BELOW-CRITERION-SIZE, which is true there.

## 6. Kill test (label-free, `killtest.py`; 1,000 studies per world; one process)
- **What is read:** per block, the heard rate on threshold tones and the rival-d tag; per instruction, the total of false reports over its 30 no-tone trials. The loader never counts no-tone answers by block outside `run`.
- **Leak check:** the null deals the totals at random, so its mean C is 0 whatever the real C is. The real arrangement is never formed, so the null does not reveal the real Ĉ.
- Worlds:
  - **NULL** (spec): real heard rates; each subject's false reports dealt at random over the 30 no-tone trials of their instruction. Truth 0.
  - **CRITERION** (spec): all answers synthetic. Equal-variance detection with one criterion per block, shift ~ N(0, σ). Heard ~ Binomial(80), false reports ~ Binomial(10), with expected rates at each subject's real totals per instruction. One σ for all, solved by arithmetic so that the expected drift equals the real 0.0406: **σ = 0.245 z units** (criterion part 0.0300, binomial 0.0106).
  - **SENS** (reported, gates nothing): the CRITERION world's heard answers, flat false reports. Truth 0.
- **Gates (the spec's four) and their arithmetic, printed by `run.py check` before the full run:**

| Gate | Arithmetic | Expected |
|---|---|---|
| G1. NULL called BELOW ≥ 0.80 | exact null SE 0.00221 (hypergeometric; spec 0.0028), half-width 0.00445. Needs Ĉ < 0.0106 − 0.00445 = 0.00615; z 2.78 | **0.97** (≥ 0.90: allowed) |
| G2. CRITERION called FOLLOW ≥ 0.80 | expected C **0.0103** (per-subject slopes average 0.344, not 0.365). Needs Ĉ > half-width. At the null SE: 0.996. At 1.15 × (more Poisson spread): 0.979 | **0.98–1.00** |
| G3. NULL called FOLLOW ≤ 0.07 | 0.025 by construction | 0.025 |
| G4. CRITERION called BELOW ≤ 0.07 | truth sits just under the bound (0.0103 vs 0.0106) | 0.03 |

**Correction (pre-seal review):** this arithmetic, and the copy printed by `run.py check`, ignores the both-hold rule (section 5). With it, at the null SE: G2 about 0.970, G3 about 0.003, G4 about 0.004. G1 (0.97) and G2 (0.97) still meet the 0.90 rule. `run.py` is left unchanged so the kill-test record stands.

**Result (1,000 studies, run once, 2026-12-08; `out/killtest.json`, `out/killtest.log`):**

| World | FOLLOW | BELOW | INCONCLUSIVE | mean C | SD of C | half-width |
|---|---|---|---|---|---|---|
| NULL | 0.004 | 0.977 | 0.019 | −0.0001 | 0.0022 | 0.0044 |
| CRITERION | 0.940 | 0.010 | 0.050 | +0.0104 | 0.0028 | 0.0056 |
| SENS (reported) | 0.006 | 0.973 | 0.021 | +0.0001 | 0.0023 | 0.0045 |

| Gate | Measured | |
|---|---|---|
| G1. NULL BELOW ≥ 0.80 | 0.977 | PASS |
| G2. CRITERION FOLLOW ≥ 0.80 | 0.940 | PASS |
| G3. NULL FOLLOW ≤ 0.07 | 0.004 | PASS |
| G4. CRITERION BELOW ≤ 0.07 | 0.010 | PASS |

Kill test: **PASS**. 52 subjects in every study. Under 1 s.
- G2 came in below its arithmetic (0.940 vs 0.98): the criterion world's SE is 0.0028, 1.26 × the null's, not 1.15 ×.
- G3 is 0.004, not 0.025. The t-interval is not cautious: under the null, lo > 0 occurs in 0.022 of studies. But most of those intervals also sit below 0.0106, so the both-hold rule makes them INCONCLUSIVE.
- The criterion world's mean C (0.0104) is just under the bound, so a pure-criterion truth is called FOLLOW, almost never BELOW.
- **Before the run:** a 20-study smoke run (`out/killtest_smoke.json`) checked that the code ran. Worlds, gates, measure and seed were written before it and were not changed after. Nothing was changed after the full run.

## 7. Judgement calls (the spec left these open)
1. **"Drift 0.029"** (the spec's "2.7 × binomial" is excess ÷ binomial; the total ratio is 3.70) is read as the heard-rate drift above binomial (measured 0.0296). The criterion world matches the total drift 0.0406, which puts 0.0300 on the criterion.
2. **Null shuffle:** single no-tone answers are dealt across the 30 trials of an instruction, not whole blocks swapped.
3. **Criterion world:** rates per subject and instruction; binomial draws, so totals vary around the real ones; a subject with no false reports gets none; σ is one value in z units.
4. **No trial drop** (study 1 dropped each block's first 10; the spec for study 2 does not).
5. **Rival d:** handled as a secondary interval on clean blocks, since the spec says "tag" only.
6. **Bound left at 0.0106** although this world's own expected C is 0.0103.
7. **SENS** was added as a reported world.
8. No own DATA.md: the seal list names `experiments/aan4_miss_rt/DATA.md`.

## 8. What we will not claim
- FOLLOW is not proof of criterion drift alone: rule slips (d) fit it, and a mixture fits it. FOLLOW cannot separate willingness to say "heard" from willingness to press (f).
- A half-and-half mixture is called FOLLOW or BELOW about 0.38 each; each label is literally true there, and neither identifies a pure world.
- BELOW is not proof that false reports are flat: it bounds C under 0.0106 and no lower.
- The bound assumes equal-variance detection. Unequal variance predicts a larger slope (about 0.46), so BELOW is the cautious call.
- Nothing about EEG, single trials or the previous trial.

## 9. Before sealing
1. **Prior art (2026-12-08, search summaries only):** criterion dynamics across blocks are known in animals, with block difficulty varied (Sumner et al. 2014, PLOS ONE, ferrets). Sustained-attention work tracks false-alarm rate fluctuations (Terashima et al. 2021, QJEP). Vigilance splits decrements into sensitivity and bias (See et al. 1995, from memory). No fixed-stimulus block-drift test in the auditory-awareness-negativity datasets was found. Novelty is not claimed.
2. Independent review (Fable, 2026-12-08): no code blocker; six wording fixes applied above. No code change, so the kill test stands.
3. Seal DESIGN.md, run.py, killtest.py, `experiments/aan4_miss_rt/DATA.md`, `out/killtest.json` and `inputs_manifest.txt` in `docs/prereg/HASHES.txt`. Then `run.py run`, once.
