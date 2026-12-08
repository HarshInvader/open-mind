# Cohen → ds006171 zero-shot awareness-decoder transfer: result (round 20 #1)

Sealed 2026-11-27T00:30:41Z (commit 4c7397b; hashes in `docs/prereg/HASHES.txt`). Run once, 2026-11-27, `run.py run`, exit 0. Held under the Cohen data hold and published 2026-12-08.

**Sealed verdict: EARLY TRANSFER**, tag on the early window: "F not excluded".
**Plain reading:** a decoder trained on masked-face reports in one lab separates seen from unseen contrast-matched Gabors in another lab at 300–600 ms. That late transfer is robust. The 150–300 ms transfer is weak and cannot be separated from a generic evoked-amplitude axis. The late window overlaps the report screen, so the late code is best read as a shared report-stage (access or report) signature, not awareness as such.

## Design in one paragraph
- **Training data:** shrinkage-LDA seen/unseen decoders trained on all 40 Cohen et al. 2024 subjects (SOA 50 report block, masked faces). Features: 55 sites the ds006171 cap covers, mapped by spherical spline and symmetrised into 32 groups.
- **Test data:** the decoders were applied unchanged to ds006171 (Melcón et al. 2024, no-cue task, near-threshold Gabors, no mask). Seen = code 124, unseen = 125.
- **Test:** seen/unseen pairs matched 1:1 on contrast within hemifield (200 matchings).
- **Statistics:** per-subject AUC, then a group sign-flip p and a bootstrap CI, with Holm across the early and late windows.
- **Kill tests (label-free, before sealing):**
  - montage retention 1.67 (lower 95% bound 1.43), PASS;
  - planted detection, to spec: early 0.815, late 1.00, with false calls ≤ 0.05.

## Result (31 eligible; sub-13, 14, 19, 24 excluded by VEOG rejection > 0.45)

| | early 150–300 ms | late 300–600 ms |
|---|---|---|
| **primary AUC** | **0.527** [0.505, 0.551], p .014 | **0.607** [0.583, 0.631], p 1e-4 |
| posterior channels only | 0.526, p .010 | 0.609, p 1e-4 |
| residual after a present-vs-catch score (rival F) | 0.505, p .34 (fails) | 0.551, p 1e-4 (passes) |
| left / right hemifield | 0.515 / 0.539 | 0.607 / 0.607 |
| unseen vs correct-rejection catch | 0.508 (ns) | 0.501 (ns) |
| VEOG peak-to-peak, seen vs unseen | 0.509 (ns) | — |

Matched Δ ln contrast ≈ 0 (7e-5).

The Cohen within-dataset ceiling (leave-one-subject-out) was early 0.710 and late 0.672 (`PRIVATE_APPENDIX.md`, whose SHA-256 is the one in DESIGN.md §9).

## Post-hoc checks (exploratory, not preregistered)

| check | early | late |
|---|---|---|
| shuffled-label null through the full pipeline (3 seeds) | 0.49–0.50, all NO TRANSFER | 0.49–0.51, all NO TRANSFER |
| present vs catch | 0.519 [0.497, 0.542] | 0.557 [0.539, 0.574] |
| seen vs correct rejection | 0.530 [0.503, 0.557] | 0.609 [0.586, 0.632] |
| seen vs unseen, contrast + RT matched (0.1 s) | 0.530 [0.504, 0.557] | 0.619 [0.594, 0.644] |
| left − right AUC | −0.025 [−0.053, 0.004] | −0.001 [−0.024, 0.023] |
| ds006171's own LOSO decoder, same test | 0.656 [0.633, 0.680] | 0.708 [0.683, 0.734] |

False alarms vs correct rejections could not be tested (median 1 false alarm per subject).

## How to read it
- **Late (robust):**
  - It survives the amplitude residual, posterior-only features, both hemifields, RT matching and a shuffled-label null.
  - The decoder separates "reported seen" from both unseen and absent trials, and does not separate unseen from absent.
  - Transfer recovers about half of ds006171's own late separability.
