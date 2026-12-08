# Round 26 #1: when a fixed sound is heard more often, is it also identified better on later trials? (DESIGN DRAFT, not sealed)

Status: draft, 2026-12-08. Fable round 26, study 1 (`experiments/rules/round26_draft.md`, with the coordinator rulings at its end). Behaviour only. No identification answer has been paired with a rating on another trial; the real ρ⁺ has not been computed; `run.py run` has not been run. **Kill test: PASS (all seven gates)** (section 6). Not sealed. Sealed together with study #2 (`experiments/false_report_drift_lrclick/`), which reads the same logs.

## 1. Question
At one fixed physical level, does a stretch in which the sound is rated "heard" more often also give more correct identification answers (side of a click, pitch of a tone), counting only trial pairs in which the identification answer comes **later** than the rating? This is the only tested question.

## 2. Rivals (stated first)
| Rival | ρ⁺ |
|---|---|
| a. Criterion drift: reports move, accuracy does not | 0 (−0.0005 with the centring term, section 5) |
| b. Sensitivity drift (arousal, attention, fit of the earphones): both move | **0.0449** (section 5) |
| c. A mix | between; half-and-half 0.0279 |
| d. Same-trial dependence: "heard" and "correct" on one trial are tied by that trial's evidence | removed: only pairs of different trials are used |
| e. Criterion hysteresis: a rating carries into the next rating | removed by the direction of the pairs (the answer comes after the rating); a kill-test world |
| f. Lapses (random answers in a stretch that is also rated "not heard") | > 0. For this question it **is** a sensitivity drift; the label says only "accuracy follows" |
| g. Stimulus-specific state (one ear or one pitch drifts) | pairs are pooled over stimuli; the same-stimulus vs other-stimulus split is a secondary |
| h. Static difference between the two stimuli (each set is fixed at 9 + 9) | slightly negative: a stimulus-stratified null has exact pooled mean −0.0011 (LRclick −0.0005, AAN3 −0.0016); in 1,000 such nulls BELOW 0.991, joint 0.009, upper bound below 0 in 0.067 (pre-seal review). Harmless to the gates, slightly conservative for FOLLOWS |

- **Not handled:** c (a mix earns FOLLOWS, BELOW or the joint label; each is literally true there). The bound is a model's size (section 5), not a fact about the listeners.
- **Both outcomes.** ACCURACY-FOLLOWS: the drift in awareness reports at a fixed stimulus is at least partly a drift in what the listener can do with the sound. BELOW-SENSITIVITY-SIZE: reports drift while later accuracy does not keep up at the size a pure sensitivity drift gives.

