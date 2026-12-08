Red team verdict: SURVIVES WITH CAVEATS

# Red team: round 26 #1, ACCURACY-FOLLOWS-BELOW-SENSITIVITY-SIZE

Independent check, 2026-12-08. Written without reading RESULTS.md, the research state, the site or commit messages. All analyses below are exploratory, done with my own reader on the two log zips (scratch in `/tmp/redteam_r26/`). Nothing sealed was changed.

## Summary in plain words
- The number is right. My own reader and my own code give ρ⁺ = +0.0321 [+0.0230, +0.0412], N 54, the same as `out/result.json`.
- The positive half (accuracy follows the heard rate) holds up. It survives per-stimulus centring, detrending, each dataset alone, dropping fp01, leave-one-out and dropping the 10 largest subjects. 49 of 54 subjects are positive.
- Three caveats on what it means:
  1. **It does not show a sensitivity drift.** A world with pure criterion drift and no change in sensitivity, where the listener answers well only on trials he rates "heard", gives ρ⁺ = +0.028 and earns this same label in every study. The kill test has no such world. About 85% of the real ρ⁺ runs through the later trial's own rating.
  2. **About half of it is a slow trend.** Heard rate and accuracy both fall over the session. Inside a block of 100 trials ρ⁺ is about half as large, still above 0.
  3. **The same-stimulus vs other-stimulus gap in `result.json` (0.054 vs 0.013) is mostly a centring artefact**, not a one-ear or one-pitch state. With per-stimulus centring it is 0.042 vs 0.026, both above 0.
- The "below" half is weaker than the positive half. It comes from AAN3 only (LRclick sits exactly on its own model size), it fails at the family-wise level, and it fails if the d′ floor is 1.0 instead of 0.3.

## 1. Seal integrity: OK (two small notes)
- All six sealed files hash to the lines in `docs/prereg/HASHES.txt:304-309` (DESIGN `044b5029…`, run.py `f01937af…`, killtest.py `28dd4a39…`, DATA.md `0d4d076b…`, killtest.json `d2d623eb…`, manifest `8cc94a67…`). The `sha` block inside `out/result.json` holds the same six values.
- Inputs match `inputs_manifest.txt`: LRclick zip `d12f496c…`, AAN3 zip `47cf1cfd…`, evidence.py `b5c32fa3…`.
- Order by file times (local = UTC + 5:30): pool check 08:00:42, run.py 08:05:04, killtest.json 08:09:33, DESIGN.md 08:19:05, seal 02:49:17Z = 08:19:17, result.json 08:19:20. Kill test before seal, result after seal. `run.py:488-499` refuses to run unsealed or to overwrite.
- Note: this folder is not a git repository here, so the order rests on file times and on the registry's own time stamps. I could not check it against anything outside.
- Note: the sealed DESIGN.md still says "DESIGN DRAFT, not sealed" (`DESIGN.md:1,3`). Cosmetic.

## 2. Code correctness: OK
- Measure as specified: `run.py:161-171`. Centred on the subject's totals, cumulative sum gives all pairs i < j with the rating first, divided by 40 × 153, then by √(p(1−p)a(1−a)). My independent version matches to 4 decimals.
- Heard = rating ≥ 2, checked against the log's `aware` column (`run.py:122`, `126`). `correct` is the log's own column. No-sound trials are dropped by stimulus code (`run.py:144`); sets are 40 consecutive runs of 20 trials with 9 + 9 + 2 checked in every log (`run.py:117-119`).
- t-interval: `run.py:196-203`, 53 df, unweighted over subjects. Calls: `run.py:206-212`.
- AAN3 key mapping read from the task script: 900 Hz = "down", 1400 Hz = "up" (script text, `corr = ['down']*9 + ['up']*9`). `correct` is as logged.
- No bug found that pushes ρ⁺ upward. Centring on totals gives a small negative bias (my trial-pair shuffle: −0.0006), which is conservative for FOLLOWS.
- CONCERN (secondary only): the same/other split centres on the totals pooled over both stimuli (`run.py:184-190`). A static difference between the two stimuli then adds to same-stimulus pairs and takes from other-stimulus pairs. See item 3b. It does not touch the tested ρ⁺ (pooled effect −0.001, DESIGN rival h).

## 3. Other explanations for ρ⁺ > 0

### 3a. Slow time trends: CONCERN (shrinks it by half, does not remove it)
- Both fall over the session. Heard rate by block: 0.563, 0.524, 0.517, 0.480, 0.461, 0.462, 0.453, 0.452. Accuracy by block: 0.719, 0.723, 0.712, 0.693, 0.695, 0.687, 0.697, 0.686.
- Per-subject slopes over the session: heard −0.125 [−0.175, −0.075], correct −0.041 [−0.072, −0.010]. The two slopes correlate 0.65 over subjects.
- ρ⁺ after removing trends (per stimulus, heard and correct both; bias-corrected with a shuffle of trial pairs inside the unit):

