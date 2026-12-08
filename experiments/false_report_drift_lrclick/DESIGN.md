# Round 26 #2: do reports of a sound that was not there rise when the real sound is heard more? (DESIGN DRAFT, not sealed)

Status: draft, 2026-12-08. Fable round 26, study 2 (`experiments/rules/round26_draft.md`, with the coordinator rulings at its end). An audit of our own round 25 #2 (`experiments/false_report_drift/`, sealed) on new subjects. Behaviour only. No no-sound answer has been paired with its set or block; the real C has not been computed; `run.py run` has not been run. **Kill test: PASS (all six gates; set rate fixed as NO-NEIGHBOUR by the carry-over rule)** (section 6). Not sealed. Sealed together with study #1 (`experiments/click_drift_localise/`), which reads the same logs.

## 1. Question
Do false reports on the 2 no-sound trials of a set follow the heard rate of the 18 stimulus trials of the same set, at the size a criterion drift gives? This is the only tested question.

## 2. Rivals (stated first)
| Rival | C |
|---|---|
| a. Criterion drift: willingness to say "heard" moves between sets | **0.0132** (section 5) |
| b. Sensitivity drift | 0: false reports stay flat |
| c. A mix | between; half-and-half 0.0074 |
| d. False reports too rare to carry a drift (4 subjects with fewer than 3) | they stay in; the measure is a covariance and is near 0 for them |
| e. Rating carry-over: a rating raises the next rating, so a false report and its neighbours move together with no set state | > 0. A kill-test world decides the set rate (section 6) |

- **Not handled:** c (a mix earns FOLLOW, BELOW or the joint label; each is literally true there). Rival e is reduced by the set-rate rule, not removed (section 8).
- **Both outcomes.** Only FALSE-REPORTS-FOLLOW alone (an interval above 0 that reaches 0.0132) overturns round 25 #2 in other data. The joint label does not: upper-limit carry-over alone earns it in 0.226 of studies (0.048 at half size), and a half mix in 0.909. BELOW-CRITERION-SIZE repeats round 25 #2.

## 3. Data
- LRclick (26 subjects) and AAN3 (28 subjects), pooled: **54**. Data, exclusions and the pooling decision are those of study #1 (`experiments/click_drift_localise/DESIGN.md` section 3, `DATA.md`, `out/pool_check.log`): the label-free structure check passed in 28 of 28 AAN3 logs, before any kill test. Pointer: `DATA.md` here.
- Both tasks: 800 trials = 40 consecutive sets of 20 = 9 + 9 stimuli + 2 with no sound, order random inside a set. "Heard" = rating 2 or 3. On a no-sound trial the subject still gives an identification answer and then the rating; a false report is a rating of 2 or 3.
- Label-free totals (`run.py check`, `out/check.log`):

| | LRclick (26) | AAN3 (28) | all (54) |
|---|---|---|---|
| heard, stimulus trials | 0.523 | 0.457 | 0.489 |
| false reports (of 80 per subject) | 260, rate 0.125 | 399, rate 0.178 | 659, rate 0.153 |
| subjects with none / fewer than 3 | 0 / 3 | 0 / 1 | 0 / 4 |
| variance of the set heard rate / binomial / above | 0.0249 / 0.0129 / 0.0120 | 0.0410 / 0.0124 / 0.0286 | 0.0333 / 0.0127 / 0.0206 |
| lag-1 correlation of "heard" (neighbouring stimulus trials) | 0.132 | 0.307 | 0.223 |

