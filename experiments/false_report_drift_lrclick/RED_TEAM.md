Red team verdict: SURVIVES WITH CAVEATS

# Red team: round 26 #2, FALSE-REPORTS-FOLLOW-BELOW-CRITERION-SIZE

Independent check, 2026-12-08. Written without reading RESULTS.md, the research state, the site or commit messages. All analyses below are exploratory, done with my own reader on the two log zips (scratch in `/tmp/redteam_r26/`). Nothing sealed was changed.

## Summary in plain words
- The number is right. My own reader and code give C = +0.0087 [+0.0048, +0.0127], N 54, NO-NEIGHBOUR set rate, the same as `out/result.json`.
- The positive half (false reports follow the set heard rate) holds up in the pool. It survives wider exclusion around the no-sound trial, detrending, block centring, leave-one-out, dropping the 10 largest subjects, and the family-wise level.
- Caveats:
  1. **It is an AAN3 result.** LRclick alone is not above 0 in any version I ran (+0.0037 [−0.0005, +0.0079], 16 of 26 positive). The two datasets differ (Welch p 0.012).
  2. **Five subjects carry 47% of the sum.** The effect stays above 0 without them, at about half the size.
  3. **More than half is slow.** 56% of C is co-movement between blocks of 100 trials; 44% is inside blocks.
  4. Carry-over reaches two trials, one more than the sealed rule removes. It adds about 0.001 to C. It does not make the result.
- The "below" half is fragile: the margin is 0.0005, and it fails with the PLAIN set rate, at the family-wise level, and without the 4 subjects who have fewer than 3 false reports.

## 1. Seal integrity: OK (small notes)
- The five files of this folder hash to `docs/prereg/HASHES.txt:310-314` (DESIGN `d7d909f0…`, run.py `22dc04a9…`, killtest.py `2f5a7ede…`, killtest.json `a90e5e19…`, manifest `8cc94a67…`). The sixth sealed file is study #1's DATA.md (`HASHES.txt:307`, `0d4d076b…`). The `sha` block in `out/result.json` holds the same values.
- Inputs match `inputs_manifest.txt` (LRclick zip `d12f496c…`, AAN3 zip `47cf1cfd…`, evidence.py `b5c32fa3…`).
- Order by file times (local = UTC + 5:30): run.py 08:05:04, killtest.py 08:06:07, killtest.json 08:09:43, DESIGN.md 08:19:05, seal 02:49:17Z = 08:19:17, result.json 08:19:20. Kill test before seal, result after. `run.py:412-427` refuses to run unsealed or to overwrite, and reads the set-rate variant from the sealed `killtest.json` (`run.py:428`).
- Note: this folder is not a git repository here. The order rests on file times and the registry's own time stamps.
- Note: this folder's own `DATA.md` (a three-line pointer) is not sealed. Harmless. The sealed DESIGN.md still says "DESIGN DRAFT, not sealed" (`DESIGN.md:1,3`). Cosmetic.

## 2. Code correctness: OK
- Measure: `run.py:169-174`. False report = rating ≥ 2 on a no-sound trial (`run.py:144`), checked against the log's `aware` column (`run.py:119`). Centred on the subject's false-report rate and heard rate. Mean over the 80 no-sound trials.
- Set rate: `run.py:153-166`. PLAIN = the set's 18 stimulus trials. NO-NEIGHBOUR drops the trial just before and just after, only if it is a stimulus trial of the same set. A neighbour in the next set is never in the rate, so nothing leaks over a set border. My independent version matches to 4 decimals for both variants (PLAIN +0.0104 [+0.0062, +0.0146]).
- `hc` holds 0 on no-sound trials (`run.py:141`), so the other no-sound trial of the set cannot enter the heard rate.
- t-interval and calls: `run.py:184-200`. 53 df.
- No bug found that pushes C upward. A shuffle of each subject's false reports over his 80 no-sound trials gives a group mean of 0.00000 (SD 0.00098); the real value is 8.9 SD above it.

## 3. Other explanations for C > 0

### 3a. Rating carry-over beyond the excluded neighbours: CONCERN (small)
- Product of (false report − rate) × (heard − rate) by distance d from the no-sound trial:

| d | −10 | −4 | −3 | −2 | −1 | +1 | +2 | +3 | +4 | +10 | +20 | +40 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mean | .0081 | .0052 | .0114 | **.0194** | **.0294** | **.0227** | **.0133** | .0055 | .0114 | .0072 | .0040 | −.0008 |

