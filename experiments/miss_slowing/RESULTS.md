# Does an unseen face slow the "no" answer? Result (round 21 #4)

Sealed 2026-12-07T21:09:33Z (commit bc4c7da; hashes in `docs/prereg/HASHES.txt`). Run once at 2026-12-08T00:02Z, after the Cohen data hold ended, `run.py run`, exit 0. Behaviour only.

**Sealed verdict (Cohen, primary): FASTER.**
- At the face–mask SOAs that a subject almost never reports seeing (17 and 33 ms, "not seen" rate ≥ 0.9), the "no" answer to a face + mask is slightly **faster** than the "no" answer to the mask alone, timed from mask onset.
- M = −0.90% [−1.55, −0.24], one-sided p .006 (N 39; one subject has no primary level).

## Result
| | estimate (% log RT) | 95% CI | call |
|---|---|---|---|
| **Cohen M, primary (SOA 17 + 33, local baseline)** | **−0.90** | [−1.55, −0.24] | **FASTER** |
| Cohen M without local baseline | −0.98 | [−1.58, −0.34] | FASTER |
| Cohen pooled M (all SOAs, not lapse-protected) | −0.29 | [−1.24, 0.62] | BOUND (tag) |
| Cohen M timed from face onset (secondary) | +3.78 | [3.21, 4.33] | SLOWING |
| ds006171 (descriptive, no primary level) | pooled +2.05 | [0.39, 3.62] | no call |
| Sergent 2021 (descriptive, 7 of 18 have a primary level) | M −7.25; pooled −7.58 | [−11.02, −4.31] (pooled) | no call |

## How to read it
- **What FASTER fits:** rival (f), the head start. The unseen face acts as an early warning, so the mask-timed decision finishes sooner.
  - It gives **no support for the all-or-none account (a)**: an unseen face did leave a trace in behaviour.
  - But the size of that trace cannot be read as evidence strength. The face + mask display differs physically from mask alone (rival g), and timing from the mask pushes M down (rival e).
- **The face-onset secondary is mostly arithmetic:** timing from the face adds the SOA (17–33 ms) to every miss. So its SLOWING is expected under every rival and is not evidence of slowing (rival e).
- **The descriptive datasets point in opposite directions:** ds006171 slows, while Sergent speeds up strongly. Both have delayed, unspeeded reports (rival d), and neither can make a call. They are not read.
- **We do not claim:**
  - graded experience;
  - decision evidence from the unseen face;
  - a dose–response relation;
  - anything about EEG.
- **Kill test (before sealing, label-free, v3):** false SLOWING ≤ 0.035 in every null world, including short lapses. Detection was 1.00 at a planted 3%.
- **Cohen data:** only derived per-subject summaries are published, never trial-level values. The data carry no stated licence.

## Files
- `out/result.json`
- `out/run_real.log`
- `out/killtest.json`
- `DESIGN.md`

## Family-wise context (2026-12-08)
- This is one of 10 sealed confirmatory calls run in rounds 20-24 (ledger: `docs/test_ledger.csv`, script `experiments/rules/familywise.py`).
- Re-applying the sealed rule unchanged at a Bonferroni level across that family (alpha 0.0050 per study; intervals widened to match) gives **INCONCLUSIVE**, not FASTER.
- Detail: one-sided p_neg 0.0057 vs 0.0050.
- The sealed verdict stands as sealed. Read it as tentative: it does not survive correction for the number of tests run in these rounds.
