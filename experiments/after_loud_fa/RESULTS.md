# Are absent sounds reported more often just after a loud trial? Result (round 24 #4)

Sealed 2026-12-08T00:33:19Z (commit 35572a7; hashes in `docs/prereg/HASHES.txt`). Run once, `run.py run`, exit 0. Data: Sergent et al. 2021 trial info (CC BY 4.0), 18 subjects. Behaviour only.

**Sealed verdict: FLAT-WITHIN-8.** On no-sound trials, the false-report rate (audibility rated ≥ 1) after a loud trial (previous level −9, −7 or −5 dB) differs from the rate after a quiet one by +2.2 points [−1.3, +5.6]. That is inside the ±8-point bound, against a base rate of 29%.

| | after loud − after other (proportion) | 95% CI |
|---|---|---|
| **D, with block and level terms (primary)** | **+0.022** | [−0.013, 0.056] |
| plain difference, no terms | +0.007 | [−0.032, 0.046] |
| 14 shared-order subjects | +0.026 | [−0.020, 0.072] |
| 4 other-order subjects (description) | +0.006 | [−0.013, 0.024] |

**Near-zero rule** (DESIGN.md §5): this applies only to directional calls, and there is none here.

## How to read it
- **The finding:** a loud previous trial does not change how often listeners report a sound that was not there by more than about 6 points. We do not claim the change is zero.
- **What this doesn't settle:** report history and perseveration (rivals d and e) would push the rate up, so they could add to a small true effect. They are not separable here.
- **Matches round 24 #3:** the late EEG pattern after loud trials was also flat (DESIGN.md notes that the two studies split "loud" differently).
- **We do not claim:** that a false report is a percept (round 23 #1 found that low ratings on no-sound trials lack the late pattern).
- **Kill test (before sealing, label-free):** FLAT 0.932 at 0; MORE 0.998 at +0.10; false directional calls ≤ 0.039, including the drift worlds; boundary false FLAT 0.020 and 0.029.

## Files
- `out/result.json`
- `out/run_real.log`
- `out/killtest.json`
- `DESIGN.md`

## Family-wise context (2026-12-08)
- This is one of 10 sealed confirmatory calls run in rounds 20-24 (ledger: `docs/test_ledger.csv`, script `experiments/rules/familywise.py`).
- Re-applying the sealed rule unchanged at a Bonferroni level across that family (alpha 0.0050 per study; intervals widened to match) gives **FLAT-WITHIN-8** — the same call.
- Detail: D fw interval [-0.032, 0.075].