| Centring | ρ⁺ | LRclick | AAN3 |
|---|---|---|---|
| per stimulus, no detrend | +0.0340 [+0.0252, +0.0429] | +0.0241 | +0.0433 |
| linear trend removed | +0.0271 [+0.0203, +0.0339] | +0.0204 | +0.0333 |
| quadratic trend removed | +0.0243 [+0.0182, +0.0304] | +0.0201 | +0.0282 |
| each half of the session | +0.0278 [+0.0203, +0.0353] | +0.0211 | +0.0340 |
| each block of 100 | +0.0165 [+0.0118, +0.0213] | +0.0159 [+0.0100, +0.0217] | +0.0172 [+0.0095, +0.0248] |

- So about half of ρ⁺ is co-movement between blocks (time on task, fatigue, breaks), and half is inside blocks. Every row is above 0 in the pool and in each dataset. Fatigue is a kind of sensitivity drift, so this does not contradict the label. It does mean "stretch" covers the whole session, not only short swings.
- Inside a block the two datasets are the same size (0.016 and 0.017). The extra ρ⁺ in AAN3 is all slow trend.

### 3b. Stimulus-specific effects: OK (the gap is mostly an artefact)
- Sealed secondary: same-stimulus 0.054, other-stimulus 0.013 [−0.006, +0.031].
- The two stimuli differ statically inside a subject: mean absolute difference 0.11 in heard rate and 0.16 in accuracy. With pooled centring that alone makes same-stimulus pairs positive and other-stimulus pairs negative.
- With per-stimulus centring: pooled +0.0334 [+0.0245, +0.0423]; same +0.0416 [+0.0305, +0.0526]; other +0.0261 [+0.0158, +0.0364]. LRclick: same 0.033, other 0.015 [+0.002, +0.028]. AAN3: same 0.049, other 0.037.
- So hearing one stimulus more goes with later accuracy on the **other** stimulus too. The state is mostly shared. A smaller stimulus-specific part remains (0.042 vs 0.026). Inside blocks the gap is gone (same 0.0145, other 0.0122).
- Key bias cannot make the pooled ρ⁺: a drift toward one key raises accuracy on one stimulus and lowers it on the other by the same amount. The other-stimulus pairs are positive, which is the opposite of what a bias shift gives.

### 3c. The identification answer tied to the rating on the same trial: CONCERN (the main one)
- The design removes same-trial dependence by using pairs of different trials (rival d). That removes the direct tie only. An indirect path stays: more "heard" on trial i goes with more "heard" on trial j, and on trial j "heard" goes with "correct" (accuracy 0.861 when heard, 0.546 when not).
- In the sealed CRIT world this path is cancelled exactly, because the answer comes from evidence that does not depend on the criterion. That is an assumption of the model, not a fact about listeners.
- I built one more world with the sealed `synth` code: pure criterion drift, no sensitivity drift, and accuracy equal to the subject's own accuracy-when-heard on heard trials and accuracy-when-unheard on unheard trials (a listener who guesses when he decides he heard nothing). 300 studies each:

| World | ρ⁺ | part not through trial j's own rating | label |
|---|---|---|---|
| CRIT (sealed) | −0.0005 | −0.0244 | BELOW |
| HALF (sealed) | +0.0281 | −0.0011 | joint 0.91 |
| SENS (sealed) | +0.0452 | +0.0141 | FOLLOWS 1.00 |
| criterion drift, rating-gated answers (mine) | +0.0277 | 0.0000 | **joint 1.00** |
| same, plus hysteresis 0.3 z (mine) | +0.0450 | −0.0001 | FOLLOWS 1.00 |

- Real data: the part not through trial j's own rating is **+0.0049 [−0.0006, +0.0103]** (LRclick +0.0052, AAN3 +0.0045). That is 15% of ρ⁺. It sits between the gated world (0) and SENS (+0.014), close to a 60–70% sensitivity mix (about +0.003) and far from CRIT (−0.024).
- Split by trial j's rating: accuracy among heard trials does not follow the earlier heard rate (−0.0001 [−0.0015, +0.0013]); accuracy among unheard trials follows a little (+0.0026 [+0.0005, +0.0047]). The second number is the only direct sign of a real sensitivity part. It would not survive any correction.
- Reading: ρ⁺ > 0 is true. But "the drift in awareness reports is at least partly a drift in what the listener can do with the sound" (`DESIGN.md:21`) holds only under the equal-evidence model. A criterion drift with rating-gated answers fits the data about as well. Gate G5/G6 (CRIT called FOLLOWS ≤ 0.07) does not cover that world.

### 3d. Hysteresis and direction: OK, with a note
- ρ⁻ (answer before rating) is +0.0335, the same as ρ⁺ (+0.0321). A shared state gives this symmetry; one-way carry-over would not.
- The pair products fall with lag inside a set (per-stimulus centring, ρ units): lag 1 +0.069, lag 2 +0.048, lag 3 +0.034, lag 6 +0.033, lag 10 +0.022, lag 15 +0.010. There is a short-range part on top of the slow part. In the gated world hysteresis adds to ρ⁺ (table above), so rival e is removed only under the sealed model.

