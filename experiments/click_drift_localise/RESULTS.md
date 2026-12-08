# When a fixed sound is heard more often, is it also identified better? Result (round 26 #1)

Sealed 2026-12-08T02:49:17Z together with round 26 #2 (commit 129f9da; hashes in `docs/prereg/HASHES.txt`). Run once at 2026-12-08T02:49:20Z, `run.py run`, exit 0. Data: LRclick (Eklund, Gerdfeldter & Wiens 2021) and AAN3 behaviour logs, figshare, CC BY 4.0. Pooled by a label-free rule fixed in the spec. N 54 (26 + 28). Behaviour only.

**Sealed verdict: ACCURACY-FOLLOWS + BELOW-SENSITIVITY-SIZE.** In sets of 20 trials where a fixed sound is rated "heard" more often, the side or pitch answers on other trials of the set are also more often correct. But they track it by less than a pure sensitivity drift predicts under the model.

## Result
| | ρ⁺ | 95% CI |
|---|---|---|
| **Pooled (primary)** | **+0.032** | **[0.023, 0.041]** |
| LRclick (description) | +0.022 | [0.013, 0.032] (model size 0.022) |
| AAN3 (description) | +0.041 | [0.026, 0.056] (model size 0.066) |
| ρ⁻ (answer pairs in the other direction; secondary) | +0.034 | [0.023, 0.044] |
| same-stimulus pairs (secondary) | +0.054 | [0.038, 0.070] |
| other-stimulus pairs (secondary) | +0.013 | (interval in `out/result.json`) |

- The bound for pure sensitivity drift (proportional-d′ model, pooled) is 0.0449. The interval lies above 0 and below that bound, so both labels hold.

## How to read it (pending red team)
- **What it says:** part of the set-to-set drift in "heard" at an unchanged sound is a drift in what the listener can do with the sound, not only in willingness to say "heard". The point estimate is about 70% of the pure-sensitivity size.
- **Open points, for the red team and the reader:**
  - ρ⁻ equals ρ⁺, so the order of answer and rating does not matter at this scale.
  - Most of the effect is in same-stimulus pairs. A drift that is specific to one ear or pitch (rival g) fits that.
  - The bound is a model's size, and pooled; it is not a per-dataset statement.
- **Not claimed:** a mechanism (attention, arousal, earphone fit); anything about EEG; that the drift is all sensitivity.

## Family-wise context (2026-12-08)
- This is the 13th sealed confirmatory call in rounds 20–26 (`docs/test_ledger.csv`). At Bonferroni across the 14 sealed calls (alpha 0.0036 each), the interval widens to [0.018, 0.046].
- ACCURACY-FOLLOWS still holds. BELOW-SENSITIVITY-SIZE does not (0.046 > 0.0449). The family-wise call is **ACCURACY-FOLLOWS** only.

## Red team
**Pending.** An independent Fable red team, briefed only with the prereg, code and data, is checking the positive half. Nothing builds on this result, and it does not go on the site, until its verdict is recorded here and in `RED_TEAM.md`.

## Kill test (before sealing)
7/7 gates passed: SENS world FOLLOWS 0.978; null, criterion and hysteresis worlds BELOW 0.980–0.987, with no false FOLLOWS. The pre-seal review found no blockers; its wording fixes are recorded in DESIGN.md.

## Files
`out/result.json`, `out/run_real.log`, `out/killtest.json` and `.log`, `out/check.log`, `out/pool_check.log`, `DESIGN.md`, `DATA.md`.
