# Multiple testing: rounds 20-25

Every sealed test, every dropped item and every description has a row in `docs/test_ledger.csv` (area `mind_r20_25`), written by `experiments/rules/familywise.py`. Rerun the script after each new sealed run; m grows with each one.

- **Family:** every sealed confirmatory primary call run in rounds 20-25, one per study. A study's own internal Holm correction stays as sealed.
- **Not counted:** dropped items (no labelled data was looked at) and description-only items (no call is made).
- **Family-wise check:** Bonferroni across the family. Each sealed call rule is re-applied unchanged, with p thresholds divided by m and intervals widened to match. Bootstrap studies use a normal approximation for the widening.
- **How results are reported:** the sealed verdict comes first, exactly as sealed. The family-wise call is shown next to it. A sealed call that does not survive is called tentative on the site and in RESULTS.md.

Rounds 20-26 are now one family.

## Status after round 26 #2 (m = 14, alpha 0.0036 per study)

| study | sealed | family-wise |
|---|---|---|
| R20 #1 xfer_cohen_ds006171 | EARLY TRANSFER | LATE ONLY (early p .014) |
| R21 #1 late_location | INCONCLUSIVE | INCONCLUSIVE; unseen late code survives (p .002) |
| R21 #4 miss_slowing | FASTER | INCONCLUSIVE (one-sided p .0057) |
| R23 #1 false_alarm_late | STIMULUS-BOUND | INCONCLUSIVE |
| R23 #2 slow_state_audit | TRIAL-SPECIFIC | TRIAL-SPECIFIC |
| R23 #3 first_response | FIRST-PASS | FIRST-PASS |
| R24 #1 below_cut_identity | BELOW-FULL-SIZE | INCONCLUSIVE |
| R24 #2 session_drift_audit | NO-CONTRAST | NO-CONTRAST |
| R24 #3 after_loud | FLAT-WITHIN-25% | FLAT-WITHIN-25% |
| R24 #4 after_loud_fa | FLAT-WITHIN-8 | FLAT-WITHIN-8 |
| R25 #2 false_report_drift | BELOW-CRITERION-SIZE | INCONCLUSIVE (upper bound 0.0121 vs 0.0106) |
| R25 #3 aan4_state_audit | NO-STATE-PART-ABOVE-0.30 | NO-STATE-PART-ABOVE-0.30 (G upper 0.277) |
| R26 #1 click_drift_localise | ACCURACY-FOLLOWS + BELOW-SENSITIVITY-SIZE | ACCURACY-FOLLOWS (upper 0.046 vs 0.0449) |
| R26 #2 false_report_drift_lrclick | FALSE-REPORTS-FOLLOW + BELOW-CRITERION-SIZE | FALSE-REPORTS-FOLLOW (upper 0.0147 vs 0.0132) |

Bonferroni is conservative. It is used here because these tests share datasets (ds006171 for six of them, AAN4 for three) and are not independent.

The family-wise sections in older RESULTS.md files were written at m = 10. At m = 11 to 14 every earlier call is the same (`experiments/rules/out/familywise.json`).