### 3e. Reversed-key subject (AAN3 fp01): OK
- fp01: accuracy 0.242, ρ⁺ −0.039. Without fp01: +0.0335 [+0.0246, +0.0423]. With fp01's answers flipped: +0.0336 [+0.0249, +0.0423]. Keeping it as logged works against FOLLOWS.

### 3f. Lapses: OK for the label, CONCERN for the size
- 16 subjects have at least one set with 0 of 18 heard (88 sets, up to 14 in one subject).
- Dropping those sets and re-centring: +0.0270 [+0.0204, +0.0337]. Dropping sets with ≤ 2 heard: +0.0217 [+0.0162, +0.0272]. Still above 0. This cut selects on the heard rate, so it must shrink ρ⁺; it shows only that the effect is not carried by dead stretches alone.

### 3g. Centring artefacts: OK
- A shuffle of (heard, correct) trial pairs inside each subject and stimulus gives a group mean of −0.0006 (SD 0.0016). The real +0.033 is not a centring product.

## 4. Robustness of the positive half: OK
- Each dataset alone: LRclick +0.0223 [+0.0131, +0.0316]; AAN3 +0.0412 [+0.0261, +0.0563].
- Leave one subject out: the lowest lower bound is +0.0218.
- Drop the 3, 5, 10 largest subjects: +0.0276 [+0.0197, +0.0354]; +0.0248 [+0.0177, +0.0319]; +0.0197 [+0.0135, +0.0259].
- 49 of 54 positive; median +0.0250; Wilcoxon p 1 × 10⁻⁸.
- At alpha 0.05/14: [+0.0183, +0.0460]. The positive half survives the family-wise level. LRclick alone also does: [+0.0079, +0.0368].

## 5. The "below" half: CONCERN
- Margin: upper bound 0.0412 against 0.0449. 99% interval upper 0.0443 (under). At 0.05/13 and 0.05/14 the upper bound is 0.0458 and 0.0460 (**over the bound**). So BELOW stands at 95% only.
- It does not depend on fp01. Without fp01 the bound re-derives to 0.0472 and the upper bound is 0.0423. With fp01 recoded the design gives 0.0478 against 0.0423.
- It depends on the model. With the d′ floor at 1.0 the bound is 0.0384 (`DESIGN.md:65`), under the observed upper bound 0.0412: BELOW would fail. At floor 0.5 (0.0440) it holds.
- It is an AAN3 result only. Observed minus each subject's own model size: pool −0.0128 [−0.0239, −0.0016]; **LRclick +0.0001 [−0.0075, +0.0076]**; AAN3 −0.0247 [−0.0446, −0.0048]. LRclick's ρ⁺ (0.0223) equals its pure-sensitivity size (0.0223). The design says BELOW is not a per-dataset statement (`DESIGN.md:129`); the numbers show how much that matters.
- Per-subject observed and model sizes correlate 0.66. Subjects with more drift in the heard rate have more ρ⁺, as both the sensitivity world and the gated world predict.
- AAN3's model size is large because AAN3 has a large slow trend in heard rate (item 3a). The model puts all set-rate variance above binomial into one set state. If part of AAN3's slow fall in "heard" is criterion (see study #2, where AAN3 false reports follow strongly), the shortfall in AAN3 is what a mix gives.

## 6. Other points
- **Pooling:** OK. The criteria are in the spec (`round26_draft.md:82`), the check is label-free (`run.py:403-429`, `out/pool_check.log` at 08:00, before the kill test). All 28 AAN3 logs pass. The datasets differ in size (AAN3 − LRclick = +0.019, Welch p 0.034), all of it slow trend. The positive half holds in each alone, so pooling does not create it.
- **Kill-test fidelity:** OK for what it claims. The worlds use the sealed measure and call code, redraw subjects, and keep real totals. Gap: no world in which the answer depends on the rating decision (item 3c). G6's arithmetic reuses the CRIT numbers for CRIT+HYST (`run.py:349`); the simulated value (0.020) is in the gate anyway.
- **Bound arithmetic:** the design itself notes the centring factor should be 17/720, not 18/720 (`DESIGN.md:62`, `run.py:310`). The effect is 0.14% and conservative.
- **Multiplicity (note only):** these are the 13th and 14th sealed calls. At 0.05/14 the lower bound stays above 0 (+0.0183) and the upper bound (0.0460) exceeds 0.0449. FOLLOWS survives; BELOW does not.
- **Speed:** by file times the spec, download, design, kill test, seal and run all happened between 07:49 and 08:19. Nothing is out of order, but the pre-seal review was short.

## What would change the verdict
- To DOES NOT SURVIVE: a coding error in `correct` or in the set borders (none found); or ρ⁺ going to 0 inside blocks after trend removal (it does not: +0.0165 [+0.0118, +0.0213]).
- To plain SURVIVES for the sensitivity reading: a test that separates a sensitivity drift from a criterion drift with rating-gated answers. For example, the part of ρ⁺ not through the later trial's own rating clearly above 0 in new data (here +0.0049 [−0.0006, +0.0103]), or accuracy among unheard trials following the heard rate at a preregistered size.
- The "below" half would fall with a d′ floor of 1.0, at the family-wise level, or if stated for LRclick.
