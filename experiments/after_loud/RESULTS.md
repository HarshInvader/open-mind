# Is the late "sound" pattern to a threshold sound different just after a loud trial? Result (round 24 #3)

Sealed 2026-12-08T00:23:43Z (commit 6b0dff6; hashes in `docs/prereg/HASHES.txt`). Run once, `run.py run`, exit 0. Data: Sergent et al. 2021 decoded outputs (CC BY 4.0), 18 subjects. Stimulus levels only; no rating was read.

**Sealed verdict: FLAT-WITHIN-25%, with no carry-over tags.** The late (250–600 ms) decoded pattern to a threshold-level sound is about the same after a loud trial as after a quieter one. The difference is +0.013 [−0.064, +0.090], inside the ±0.19 bound (25% of the mean target response).

| | D (no-sound SD units, after loud − after other) | 95% CI |
|---|---|---|
| **target trials, 250–600 ms (primary)** | **+0.013** | [−0.064, 0.090] |
| no-sound trials, 250–600 ms (carry-over tag) | −0.056 | [−0.172, 0.060] |
| target trials, −400 to 0 ms (baseline tag; nearly blind, see DESIGN.md §5) | −0.010 | [−0.040, 0.019] |

## How to read it
- **The finding:** neither a surprise boost (rival b) nor priming (rival c) changes the late pattern by more than about a quarter of its size.
- **We do not claim that the difference is zero.**
- **Carry-over:** the no-sound tag is not set, but it would not catch carry-over under about 0.12. The shared trial order adds a fixed bias of about −0.01, which is irrelevant at this bound.
- **Report history:** after a loud trial the previous report is almost always "heard", so the stimulus and the previous report are not separated (rival g).
- **Kill test (before sealing, label-free):**
  - FLAT 0.946 at 0; LARGER 1.000 at +0.25;
  - false directional calls 0.030 and 0.022; boundary false FLAT 0.023 and 0.026.
- **Governance:** the coordinator ruled this is not a re-cut of round 21 #2 (another dataset, and a stimulus factor rather than the previous report).

## Files
- `out/result.json`
- `out/run_real.log`
- `out/killtest.json`
- `DESIGN.md`

## Family-wise context (2026-12-08)
- This is one of 10 sealed confirmatory calls run in rounds 20-24 (ledger: `docs/test_ledger.csv`, script `experiments/rules/familywise.py`).
- Re-applying the sealed rule unchanged at a Bonferroni level across that family (alpha 0.0050 per study; intervals widened to match) gives **FLAT-WITHIN-25%** — the same call.
- Detail: D_late fw interval [-0.105, 0.131].
