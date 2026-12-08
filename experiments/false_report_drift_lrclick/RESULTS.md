# Do false reports follow the heard rate in a second and third dataset? Result (round 26 #2; test of round 25 #2)

Sealed 2026-12-08T02:49:17Z together with round 26 #1 (commit 129f9da). Run once at 2026-12-08T02:49:20Z, `run.py run`, exit 0. Data: LRclick and AAN3 behaviour logs (CC BY 4.0), N 54 (26 + 28). The set rate leaves out the catch trial's two neighbours (NO-NEIGHBOUR), as fixed by the kill-test rule.

**Sealed verdict: FALSE-REPORTS-FOLLOW + BELOW-CRITERION-SIZE.** False reports on no-sound trials rise in sets where the real sound is heard more often, by less than pure criterion drift predicts.

## Result
| | C | 95% CI |
|---|---|---|
| **Pooled (primary)** | **+0.0087** | **[0.0048, 0.0127]** |
| LRclick (description) | +0.0037 | [−0.0005, 0.0079] (model size 0.0069) |
| AAN3 (description) | +0.0133 | [0.0070, 0.0197] (model size 0.0192) |
| C with the plain set rate (secondary) | +0.0104 | [0.0062, 0.0146] |
| C at block scale (secondary) | +0.0051 | [0.0022, 0.0080] |

- Bound for pure set-level criterion drift (pooled) 0.0132. The interval is above 0 and below it.
- In units of each study's own bound: this study 0.66 [0.36, 0.96]; round 25 #2 (AAN4) 0.30 [−0.25, 0.87].

## How to read it (pending red team)
- **Against round 25 #2:** this does **not** overturn it. By the sealed DESIGN, only FOLLOW alone would; the joint label is also earned by upper-limit trial-to-trial carry-over in 0.226 of kill-test studies. The two estimates overlap in bound units. Read together: false reports move with the heard rate by roughly a third to two thirds of pure criterion drift, and AAN3 shows the most.
- **Not claimed:**
  - that the drift is a set-level criterion and not trial-to-trial carry-over;
  - a per-dataset statement (LRclick alone is not above 0);
  - that sensitivity does not drift. Round 26 #1 says part of it does.

## Family-wise context (2026-12-08)
- This is the 14th sealed call. At Bonferroni alpha 0.0036, the interval widens to [0.0027, 0.0147]. That still excludes 0 but now crosses the bound, so the family-wise call is **FALSE-REPORTS-FOLLOW** alone.
- That is the label the DESIGN says would overturn round 25 #2. It is context, not the sealed call: the sealed verdict stands as sealed.

## Red team
**Pending** (as for round 26 #1).

## Kill test (before sealing)
6/6 gates passed: CRITERION world FOLLOW 0.954; NULL and SENS worlds BELOW 0.974–0.978. Pre-seal review: no blockers; wording fixes recorded in DESIGN.md.

## Files
`out/result.json`, `out/run_real.log`, `out/killtest.json` and `.log`, `out/check.log`, `DESIGN.md` (data: `../click_drift_localise/DATA.md`).