## 4. Measure (per subject)
1. **C (the only tested measure)** = mean over the 80 no-sound trials of (false report − the subject's false-report rate) × (heard rate of the stimulus trials of the same set − the subject's heard rate).
2. **Set rate, two variants; the kill test's carry-over rule picks one before sealing (spec, rival e):** PLAIN = all 18 stimulus trials of the set. NO-NEIGHBOUR = without the trial just before and just after the no-sound trial, when they are stimulus trials of the same set (16 to 18 trials).
3. Group: unweighted mean over the 54 subjects, two-sided 95% t-interval.
4. Secondaries, interval only, never a call: C with the other set-rate variant; C at block scale (heard rate of the block's 90 stimulus trials); C in each dataset alone; this C and round 25's AAN4 C side by side, each divided by its own bound (a description).

## 5. Calls and the bound
- **FALSE-REPORTS-FOLLOW:** lower bound > 0.
- **BELOW-CRITERION-SIZE:** upper bound < **0.0132**. Says only that the co-movement is smaller than a pure criterion drift gives under the model below.
- **FALSE-REPORTS-FOLLOW-BELOW-CRITERION-SIZE:** both hold. **INCONCLUSIVE:** neither.
- **No-effect world** (sensitivity drift only, or no drift): it earns BELOW-CRITERION-SIZE, which is true there.

**The bound, re-derived (ruling 4; arithmetic by `run.py check`, no simulation, before any kill test).**
- World, per subject, from totals only (p heard rate, F false-report rate, v variance of the set heard rate): equal-variance detection with one criterion per set. A set state u ~ N(0,1): P_u = Φ(z_p √(1+σ²) + σu) on stimuli and F_u = Φ(z_F √(1+σ²) + σu) on no-sound trials, which have means p and F exactly. σ is sized as in study #1: Var(P) = (18/17) × κ × max(v − p(1−p)/18, 0), one κ per dataset.
- Per subject, E C = (39/40) × Cov over states of (F_u, P_u). The 39/40: the subject's own false-report rate holds the set's two no-sound trials.
- Numbers: mean Cov 0.01359 (slope Cov ÷ Var(P) = 0.62, Var(P) 0.0218; the first-order form mean[φ(z_F)/φ(z_p) × Var(P)] gives the same 0.0136); × 39/40 = **0.01325 → bound 0.0132**.
- **Against the spec's 0.0071.** LRclick alone re-derives to **0.0069** (the spec's 0.0071 was for LRclick alone; −3%). AAN3 alone gives 0.0192: more drift and more false reports. The pooled bound is the mean over the 54 subjects. **The bound changed from 0.0071 to 0.0132 because AAN3 was pooled, not because the model changed.**

## 6. Kill test (label-free, `killtest.py`; 1,000 studies per world; one process)
- **What is read:** `heard` on every stimulus trial, where the no-sound trials sit, and per subject the total number of false reports. A no-sound answer is never placed on its trial outside `run`.
- **Leak check:** C is linear in the no-sound answers, and the null deals each subject's count of false reports at random over the 80 no-sound trials, so the mean over deals is exactly 0 whatever the real pairing is, and the spread depends on stimulus ratings and totals only. No circular shift is used. The real arrangement is never formed.
- Worlds (section 5's fit; synthetic worlds keep each subject's real trial order and redraw the 26 + 28 subjects with replacement inside each dataset, so the spread of the group mean holds the between-subject variation):
  - **NULL** (spec): real ratings on stimuli; false reports dealt at random within subject. Truth 0.
  - **SENS** (spec): the state moves `heard` on stimuli; false reports flat. Truth 0.
  - **CRITERION** (spec): the state is a criterion shift. Truth 0.0132 (on the bound).
  - **HALF** (spec; reported, gates nothing): no-sound trials get half of the shift. Truth 0.0074.
  - **CARRY** (spec, rival e): no state. Each rating moves the next trial's cut by h (any trial type). h is solved per dataset so that **all** of the real lag-1 correlation of "heard" is carry-over: h = 0.174 z (LRclick), 0.417 z (AAN3). This is an upper limit: the set drift itself gives part of that correlation.
  - **CARRY_HALF** (reported, gates nothing): half of that correlation (h = 0.087, 0.207).