- Trials at ±1 stand out most, and the sealed rule drops them. Trials at ±2 are still about twice the plateau (0.005 to 0.011 from ±3 to ±10). So carry-over (or a very fast state) reaches two trials, and the sealed measure keeps the second.
- Widening the exclusion inside the set: radius 0 (PLAIN) +0.0104; radius 1 (sealed) +0.0087; radius 2 +0.0078 [+0.0040, +0.0116]; radius 3 +0.0077 [+0.0039, +0.0115]; radius 4 +0.0077; radius 6 +0.0079 [+0.0038, +0.0121]. It levels off at +0.0077. About 0.001 of the sealed C is second-neighbour carry-over.
- Only trials before the no-sound trial (radius 3): +0.0064 [+0.0017, +0.0111]. Only trials after: +0.0090 [+0.0047, +0.0133]. Both directions hold, so it is not the false report causing later "heard" ratings.
- Using only the neighbouring sets (the previous and the next set, 20 to 40 trials away, own set unused): +0.0039 [+0.0011, +0.0067]. Sets two away: +0.0026 [+0.0006, +0.0045]. One-step carry-over cannot reach that far.
- The sealed CARRY world gives +0.0010 (SD of the group mean 0.0008) with NO-NEIGHBOUR. The real +0.0087 is about ten SDs above that.

### 3b. Time trends: CONCERN (changes the scale, not the sign)
- The heard rate falls over the session (slope −0.125 [−0.175, −0.075]). The false-report rate does not fall on average (slope −0.009 [−0.054, +0.036]; by block 0.183, 0.128, 0.143, 0.159, 0.152, 0.156, 0.146, 0.154). The two slopes correlate 0.37 over subjects.
- Linear trend removed from both series: +0.0077 [+0.0038, +0.0116]. Quadratic: +0.0069 [+0.0036, +0.0101]. Centred within each half: +0.0077 [+0.0039, +0.0115].
- Centred within each block of 100: **+0.0038 [+0.0016, +0.0059]**. A shuffle of false reports inside blocks gives a null mean of +0.0049, and the real value is above every one of 2,000 shuffles.
- So 0.0049 of C (56%) is co-movement between blocks and 0.0038 (44%) is inside blocks. Both parts are above 0. The sealed block-scale secondary (+0.0051 [+0.0022, +0.0080]) says the same. "Set-level criterion drift" is half a block-level or session-level drift.

### 3c. AAN3 dominates: CONCERN
- LRclick: +0.0037 [−0.0005, +0.0079], 16 of 26 positive, Wilcoxon p 0.13. AAN3: +0.0133 [+0.0070, +0.0197], 24 of 28 positive, p 1 × 10⁻⁵.
- AAN3 − LRclick = +0.0096, Welch t 2.6, p 0.012.
- LRclick is not above 0 under any variant: radius 2 +0.0031 [−0.0010, +0.0072]; detrended +0.0029 [−0.0012, +0.0070]; within block +0.0015 [−0.0011, +0.0041]; neighbouring sets +0.0009 [−0.0017, +0.0035]. Only PLAIN, with the neighbours in, touches it (+0.0045 [+0.0001, +0.0089]).
- False-report rate in a subject's low, middle and high heard-rate sets: LRclick 0.111, 0.114, 0.151; AAN3 0.096, 0.181, 0.257.
- The equal-weight mean of the two dataset means is +0.0085, so the pool is not tilted by the 28 vs 26 split. The positive half is still mostly AAN3's. The design says single datasets are description only (`DESIGN.md:125`). A reader should not take FOLLOW as shown in LRclick.

