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

## How to read it (after the red team)
- **What it shows:** in sets where a fixed sound is rated "heard" more often, answers about the sound on other trials of the set are more often correct. This holds in each dataset, without the reversed-key subject, leaving out any one subject or the 10 largest, after linear detrending (+0.027), and inside blocks (+0.017).
- **What it does not show: a sensitivity drift.** The red team built a pure criterion-drift world in which people answer carefully only on trials they rate "heard" (rating-gated answers). That world gives ρ⁺ +0.028 and the same joint label in all 300 simulated studies; the kill test had no such world. In the real data, the part of ρ⁺ that does not run through the later trial's own rating is +0.0049 [−0.0006, +0.0103], about 15%. So the result is consistent with criterion drift plus rating-gated answering, and does not separate it from sensitivity drift. The sealed reading "part of the drift is in what the listener can do with the sound" is withdrawn.
- **About half is slow trend** across the session: heard rate falls from 0.56 to 0.45 and accuracy from 0.72 to 0.69. The within-block part is still above 0.
- **Correction:** the same- vs other-stimulus gap (0.054 vs 0.013) is mostly a centring artefact of the secondary (totals pooled over both stimuli). With per-stimulus centring: same +0.042, other +0.026 [+0.016, +0.036]. The co-movement is mostly shared across stimuli.
- **The "below" half is fragile.** It fails family-wise (0.046), fails at a d′ floor of 1.0 (bound 0.0384), and is carried by AAN3 only (LRclick sits exactly on its model size).

## Family-wise context (2026-12-08)
- This is the 13th sealed confirmatory call in rounds 20–26 (`docs/test_ledger.csv`). At Bonferroni across the 14 sealed calls (alpha 0.0036 each), the interval widens to [0.018, 0.046].
- ACCURACY-FOLLOWS still holds. BELOW-SENSITIVITY-SIZE does not (0.046 > 0.0449). The family-wise call is **ACCURACY-FOLLOWS** only.

## Red team (2026-12-08): SURVIVES WITH CAVEATS
An independent Fable agent was briefed only with the prereg, code and data. Full report: `RED_TEAM.md`. It confirmed the seal, reproduced ρ⁺ exactly and found no upward bug. The positive half is robust as a co-movement. Its caveats (rating-gated criterion world, slow trend, centring artefact, fragile "below" half) are applied above. Building on this result may use only "accuracy co-moves with the set heard rate", not "sensitivity drifts".

## Kill test (before sealing)
7/7 gates passed: SENS world FOLLOWS 0.978; null, criterion and hysteresis worlds BELOW 0.980–0.987, with no false FOLLOWS. The pre-seal review found no blockers; its wording fixes are recorded in DESIGN.md.

## Files
`out/result.json`, `out/run_real.log`, `out/killtest.json` and `.log`, `out/check.log`, `out/pool_check.log`, `DESIGN.md`, `DATA.md`.