- **The set-rate rule (spec, rival e; fixed here before the run).** If CARRY is called FOLLOW (alone or joint) in ≤ 0.07 of studies with the PLAIN set rate, the measure is PLAIN and rival e is listed in the label text. Otherwise the measure is NO-NEIGHBOUR. Both variants are computed on the same studies in the one run. The gates are judged on the chosen variant only. CARRY and CARRY_HALF under the chosen variant are reported and go in the label text; the spec sets no gate on them after the rule.
- **Gates (the spec's) and their arithmetic, printed by `run.py check` before any simulation** (NO-NEIGHBOUR shown; PLAIN is within 0.001). Detection gates count the label alone; false-call gates count alone or joint. t critical 2.006 (53 df).

| Gate | Arithmetic | Expected |
|---|---|---|
| G1. NULL called BELOW ≥ 0.80 | exact null SE 0.00099 (PLAIN 0.00096), half-width 0.0020. BELOW needs Ĉ < 0.0112: z 11; minus the 0.022 also above 0 (joint) | **0.978** (≥ 0.90: allowed) |
| G2. SENS called BELOW ≥ 0.80 | SE 0.00099 (sampling SD 0.0072 ÷ √54) | **0.978** |
| G3. CRITERION called FOLLOW ≥ 0.80 | SE **0.00225** = √(0.0078² + 0.0146²) ÷ √54: the true C differs between subjects with SD 0.0146. Half-width 0.0045. FOLLOW needs Ĉ > 0.0045: z 3.9; minus 0.021 joint | **0.979** |
| G4, G5. NULL, SENS called FOLLOW (alone or joint) ≤ 0.07 | 0.025 by construction (0.022 at the normal approximation) | 0.02–0.03 |
| G6. CRITERION called BELOW (alone or joint) ≤ 0.07 | truth on the bound: 0.021; with the right skew of the true C over subjects (1.02): **0.033** | 0.02–0.04 |

  Every ≥ 0.80 gate is ≥ 0.90 by arithmetic, so the kill test may run.
- **Power at the real SE (arithmetic).** At 1.3 × SE (round 25 #2 came in at 1.36 ×): BELOW at 0 0.978, FOLLOW in CRITERION 0.978. At 1.6 ×: 0.978 and 0.953. HALF at 1.0 ×: FOLLOW 0.04, BELOW 0.00, joint 0.95.
- **Family-wise (m = 13 to 16; t critical 3.02 to 3.10 at 53 df).** BELOW at 0: 1.00. FOLLOW in CRITERION: 1.00 at the kill-test SE, 0.92–0.93 at 1.3 ×. Either call can survive the family-wise level here.

**Result (1,000 studies per world, run once, 2026-12-08; `out/killtest.json`, `out/killtest.log`; 54 subjects in every study; 10 s):**

**Set-rate rule:** with PLAIN, CARRY was called FOLLOW (alone or joint) in **1.000** of studies (> 0.07). **The measure is therefore NO-NEIGHBOUR**, fixed here before sealing; `run.py run` reads the variant from the sealed `out/killtest.json`.

| World (NO-NEIGHBOUR, the measure) | FOLLOW | BELOW | joint | INCONCLUSIVE | mean C | SD of the group mean | half-width |
|---|---|---|---|---|---|---|---|
| NULL | 0.000 | 0.974 | 0.026 | 0.000 | −0.0000 | 0.0010 | 0.0020 |
| SENS | 0.000 | 0.978 | 0.022 | 0.000 | −0.0000 | 0.0010 | 0.0019 |
| CRITERION | 0.954 | 0.000 | 0.046 | 0.000 | +0.0133 | 0.0021 | 0.0045 |
| HALF (reported) | 0.091 | 0.000 | 0.909 | 0.000 | +0.0074 | 0.0015 | 0.0031 |
| CARRY (rival e, upper limit) | 0.000 | 0.774 | 0.226 | 0.000 | +0.0010 | 0.0008 | 0.0015 |
| CARRY_HALF (reported) | 0.000 | 0.952 | 0.048 | 0.000 | +0.0002 | 0.0007 | 0.0013 |

| World (PLAIN, not the measure) | FOLLOW | BELOW | joint | mean C |
|---|---|---|---|---|
| NULL / SENS / CRITERION / HALF | 0.000 / 0.000 / 0.958 / 0.090 | 0.969 / 0.973 / 0.000 / 0.000 | 0.031 / 0.027 / 0.042 / 0.910 | −0.0000 / +0.0000 / +0.0133 / +0.0075 |
| CARRY / CARRY_HALF | 0.000 / 0.000 | 0.000 / 0.345 | 1.000 / 0.655 | +0.0037 / +0.0016 |

| Gate (NO-NEIGHBOUR) | Measured | |
|---|---|---|
| G1. NULL BELOW ≥ 0.80 | 0.974 | PASS |
| G2. SENS BELOW ≥ 0.80 | 0.978 | PASS |
| G3. CRITERION FOLLOW ≥ 0.80 | 0.954 | PASS |
| G4. NULL FOLLOW (alone or joint) ≤ 0.07 | 0.026 | PASS |
| G5. SENS FOLLOW (alone or joint) ≤ 0.07 | 0.022 | PASS |
| G6. CRITERION BELOW (alone or joint) ≤ 0.07 | 0.046 | PASS |

Kill test: **PASS**. (The six gates also hold with PLAIN.)
- G3 came in at 0.954 against 0.979 and G6 at 0.046 against 0.033: the true C is right-skewed over subjects, a little more than the first-order correction allowed. Both are inside their gates.
- **Rival e after the rule (not a gate; goes in the label text).** Leaving the two neighbours out cuts the carry-over world's C from 0.0037 to 0.0010, but an upper-limit carry-over still earns the joint label in **0.226** of studies (never FOLLOW alone: its interval always sits under the bound). At half that size: 0.048. So FOLLOW alone (interval reaching 0.0132) is not produced by carry-over in these worlds; the joint label can be.
- The carry-over world on its own gives a set-rate variance of 0.019 against the real 0.033, so carry-over alone does not account for the real drift; the real lag-1 correlation is partly drift, and the CARRY size is an upper limit.
- Every synthetic drift world keeps the real totals (false reports 657–661 against 659; set variance 0.033).
- **Before the run:** a 20-study smoke run (`out/killtest_smoke.json`) checked that the code ran, and a unit check compared the measure, both set rates and the exact null variance with brute force on random arrays. Bound, worlds, the set-rate rule, gates, measure and seed were written before the smoke run and were not changed after. Nothing was changed after the full run except this result block and the status line.

## 7. Judgement calls (the spec left these open)
1. **Pooled bound.** One bound for the pooled mean, re-derived over the 54 subjects (0.0132). The spec's 0.0071 was LRclick alone (re-derived 0.0069).
2. **Size of the carry-over world:** all of the real lag-1 correlation of "heard", per dataset (the spec gives no size). CARRY_HALF is reported next to it.
3. **Set-rate rule in one run:** both variants are computed on the same studies and the rule picks; the kill test is not run twice.
4. **"Two neighbours"** = the trials just before and after the no-sound trial, only when they are stimulus trials of the same set.
5. **Criterion world:** rates per subject at the real totals; a Gaussian set state sized per subject to the set-rate variance above binomial (clipped at 0, rescaled per dataset). No floor on F (no subject has none).
6. **Subjects are redrawn** in every synthetic study (the round 25 template kept them fixed), so G3 and G6 are tested with between-subject variation.
7. **Detection gates count the label alone**, false-call gates alone or joint.
8. AAN3 subject fp01 (accuracy 0.24, see study #1) is kept; accuracy plays no part here.
9. The reader is a copy of study #1's; `correct` is never indexed here.

## 8. What we will not claim
- FOLLOW is not proof of criterion drift alone: a mix fits it. In the kill test, carry-over (rival e) under the sealed NO-NEIGHBOUR rate never earns FOLLOW alone. It earns the **joint label** in 0.226 at its upper limit, so the joint label carries the carry-over caveat. This DESIGN governs where `run.py`'s reading string attaches the caveat to FOLLOW.
- BELOW is not proof that false reports are flat: it bounds C under 0.0132 and no lower. The bound is a model's size (equal-variance detection, totals only) and is dominated by AAN3; LRclick alone would predict 0.0069 (AAN3 0.0192).
- BELOW bounds a set-level criterion drift only. It does not exclude a criterion that moves trial to trial: the CARRY world, all criterion and no set state, earns BELOW in 0.774 (the rest joint). The bound also attributes all above-binomial set variance to a set state, while carry-over alone produces 0.019 of the 0.033.
- BELOW on the pool is not a per-dataset statement; per-dataset intervals are description only.
- Round 25 #2 had no joint label (both bounds holding was INCONCLUSIVE there), so the two studies' labels are not one-to-one; they are compared in units of each study's own bound.
- A half-and-half mix mostly earns the joint label.
- This is not a replication of round 25 #2's measure: that was at block scale within instruction in AAN4; this is at set scale in two other tasks.
- Nothing about EEG, identification accuracy (study #1) or the previous trial as such.

## 9. Before sealing
1. Prior art (search summaries only, unverified): as for round 25 #2 (none found on false reports following the heard rate at a fixed stimulus). Novelty is not claimed.
2. Independent pre-seal review, including the re-derived bound (ruling 4) and the carry-over size.
3. Seal DESIGN.md, run.py, killtest.py, `experiments/click_drift_localise/DATA.md`, `out/killtest.json` and `inputs_manifest.txt` in `docs/prereg/HASHES.txt`, **together with study #1**, with the family-wise line (m = 13 and 14). Then `run.py run`, once.
