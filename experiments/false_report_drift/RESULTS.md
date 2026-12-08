# When the same tone is heard more in some blocks, do false reports rise too? Result (round 25 #2)

Sealed 2026-12-08T01:12:43Z (commit f54d5af; hashes in `docs/prereg/HASHES.txt`). Run once at 2026-12-08T01:12:46Z, `run.py run`, exit 0. Data: AAN4 behaviour logs (Eklund, Gerdfeldter & Wiens 2019; figshare, CC BY 4.0). Behaviour only.

**Sealed verdict: BELOW-CRITERION-SIZE.** At a fixed threshold tone, the heard rate drifts between blocks (drift 0.041, about 3.7 × binomial). False reports on no-tone trials move with it by less than pure criterion drift predicts.

## Result (52 subjects)
| | C | 95% CI |
|---|---|---|
| **C (primary)** | **+0.0032** | **[−0.0027, 0.0092]** |
| C on clean blocks (rival d; interval only, 50 subjects) | +0.0019 | [−0.0032, 0.0069] |

- The bound for pure criterion drift (equal-variance detection) is 0.0106, fixed in the spec. The upper bound is 0.0092, so the call is BELOW-CRITERION-SIZE.
- Rival d tag: 2.4% of audible tones are rated "not heard"; 17% of blocks have any. The clean-block interval is the same.
- The real subject spread is larger than the kill test's null (SE 0.0030 vs 0.0022), so the interval is wider than planned.

## How to read it
- **What it says:** most of the block-to-block drift in "heard" at an unchanged tone is not matched by false reports, so it is not mostly a shift in willingness to say "heard". By this test, the drift looks more like a change in sensitivity (alertness or earphone fit) than a pure criterion shift.
- **What it does not say:**
  - that false reports are flat; the point estimate is about 30% of the criterion size, and the interval reaches 87%;
  - anything about single trials, EEG or the previous trial;
  - that heard-vs-unheard contrasts in these data are free of criterion effects at the trial scale.
- The bound assumes equal-variance detection. Unequal variance predicts a larger slope (about 0.46), which would make this call more cautious, not less.
- Rival f (press-propensity drift) would push C up, not down, so it cannot explain a small C.

## Family-wise context (2026-12-08)
- This is the 11th sealed confirmatory call in rounds 20–25 (`docs/test_ledger.csv`, `experiments/rules/familywise.py`).
- At a Bonferroni level across that family (alpha 0.0045 per study), the interval widens to [−0.0056, 0.0121]. That crosses the 0.0106 bound, so the call becomes **INCONCLUSIVE**.
- The sealed verdict stands as sealed. Read it as tentative: it does not survive correction for the number of tests run in these rounds.

## Kill test (before sealing)
NULL called BELOW 0.977; CRITERION called FOLLOW 0.940; wrong calls 0.004 and 0.010. Pre-seal review: no code blocker, six wording fixes (DESIGN.md).

## Files
- `out/result.json`
- `out/run_real.log`
- `out/killtest.json` and `.log`
- `out/check.log`
- `DESIGN.md`
