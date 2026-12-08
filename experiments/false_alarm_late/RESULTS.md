# When people report a sound that was not there, does the late "sound" pattern appear? Result (round 23 #1)

Sealed 2026-12-07T23:04:16Z (commit 3f4a7f0; hashes in `docs/prereg/HASHES.txt`). Run once, `run.py run`, exit 0. Data: Sergent et al. 2021 decoded outputs (CC BY 4.0), 17 eligible subjects.

**Sealed verdict: STIMULUS-BOUND, in the narrow sense fixed before the run.** On no-sound trials, the late decoder output (250–600 ms, locked to the nominal onset) is only slightly higher when audibility is rated ≥ 1 than when it is rated 0.

| | D (no-sound SD units) | 95% CI |
|---|---|---|
| **late 250–600 ms, rated ≥ 1 vs 0 (primary)** | **+0.046** | [−0.055, +0.148] |
| early 100–250 ms (secondary, no call) | +0.023 | [−0.107, +0.152] |
| dose check, rated ≥ 3 vs 0 (15 subjects, no call) | +0.158 | [−0.018, +0.334] |

For scale, a reported sound at the two faintest real levels is worth about 0.27–0.41 on the same scale.

## How to read it
- **What the call says:** D for "any report" (rated ≥ 1) is below 0.20. A true D up to about 0.10 also gives this call (DESIGN.md section 8).
- **The pre-stated reading rule is not met.** STIMULUS-BOUND is read against report-bound only if the dose-check upper bound is also < 0.27. It is 0.334. Trials rated ≥ 3 (the authors' "heard") may carry a partial late pattern, and the dose interval does not exclude a report-bound size.
- **What we do claim:** most no-sound trials that receive a low, non-zero rating do not carry the late pattern locked to the expected onset.
- **We do not claim:**
  - that false percepts have no late signature (one not locked to time 0 would be missed);
  - that ratings of 1–2 are percepts;
  - that the late pattern needs a sound.
- **Kill test (before sealing, label-free):** STIMULUS-BOUND 0.974 at D = 0; REPORT-BOUND 0.993 at D = 0.30; boundary false calls 0.021 and 0.028.

## Files
- `out/result.json`
- `out/run_real.log`
- `out/killtest.json`
- `DESIGN.md`

## Family-wise context (2026-12-08)
- This is one of 10 sealed confirmatory calls run in rounds 20-24 (ledger: `docs/test_ledger.csv`, script `experiments/rules/familywise.py`).
- Re-applying the sealed rule unchanged at a Bonferroni level across that family (alpha 0.0050 per study; intervals widened to match) gives **INCONCLUSIVE**, not STIMULUS-BOUND.
- Detail: D_late fw interval [-0.111, 0.203].
- The sealed verdict stands as sealed. Read it as tentative: it does not survive correction for the number of tests run in these rounds.
