# At a fixed sound level, is the late heard-vs-unheard difference made by session drift? Result (round 24 #2, audit)

Sealed 2026-12-08T00:27:37Z (commit ff19811; hashes in `docs/prereg/HASHES.txt`). Run once, `run.py run`, exit 0. Data: Sergent et al. 2021 decoded outputs (CC BY 4.0), 18 subjects. This was a confirmation, as DESIGN.md says: label-free figures had already made SESSION-DRIFT practically unreachable.

**Sealed verdict: NO-CONTRAST, by the rule as written.**
- **What the label means here:** the across-session heard − unheard difference, D_all = 0.87 [0.70, 1.04], did not have its lower bound above the 0.73 threshold the rule needs before a within-vs-between call is made.
- **What it does not mean:** that there is no heard − unheard difference. The difference is large; the label only reports that the pre-set threshold was not cleared.

| | estimate (no-sound SD units) | 95% CI |
|---|---|---|
| D_all, across the session (level terms only) | +0.870 | [0.702, 1.038] |
| **D_w, inside 5.4-min blocks (level × block terms)** | **+0.869** | [0.698, 1.041] |
| **gap D_all − D_w (between-block part)** | **+0.002** | [−0.028, 0.031] |
| D_w inside half-blocks (secondary) | +0.881 | [0.702, 1.061] |

## How to read it
- **Main point:** the heard − unheard late difference at fixed levels is the same inside blocks as across the session. The between-block (drift) component is bounded at about 0.03, under 4% of the difference. Session drift does not make the paper's contrast.
- **The planner's 1.1 reference was too high:** D_all came in at 0.87, below it, and that is why the across-session threshold (0.73) was not cleared with margin.
- **Fold offsets:** the authors' decoder scores contiguous chunks of about 2 blocks with different decoders. Fold offsets look like drift, and D_w absorbs them.
- **We do not claim:**
  - that no state is involved: states that change inside a block give the same result;
  - that the report causes the late pattern: trial-wise effective sound strength is not separated.
- **Kill test (before sealing, label-free):**
  - TRIAL 1.000; DRIFT 1.000 (a stress-test world);
  - boundary wrong calls 0.000 (calibration from the INCONCLUSIVE rates 0.025 and 0.020);
  - the null world gave NO-CONTRAST in every study.

## Files
- `out/result.json`
- `out/run_real.log`
- `out/killtest.json`
- `DESIGN.md`

## Family-wise context (2026-12-08)
- This is one of 10 sealed confirmatory calls run in rounds 20-24 (ledger: `docs/test_ledger.csv`, script `experiments/rules/familywise.py`).
- Re-applying the sealed rule unchanged at a Bonferroni level across that family (alpha 0.0050 per study; intervals widened to match) gives **NO-CONTRAST** — the same call.
- Detail: D_all fw lower bound 0.613 (needs > 0.73).