## 3. Data and the pooling decision
- **LRclick** (Eklund, Gerdfeldter & Wiens 2021; figshare 10.17045/sthlmuni.13067018; CC BY 4.0): click from the left or right at a fixed threshold level per side; side answer first (arrow keys), then rating 1–3. 28 logs; subjects 5 and 10 are left out as by the authors: **26**.
- **AAN3** (the same lab 2020; figshare 10.17045/sthlmuni.9724280; CC BY 4.0; the log zip, task script and README were downloaded for this round, 166 kB): 900 Hz or 1400 Hz tone at a fixed threshold level per pitch; pitch answer first (arrow keys), then rating 1–3. 28 logs.
- Both tasks: 800 trials = 40 consecutive sets of 20 = 9 + 9 stimuli + 2 with no sound, order random inside a set; 8 blocks of 100. "Heard" = rating 2 or 3 (the logs' own `aware` column). Provenance and hashes: `DATA.md`.
- **Pooling check (label-free; `out/pool_check.log`).** The criteria are the spec's (`round26_draft.md`, saved 07:49, before the 07:52 AAN3 download); P4's extra clause here excluded nobody.
  - P1 (script): the identification answer is collected before the rating. Holds (`AAN3.py`, `experiment()`: `obj_def()` then `sub_def()`).
  - P2 (logs): one fixed level per stimulus over all 800 trials. Holds in 28 of 28.
  - P3 (script + logs): 40 consecutive sets of 20 = 9 + 9 + 2. Holds in the script and in 28 of 28 logs.
  - P4: a subject is usable if the log is complete (800 rows, valid codes), P2 and P3 hold, and the heard rate and the accuracy are strictly between 0 and 1. Usable: **28 of 28** (needs ≥ 24).
  - **Decision: POOL.** N = 26 + 28 = **54**. Made before any kill test and before any labelled analysis. The same P2–P4 checks pass in all 28 LRclick logs.
- **Is #1 blind?** The LRclick preprint (PsyArXiv bqjv6, behaviour section read 2026-12-08) reports totals only: awareness by side, the four awareness × accuracy shares, false alarms 12.1%. Nothing over time, by block or by trial order. The AAN3 paper could not be opened (403); its abstract reports no such analysis. So ρ⁺ is blind in both.
- Label-free totals (`run.py check`, `out/check.log`):

| | LRclick (26) | AAN3 (28) | all (54) |
|---|---|---|---|
| heard | 0.523 | 0.457 | 0.489 |
| correct / correct when heard | 0.725 / 0.887 | 0.680 / 0.837 | 0.701 / 0.861 |
| false-report rate (mean) | 0.125 | 0.178 | 0.153 |
| variance of the set heard rate / binomial / above | 0.0249 / 0.0129 / 0.0120 | 0.0410 / 0.0124 / 0.0286 | 0.0333 / 0.0127 / 0.0206 |
| lag-1 correlation of "heard" (neighbouring stimulus trials) | 0.132 | 0.307 | 0.223 |

  AAN3 drifts about 2.4 × as much as LRclick. One AAN3 subject (fp01) has accuracy 0.24 (0.15 when heard), probably reversed keys; kept as logged (section 7).

## 4. Measure (per subject)
1. **ρ⁺ (the only tested measure).** Within each set, over the 18 stimulus trials in time order: Σ over ordered pairs i < j of (heard_i − p̄)(correct_j − ā), divided by 153; averaged over the 40 sets; divided by √(p̄(1 − p̄)ā(1 − ā)). p̄ and ā are the subject's totals over the 720 stimulus trials. No-sound trials are not used.
2. Group: unweighted mean over the 54 subjects, two-sided 95% t-interval.
3. Secondaries, interval only, never a call: ρ⁻ (answer before rating: the hysteresis reading); ρ⁺ over same-stimulus and over other-stimulus pairs; ρ⁺ at block scale (all pairs i < j among a block's 90 stimulus trials); ρ⁺ in each dataset alone.

## 5. Calls and the bound
- **ACCURACY-FOLLOWS:** lower bound > 0.
- **BELOW-SENSITIVITY-SIZE:** upper bound < **0.0449**. Says only that ρ⁺ is smaller than a pure sensitivity drift gives under the proportional-d′ model below. An upper bound below 0 is reported under this label with the sign noted; only a static stimulus difference (rival h) predicts a small negative value.
- **ACCURACY-FOLLOWS-BELOW-SENSITIVITY-SIZE:** both hold. **INCONCLUSIVE:** neither.
- **No-effect world** (pure criterion drift): it earns BELOW-SENSITIVITY-SIZE, which is true there.

**The bound, re-derived (ruling 4; arithmetic by `run.py check`, no simulation, before any kill test).**
- World, per subject, from totals only (p heard rate, a accuracy, a_H accuracy when heard, F false-report rate, v variance of the set heard rate):
  - a set state u ~ N(0,1) shifts the heard probability: P_u = Φ(z_p √(1+σ²) + σu), which has mean p exactly;
  - σ is sized to the real set-scale drift: Var(P) = (18/17) × κ × max(v − p(1−p)/18, 0), with one κ per dataset (0.981, 0.994) so that the clipped excess keeps the real mean. σ median 0.25 (LRclick), 0.52 (AAN3); 0 in 5 subjects;
  - detection d′: d₀ = z_p − z_F (F floored at one report in 80, d₀ floored at 0.3: 3 AAN3 subjects). In the sensitivity world the state is a shift of d′, and the identification d′ moves in proportion: A_u = Φ(m × max(1 + σu/d₀, 0)), with m solved so that the mean accuracy is a (m < 0 for the below-chance subject).
- Per subject, E ρ⁺ = [G × (1 − 18/720) − p(a_H − a)/720] ÷ √(p(1−p)a(1−a)), with G = Cov over states of (P_u, A_u). The two small terms come from centring on the subject's own totals, which hold the same-trial tie (rival d): −0.0005. (Pre-seal review: the exact centring factor is (1 − 17/720), not (1 − 18/720); the exact bound is about 0.04497 against the sealed 0.0449, 0.14% low and conservative for BELOW. The code is left as is so the kill-test record stands.)
- Numbers: mean G 0.0097 (slope G ÷ Var(P) = 0.44, Var(P) 0.0218); mean of G ÷ √(…) = 0.0466; × 0.975 − 0.0005 = **0.04491 → bound 0.0449**.
- **Against the spec's 0.021.** LRclick alone re-derives to **0.0223** (the spec's 0.021 was for LRclick alone; +6%: the 18/17 factor and a Gaussian state in place of shrunken set rates). AAN3 alone gives 0.0659, because its drift is 2.4 × larger. The pooled bound is the mean over the 54 subjects. **The bound changed from 0.021 to 0.0449 because AAN3 was pooled, not because the model changed.**
- The bound moves with the d₀ floor (checked before the floor was fixed; totals only): before centring 0.046 → 0.040 for floors 0.3 → 1.0; on the bound's own scale 0.0449 → 0.0384 (0.0440 at floor 0.5). One subject contributes an expected ρ⁺ of 0.236 under the sensitivity world.

## 6. Kill test (label-free, `killtest.py`; 1,000 studies per world; one process)
- **What is read:** the heard matrix of the stimulus trials; per subject the number of correct answers, the number correct among heard, the number of false reports. `correct` is never placed on a trial outside `run`.
- **Leak check:** ρ⁺ is linear in `correct`, and the shuffle deals each subject's count of correct answers at random over the 720 trials, so the mean over deals is exactly 0 whatever the real pairing is, and the spread depends on ratings and totals only. No circular shift is used. The real arrangement is never formed.
- Worlds (section 5's fit; every synthetic study redraws its 26 + 28 subjects with replacement inside each dataset, so the spread of the group mean holds the between-subject variation):
  - **SHUFFLE** (spec): real ratings, `correct` dealt at random within subject. Truth 0.
  - **CRIT** (spec): the state moves the criterion only. Same-trial tie r between the two kinds of evidence, fitted to a_H (median 0.63). Truth −0.0005.
  - **CRIT+HYST** (spec): CRIT, and each rating moves the next stimulus trial's cut by 0.3 z (the planner's size; it gives a lag-1 correlation near 0.24 on its own).
  - **SENS** (spec): the state is sensitivity. Truth 0.0449 (on the bound).
  - **HALF** (spec; reported, gates nothing): half of the state is sensitivity. Truth 0.0279.
- **Gates (the spec's) and their arithmetic, printed by `run.py check` before any simulation.** Detection gates count the label alone; false-call gates count the label alone or joint. t critical 2.006 (53 df).

| Gate | Arithmetic | Expected |
|---|---|---|
| G1. SHUFFLE called BELOW ≥ 0.80 | exact shuffle SE 0.00256, half-width 0.0051. BELOW needs ρ̂ < 0.0398: z 15.5. Minus the 0.022 that are also above 0 (joint) | **0.978** (≥ 0.90: allowed) |
| G2. CRIT called BELOW ≥ 0.80 | SE 0.00249 (sampling SD 0.0183 ÷ √54), mean −0.0005 | **0.986** |
| G3. SENS called FOLLOWS ≥ 0.80 | SE **0.00776** = √(0.0183² + 0.0540²) ÷ √54: the true ρ⁺ differs between subjects with SD 0.054. Half-width 0.0156. FOLLOWS needs ρ̂ > 0.0156: z 3.8; minus 0.022 joint | **0.978** |
| G4, G5, G6. SHUFFLE, CRIT, CRIT+HYST called FOLLOWS (alone or joint) ≤ 0.07 | 0.025 by construction (0.022, 0.014, 0.014 at the normal approximation) | 0.01–0.03 |
| G7. SENS called BELOW (alone or joint) ≤ 0.07 | truth on the bound: 0.022; with the right skew of the true ρ⁺ over subjects (1.03): **0.034** | 0.02–0.04 |

  Every ≥ 0.80 gate is ≥ 0.90 by arithmetic, so the kill test may run.
- **Power at the real SE (arithmetic).** At 1.3 × SE: BELOW in CRIT 0.984, FOLLOWS in SENS 0.978. At 1.6 ×: 0.983 and 0.946. HALF at 1.0 ×: FOLLOWS 0.17, BELOW 0.00, joint 0.83.
- **Family-wise (m = 13 to 16; t critical 3.03 to 3.10 at 53 df).** BELOW in CRIT: 1.00. FOLLOWS in SENS: 1.00 at the kill-test SE, 0.91–0.92 at 1.3 ×.

**Result (1,000 studies per world, run once, 2026-12-08; `out/killtest.json`, `out/killtest.log`; 54 subjects in every study; 4 s):**

| World | FOLLOWS | BELOW | joint | INCONCLUSIVE | mean ρ⁺ | SD of the group mean | half-width | mean ρ⁻ |
|---|---|---|---|---|---|---|---|---|
| SHUFFLE | 0.000 | 0.981 | 0.019 | 0.000 | +0.0000 | 0.0025 | 0.0051 | +0.0001 |
| CRIT | 0.000 | 0.987 | 0.013 | 0.000 | −0.0006 | 0.0024 | 0.0049 | −0.0004 |
| CRIT+HYST | 0.000 | 0.980 | 0.020 | 0.000 | −0.0006 | 0.0029 | 0.0057 | +0.0087 |
| SENS | 0.978 | 0.000 | 0.022 | 0.000 | +0.0451 | 0.0073 | 0.0157 | +0.0451 |
| HALF (reported) | 0.222 | 0.000 | 0.778 | 0.000 | +0.0281 | 0.0057 | 0.0116 | +0.0281 |

| Gate | Measured | |
|---|---|---|
| G1. SHUFFLE BELOW ≥ 0.80 | 0.981 | PASS |
| G2. CRIT BELOW ≥ 0.80 | 0.987 | PASS |
| G3. SENS FOLLOWS ≥ 0.80 | 0.978 | PASS |
| G4. SHUFFLE FOLLOWS (alone or joint) ≤ 0.07 | 0.019 | PASS |
| G5. CRIT FOLLOWS (alone or joint) ≤ 0.07 | 0.013 | PASS |
| G6. CRIT+HYST FOLLOWS (alone or joint) ≤ 0.07 | 0.020 | PASS |
| G7. SENS BELOW (alone or joint) ≤ 0.07 | 0.022 | PASS |

Kill test: **PASS**.
- Every gate came in within 0.01 of its arithmetic; the worlds' means match the arithmetic (SENS 0.0451 vs 0.0449; CRIT −0.0006 vs −0.0005).
- Hysteresis shows where the spec said: ρ⁻ rises to +0.0087, ρ⁺ stays at −0.0006. It also raises the set-rate variance (0.044 vs the real 0.033), so that world drifts more than the data.
- Every synthetic world keeps the real totals (heard 0.489, correct 0.70, set variance 0.033).
- **Before the run:** a 20-study smoke run (`out/killtest_smoke.json`) checked that the code ran, and a unit check compared the measure and the exact shuffle variance with brute force on random arrays. Bound, worlds, gates, measure and seed were written before the smoke run and were not changed after. Nothing was changed after the full run except this result block and the status line.

## 7. Judgement calls (the spec left these open)
1. **Pooled bound.** One bound for the pooled mean, re-derived over the 54 subjects (0.0449). The spec's 0.021 was LRclick alone (re-derived 0.0223).
2. **AAN3 usable subjects:** all 28. The paper's own exclusions (for its performance correction, per the abstract) could not be read and are not used. **fp01 (accuracy 0.24) is kept as logged**, not recoded and not dropped: the pooling rule was fixed before its totals were seen. In the SENS world its answers move against the state (E ρ⁺ −0.08 for that subject), which is what the measure does with reversed keys. Coordinator ruling: kept as logged. The bound carries the same subject (−0.079), so measure and bound agree and neither call is biased; keeping is the conservative direction for FOLLOWS (recoding would move the bound to 0.0478).
3. **Size of the drift:** a Gaussian set state per subject, sized to that subject's set-rate variance above binomial, clipped at 0 and rescaled per dataset (the planner shrank the real set rates instead).
4. **Floors:** F ≥ 1/80 and d₀ ≥ 0.3 (the planner's). **Hysteresis 0.3 z** (the planner's), across all stimulus trials in time order.
5. **Subjects are redrawn** in every synthetic study (the round 25 template kept them fixed), so G3 and G7 are tested with between-subject variation.
6. **Detection gates count the label alone**, false-call gates alone or joint (the spec's arithmetic reads "0.98 alone + 0.02 joint").
7. **Not built: the Sergent vowel secondary** (identification against the level-removed heard state, 18 subjects, interval only). It needs its own blind loader for another dataset; left for the coordinator.
8. The logs are read from the zips in memory; nothing is unpacked. The AAN3 task script and README were downloaded with the log (the structure check needs the script).

## 8. What we will not claim
- FOLLOWS is not proof of a sensitivity drift alone: a mix fits it, and lapses (f) fit it.
- BELOW is not proof that accuracy is flat: it bounds ρ⁺ under 0.0449 and no lower. The bound is a model's size (proportional d′, equal variance, totals only) and is dominated by AAN3's larger drift; LRclick alone would predict 0.022 (model: LRclick 0.0223, AAN3 0.0659).
- BELOW on the pool is not a per-dataset statement. Pure sensitivity drift in AAN3 only (pooled truth about 0.034) or in LRclick only (0.011) can earn BELOW or the joint label. Per-dataset intervals are reported beside the per-dataset model sizes as description, never as calls.
- A half-and-half mix mostly earns the joint label (0.83 by arithmetic).
- Nothing by side or pitch as a call, nothing about EEG, nothing about no-sound trials (study #2).

## 9. Before sealing
1. Prior art (search summaries only, unverified; from the spec): criterion vs sensitivity accounts of spontaneous detection swings (Iemi et al. 2017; Samaha et al. 2017; Wyart & Tallon-Baudry 2009; See et al. 1995). No behaviour-only test using later-trial accuracy at a fixed auditory stimulus was found. Novelty is not claimed.
2. Independent pre-seal review, including the re-derived bound (ruling 4) and judgement call 2.
3. Seal DESIGN.md, run.py, killtest.py, DATA.md, `out/killtest.json` and `inputs_manifest.txt` in `docs/prereg/HASHES.txt`, **together with study #2**, with the family-wise line (m = 13 and 14). Then `run.py run`, once.
