# How much of the auditory awareness negativity sits in slow state? Result (round 25 #3, audit)

Sealed 2026-12-08T01:48:32Z (commit 25054f9; hashes in `docs/prereg/HASHES.txt`). Run once at 2026-12-08T01:48:35Z, `run.py run`, exit 0. Data: AAN4 (Eklund, Gerdfeldter & Wiens 2019; figshare, CC BY 4.0), 52 subjects, all eligible.

**Sealed verdict: NO-STATE-PART-ABOVE-0.30.** Less than 0.30 µV (about 20%) of the heard − unheard negativity at 160–260 ms sits between 1-minute stretches. Comparing heard and unheard trials only inside the same minute leaves the negativity almost unchanged.

## Result (µV)
| | estimate | 95% CI |
|---|---|---|
| D_all (heard − unheard, instruction terms) | −1.55 | [−1.90, −1.21] |
| D_w (inside 16-tone strata, about 1 minute) | −1.49 | [−1.86, −1.13] |
| **G = D_w − D_all** | **+0.061** | **[−0.084, 0.205]** |

- Precondition met: D_all's upper bound (−1.21) is beyond −0.75.
- G's upper bound is 0.205, under the 0.30 bound. The point estimate is about 4% of the negativity.
- Secondaries (intervals only, no call): D_w at 8-tone strata −1.55 [−1.94, −1.17]; at 32-tone strata −1.51 [−1.87, −1.15]; one intercept per block −1.48 [−1.83, −1.13].
- **Declared post-run check:** per-subject D_all agrees with the authors' published per-subject AAN (mean of the two instructions, `AAN4_amps_prereg.csv`, opened only after the run): r 0.994, median absolute difference 0.019 µV, group mean −1.555 vs −1.533. The pipeline reproduces the paper.

## How to read it
- **What it says:** at an unchanged tone, the awareness negativity is a trial-level difference. Minute-scale drift in attention or arousal that makes people say "heard" more often does not carry a sizeable part of it.
- **What it does not say:**
  - that the state part is zero (the interval reaches 0.205 µV);
  - anything about state that changes faster than a minute (rival c). The 8-tone strata give the same D_w, but they were not a call;
  - that the negativity is awareness as such. It is a report task, and this audit tests only the slow-state confound.
- Fits with round 23 #2 and round 24 #2: in all three datasets tested, within-stretch contrasts give the same answer as whole-session ones.
- **Shift-leak hint:** the kill test leaked a hint before the run. The pre-seal review read it as leaning toward a small G; the result is consistent with that (DESIGN §6).

## Family-wise context (2026-12-08)
- This is the 12th sealed confirmatory call in rounds 20–25 (`docs/test_ledger.csv`, `experiments/rules/familywise.py`).
- At a Bonferroni level across that family (alpha 0.0042 per study), G's interval widens to [−0.156, 0.277]. That is still under 0.30, so the call is **unchanged: NO-STATE-PART-ABOVE-0.30**.

## Kill test (before sealing)
Run twice with the same seed; only the call rule changed (joint label, coordinator ruling). Binding record: TRIAL world NO-STATE-PART 0.989; STATE world STATE-PART 0.978; wrong calls 0.011 / 0.022; precondition 1.000. The pre-seal review found no code blocker. Its wording fixes are recorded in DESIGN.md.

## Files
- `out/result.json`
- `out/run_real.log`
- `out/killtest.json`, `out/killtest_v1_stateFirst.json` and logs
- `out/check.log`, `out/check_postreview.log`
- `DESIGN.md`, `DATA.md`
