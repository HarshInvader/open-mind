# Is the seen advantage at "matched contrast" a slow-state effect made by the staircase? Result (round 23 #2, audit)

Sealed 2026-12-07T23:24:36Z (commit a413fdf; hashes in `docs/prereg/HASHES.txt`). Run once, `run.py run`, exit 0. Data: ds006171 (Melcón et al. 2024, no-cue task, CC0). Not blind: round 21 #1's seen/unseen results were already public.

**Sealed verdict: TRIAL-SPECIFIC.**
- **The worry:** the staircase moves contrast with slow drifts in sensitivity, so contrast-matched seen and unseen trials could come from different states.
- **The finding:** round 21 #1's early (100–250 ms) seen advantage in Gabor-side decoding survives when seen and unseen trials are compared only within the same 16-trial (about 39 s) same-side stratum.

## Result (29 eligible subjects)
| | seen − unseen side AUC | 95% CI |
|---|---|---|
| **within 16-trial strata, D_w (primary)** | **+0.119** | [0.084, 0.155] |
| within 8-trial strata | +0.121 | [0.081, 0.162] |
| within 32-trial strata | +0.111 | [0.077, 0.144] |
| contrast-matched pairs (round 21 #1's estimator, same scores) | +0.131 | [0.096, 0.166] |
| **gap: matched − within-stratum (slow-state component)** | **+0.011** | [−0.012, 0.035] |

- **Exclusions:** 6 subjects (5 with fewer than 100 kept Gabor trials, 1 below the pair-information floor).
- **D_all** (no strata) is +0.107. It is not comparable with D_w (DESIGN.md §8).

## How to read it
- **Main point:** the seen advantage does not shrink inside 39 s windows, and the slow-state gap is near 0. The fixed-contrast result is not made by slow state drifts that the staircase turned into contrast differences.
- **We do not claim:**
  - that no state is involved: states changing faster than 39 s give the same result;
  - that awareness causes the stronger code: a stronger first response could cause the report.
- **Kill test (before sealing, label-free):**
  - TRIAL-SPECIFIC detection 0.980; SLOW-STATE detection 0.987 (a stress-test world).
  - Boundary false calls 0.023 and 0.016.
- **Pre-seal review:** it made SLOW-STATE's wording honest and added the gap secondary. That did not matter here, since the call is TRIAL-SPECIFIC.

## Next
Round 23 #3 (is a stimulus that will be seen coded better already at 100–162 ms?) was conditional on this audit not returning slow-state. It may proceed, using D_w as its estimator.

## Files
- `out/result.json`
- `out/run_real.log`
- `out/killtest.json`
- `DESIGN.md`

## Timing note (2026-12-08, from the round 23 #3 pre-seal review)
The 64 Hz resampling in `tg_jitter_audit/prep_tg.py` leaves data about 6.8 ms later than their time labels. Window names here are nominal: true sample centres are about 7 ms later. No call changes.

## Family-wise context (2026-12-08)
- This is one of 10 sealed confirmatory calls run in rounds 20-24 (ledger: `docs/test_ledger.csv`, script `experiments/rules/familywise.py`).
- Re-applying the sealed rule unchanged at a Bonferroni level across that family (alpha 0.0050 per study; intervals widened to match) gives **TRIAL-SPECIFIC** — the same call.
- Detail: D_w fw interval [0.067, 0.172].
