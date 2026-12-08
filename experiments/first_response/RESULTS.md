# Is a Gabor that will be seen coded better already in the first response? Result (round 23 #3)

Sealed 2026-12-07T23:41:26Z (commit faf9498; hashes in `docs/prereg/HASHES.txt`). Run once, `run.py run`, exit 0. Data: ds006171 (Melcón et al. 2024, no-cue task, CC0). It is blind to the two sub-windows, but not to the public 100–250 ms results (round 21 #1, round 23 #2).

**Sealed verdict: FIRST-PASS, with no tags.** Within 39 s same-side strata, Gabor side is already decoded better on seen trials in the first decodable window, by about as much as in the next window.

## Result (29 eligible subjects)
True sample times are shifted by about 6.8 ms from the labels, because of the 64 Hz resampling (DESIGN.md §3).

| window (label → true sample centres) | seen − unseen side AUC, within strata | 95% CI |
|---|---|---|
| W0 control, 37.5–100 ms | +0.006 | [−0.018, 0.031] |
| **W1, "100–162" → about 119–166 ms** | **+0.090** | [0.054, 0.126] |
| W2, "162–225" → about 182–229 ms | +0.094 | [0.061, 0.126] |
| W2 − W1 | +0.003 | [−0.032, 0.039] |

**Tag checks (rules fixed before the run):**
- **Smear:** the tag applies if D̂1 < 0.2 × D̂2 = 0.019. D̂1 is 0.090, so there is no tag. Filter smear can move at most about 0.02 AUC into W1.
- **Gaze:** side-signed HEOG, seen − unseen, is −0.49 µV [−1.07, 0.09] at W1, and the baseline drift is −0.05 [−0.43, 0.33]. Both intervals include 0, so there is no tag. Readings at W0 and W2 are similar (about −0.5 µV, intervals touching 0), so a small steady offset is not excluded.

## How to read it
- **The finding:** the seen advantage is present from the first window in which the Gabor's side can be decoded at all (about 120–165 ms). It is no smaller there than at 180–230 ms, and it is absent before 100 ms.
- **What this rules out:** it argues against accounts in which the seen/unseen difference only arises later, out of a shared first response.
- **We do not claim:**
  - a feedforward origin (feedback inside the window is not excluded);
  - that awareness causes the stronger code (a stronger first response could cause the report);
  - anything about a steady gaze offset before onset.
- **Kill test (before sealing, label-free):** FIRST-PASS detection 0.988; FIRST-BOUNDED detection 0.970. Boundary false calls were 0.019 and 0.010. The null world gave neither call.

## Files
- `out/result.json`
- `out/run_real.log`
- `out/killtest.json`
- `DESIGN.md`

## Family-wise context (2026-12-08)
- This is one of 10 sealed confirmatory calls run in rounds 20-24 (ledger: `docs/test_ledger.csv`, script `experiments/rules/familywise.py`).
- Re-applying the sealed rule unchanged at a Bonferroni level across that family (alpha 0.0050 per study; intervals widened to match) gives **FIRST-PASS** — the same call.
- Detail: D1 fw interval [0.036, 0.144].