### 3d. A few subjects: CONCERN (size), OK (sign)
- The five largest subjects (four AAN3: fp20 +0.057, fp07 +0.051, fp26 +0.047, fp13 +0.034; LRclick fp02 +0.034) carry 47% of the sum.
- Dropping the largest 1, 3, 5, 10: +0.0078 [+0.0042, +0.0114]; +0.0062 [+0.0033, +0.0090]; +0.0051 [+0.0026, +0.0075]; +0.0033 [+0.0012, +0.0054]. Dropping the 3 largest and 3 smallest: +0.0072 [+0.0044, +0.0100].
- Leave one out: lowest lower bound +0.0042. 40 of 54 positive, median +0.0056, Wilcoxon p 2 × 10⁻⁵.
- C is a raw covariance, so subjects with more false reports weigh more (correlation of C with the count: 0.33). This is by design.
- AAN3 fp01 (reversed keys in study #1): C +0.0102, 23 false reports. Without it: +0.0087 [+0.0047, +0.0127]. No effect.

### 3e. Block structure and dead stretches: OK
- Dropping sets with 0 of 18 heard and re-centring: +0.0076 [+0.0039, +0.0112]. Dropping sets with ≤ 2 heard: +0.0068 [+0.0031, +0.0104]. Stretches of pressing "1" on everything do not carry the result.
- Almost every false report is a rating of 2. Only 4 of the 659 are a 3. So C is about the 1-vs-2 border only.

### 3f. What C > 0 cannot tell apart: note
- A criterion that moves from trial to trial with a memory of a few trials, a criterion that moves by set, and a slow fall in willingness to say "heard" all give C > 0. The data show all three scales (items 3a, 3b). The label's positive half does not need to choose. The label text "criterion size" refers to a set state only (`DESIGN.md:124` says so).

## 4. Robustness of the positive half: OK in the pool
- Survives: radius 2 to 6 exclusion, linear and quadratic detrending, block centring, leave-one-out, dropping the 10 largest subjects, dropping the 4 subjects with fewer than 3 false reports (+0.0095 [+0.0053, +0.0137], N 50), dropping fp01, the equal-weight dataset mean.
- At alpha 0.05/14: [+0.0027, +0.0147]. The lower bound stays above 0.
- Does not hold in LRclick alone (item 3c).

## 5. The "below" half: CONCERN (fragile)
- Margin: upper bound 0.01266 against 0.0132 (re-derived 0.01325). That is 0.0005, against an interval half-width of 0.0039.
- With the PLAIN set rate the upper bound is 0.0146: over. The NO-NEIGHBOUR choice was made by the sealed rule before the run, so this is legitimate. But the rule was meant to protect FOLLOW, and it is also what delivers BELOW.
- At 99%: upper 0.0140, over. At 0.05/13 and 0.05/14: upper 0.0147, over. BELOW stands at 95% only.
- Without the 4 subjects with fewer than 3 false reports (rival d): [+0.0053, +0.0137] against a re-derived bound of 0.0141. Still under on its own bound, over the sealed 0.0132.
- Leave one out: the highest upper bound is 0.0131. Under, by 0.0001.
- It does not depend on fp01 (bound 0.0131 without it, upper bound 0.0127).
- Against each subject's own model size the shortfall is clearer: observed minus model −0.0045 [−0.0074, −0.0017]; AAN3 −0.0058 [−0.0103, −0.0013]; LRclick −0.0032 [−0.0068, +0.0005]. Observed and model sizes correlate 0.74 over subjects. On average C is 66% of the criterion size.
- The bound is a model's size. It puts all set-rate variance above binomial into one set state and assumes equal variance. The top five model-size subjects make 33% of it.

## 6. Other points
- **Pooling:** OK as a procedure (decided label-free in study #1 before any kill test). But the two datasets disagree here (p 0.012), so the pooled mean describes neither well: LRclick is near its own null, AAN3 is at 70% of its own criterion size (0.0133 against 0.0192).
- **Kill-test fidelity:** OK. The worlds use the sealed measure, keep each subject's real trial order, and redraw subjects. The carry-over world is one-step only; the data show two steps (item 3a). The design already says carry-over can earn the joint label in 0.226 of studies at its upper limit (`DESIGN.md:105`). The real C is far above that world's mean, so the joint label here is not a carry-over product.
- **Design's own reading:** `DESIGN.md:18` says only FOLLOW alone overturns round 25 #2; the joint label does not. The sealed outcome is the joint label. So by the prereg this is not an overturn of round 25 #2.
- **Multiplicity (note only):** these are the 13th and 14th sealed calls. At 0.05/14 the interval is [+0.0027, +0.0147]: FOLLOW survives, BELOW does not (0.0147 > 0.0132).
- **Speed:** by file times everything from spec to result happened between 07:49 and 08:19. Nothing is out of order.

## What would change the verdict
- To DOES NOT SURVIVE: a coding error in the no-sound trials or the set rate (none found); or C going to 0 once the second neighbours are dropped or trends are removed (it does not: +0.0077 and +0.0038 inside blocks, both above 0).
- To plain SURVIVES: the positive half shown in LRclick as well, or in a third dataset. Now it rests on AAN3.
- The "below" half would fall with the PLAIN set rate, at 99% or the family-wise level, or with one or two more high subjects. Treat it as "about two thirds of the criterion size, upper limit unclear".
