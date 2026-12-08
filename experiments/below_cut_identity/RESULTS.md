# Faint vowels rated "not heard" but named correctly: is the late pattern there? Result (round 24 #1)

Sealed 2026-12-08T00:15:07Z (commit dc2de5d; hashes in `docs/prereg/HASHES.txt`). Run once, `run.py run`, exit 0. Data: Sergent et al. 2021 decoded outputs (CC BY 4.0), 18 subjects.

**Sealed verdict: BELOW-FULL-SIZE.**
- **The question:** among faint vowels (−13 to −9 dB) rated below the authors' "heard" cut (< 3), people still name the vowel above chance (0.555).
- **The finding:** the correctly named trials carry only a small, non-significant excess of the late (250–600 ms) decoded sound pattern: D = +0.044 [−0.039, +0.127]. That is below the 0.15 that a "some trials are fully heard, the rest guessed" account predicts.

## Result (D in no-sound SD units, correct − incorrect naming)
| | D | 95% CI |
|---|---|---|
| **late 250–600 ms (primary)** | **+0.044** | [−0.039, 0.127] |
| with answer × level terms (answer-bias control) | +0.043 | [−0.043, 0.129] |
| early 100–248 ms | +0.025 | [−0.024, 0.074] |
| trials rated 0 only | −0.044 | [−0.120, 0.032] |
| no-sound trials, nominal vowel (control) | +0.024 | [−0.064, 0.112] |
| rated 1–2 vs rated 0, at −13/−11 dB (late) | +0.111 | [0.012, 0.210] |

## How to read it
- **The call:** the late pattern does not come with correct naming at anything like full size.
- **Answer-bias condition met:** the answer-bias-controlled interval also stays below 0.15 (upper bound 0.129). That was the condition DESIGN.md §8 set for reading the call against rival (a), in which below-cut naming rests on a minority of fully heard trials.
- **Not a no-link claim:** a true D of about 0.05 is compatible.
- **A side observation (no call):** trials rated 1–2 carry more late pattern than trials rated 0 (+0.111 [0.012, 0.210]). So the authors' "not heard" class is not uniform on the late measure, as rival (c) supposed. Restricted to rated-0 trials, naming shows no excess (−0.044).
- **We do not claim:**
  - identification without awareness;
  - that these trials were unheard;
  - anything against graded accounts (if knowing is graded, rival (a) predicts less than 0.15).
- **Unresolved rival:** trial-wise effective sound strength (unfrozen noise) is not separable here.
- **Kill test (before sealing, label-free):** BELOW-FULL-SIZE 0.977 at D = 0; LINKED 0.963 at D = 0.15. Wrong calls were 0.003 and 0.004.

## Files
- `out/result.json`
- `out/run_real.log`
- `out/killtest.json`
- `DESIGN.md`

## Family-wise context (2026-12-08)
- This is one of 10 sealed confirmatory calls run in rounds 20-24 (ledger: `docs/test_ledger.csv`, script `experiments/rules/familywise.py`).
- Re-applying the sealed rule unchanged at a Bonferroni level across that family (alpha 0.0050 per study; intervals widened to match) gives **INCONCLUSIVE**, not BELOW-FULL-SIZE.
- Detail: D_late fw interval [-0.083, 0.171].
- The sealed verdict stands as sealed. Read it as tentative: it does not survive correction for the number of tests run in these rounds.

## Prior-art check (2026-12-08, search summaries only; papers not opened)
- **Eklund, Gerdfeldter & Wiens 2020** (Conscious Cogn 83:102954), "Is auditory awareness negativity confounded by performance?" is an ERP study of tones at threshold, testing whether the AAN reflects performance rather than awareness. It overlaps in question (is the heard/unheard difference tied to what is reported?). From the summary it does not use decoding or this below-cut identity contrast.
- **Eklund et al. 2024** (iScience) reports neural response strength rising gradually with a six-point rating, which is relevant to graded vs cut-off readings.
- Both should be cited and read before any write-up beyond RESULTS.md. Novelty is not claimed.