- **But the report screen overlaps the late window.** In ds006171 the yes/no screen appears 250–350 ms after the Gabor (Melcón et al. 2024 methods). Answer positions are randomised per trial, so motor preparation is excluded and symmetrisation removes lateralised motor activity. Report-stage or decision processing triggered by the screen is not excluded. Both datasets are report tasks.
- **Early (weak):** it passes only narrowly, and the F residual fails. The early transfer is not separable from a generic evoked-amplitude axis. The residual over-controls, because the present-vs-catch score is itself driven by seen trials, so this is not evidence for F either. The right-only hemifield pass is noise: the paired L − R difference is not significant.
- **We do not claim:**
  - a shared early or VAN signature across paradigms;
  - access separated from report or decision;
  - awareness as such;
  - novelty beyond a search summary (PRIORART.md; the two closest preprints were not opened).

## Files
- `out/result.json` (sealed run)
- `out/run_real.log`
- `out/posthoc_appendix.json` and `.log`
- `out/posthoc_shuffle_{1,2,3}.json`
- `posthoc/` (harness scripts)
- `PRIVATE_APPENDIX.md`
- Trial-level features derived from the Cohen data (`out/cohen_feat.npz`, `out/feat*/`) are not committed: the data have no stated licence and are not redistributed.

## Family-wise context (2026-12-08)
- This is one of 10 sealed confirmatory calls run in rounds 20-24 (ledger: `docs/test_ledger.csv`, script `experiments/rules/familywise.py`).
- Re-applying the sealed rule unchanged at a Bonferroni level across that family (alpha 0.0050 per study; intervals widened to match) gives **LATE ONLY**, not EARLY TRANSFER.
- Detail: early p 0.0143, late p 0.0001; thresholds 0.0025/0.0050.
- The sealed verdict stands as sealed. Read it as tentative: it does not survive correction for the number of tests run in these rounds.

## Red team (2026-12-08): SURVIVES WITH CAVEATS
An independent Fable agent was briefed only with the prereg, code, data and outputs, not this write-up. Full report: `RED_TEAM.md`.
- **No leak found:**
  - Test z-scoring uses no labels; the same AUCs come out with unseen-only, seen-only, catch-only and class-balanced references.
  - No subject or file overlap, and no tuning on ds006171.
  - Photodiode lag is the same for seen and unseen (AUC 0.501).
  - The montage was checked site by site.
  - A 300-shuffle null gives false-call rates of 0.027 / 0.020.
- **Late (300–600 ms): solid.** 29 of 31 subjects are above 0.5. It survives trial-order, eye and response-time regressors, the eye-step exclusion and same-orientation pairs (0.613). It is an access or report signal, because the question screen falls inside the window.
- **Early (150–300 ms): real but weak, and not shown to be its own signal:**
  - Nothing is left once the late decoder's score is regressed out (0.489).
  - The early decoder scores higher on later ds006171 windows (0.556 at 450–600 ms) than in its own.
  - It fails if the two blink-excluded subjects with enough pairs are put back (n 33: 0.518, p .086, which would make the call LATE ONLY).
  - It also fails the family-wise check above.
- **Read the sealed label as:** a seen/unseen axis transfers, strongly late and weakly from 150 ms. "EARLY TRANSFER" is the rule's name for "both windows pass". It is not evidence for an early awareness signature.
- **Corrections to the record:**
  - The planted kill test failed its first run (early 0.79) and passed its second (0.815), within Monte Carlo error (SE 0.028) of the 0.80 bar. The change (Bonferroni to Holm, plus a late-spread fix) was made before sealing and is disclosed in DESIGN §8. It concerns power only: under the first version, the real data still pass both windows.
  - The as-run kill-test script was overwritten, so that first run cannot be reproduced.
  - DESIGN §9.1's "nothing is re-prepped" is wrong: the features were re-prepared after the kill tests. All arrays from the first prep are identical; only timing and eye fields were added.
  - There are 59 positioned Cohen channels, not 60. The 55 kept is right.
  - **Orientation imbalance:** vertical Gabors are seen more often (52% vs 43%) and matching ignores orientation. Same-orientation pairs give 0.539 / 0.613, so it does not drive the result.
