# Round 25 #1: does a missed tone change how fast people say "not heard"? (DESIGN DRAFT, not sealed)

Status: draft, 2026-12-08. Fable round 25, study 1 (`experiments/rules/round25_draft.md`). Behaviour only. Follows round 21 #4 (`experiments/miss_slowing/`, sealed, FASTER on Cohen). No response time has been paired with its trial type for this study; `run.py run` has not been run. **Kill test: FAIL** (gate G4, the lapse worlds; section 6). By the spec's rule the study is dropped with no re-cut; it is not to be sealed or run as it stands.

## 1. Question
In the "press if not heard" blocks of AAN4 (Eklund, Gerdfeldter & Wiens 2019), is the press slower, or faster, after a threshold tone that was missed than after no tone at all (a correct rejection, CR)? This is the only tested question.

## 2. Rivals (stated first)
| Rival | Miss − CR |
|---|---|
| a. All-or-none: a missed tone leaves nothing behind | 0 |
| b. Graded evidence near the criterion: a missed tone sits closer to the criterion than silence | > 0. Size not on record; the published heard-vs-unheard gap is 73 ms, about 10% |
| c. Alerting: the missed tone still acts as a go signal (round 21 #4, here with no mask) | < 0 |
| d. Slow state and lapses: threshold tones are missed more in inattentive moments, when every press is slow. No-tone trials are pressed in all moments | > 0 with no slowing of any single answer |
| e. Fast guesses: a press made before the tone is processed is a "not heard" press. On a tone that would have been heard it adds a fast press to the misses; on a no-tone trial it changes nothing | < 0 with no speeding of any single answer |
| f. Response-mapping bias: the instruction alternates by block, and after a switch the old rule intrudes (press = "heard") | either sign, early in a block |
| g. Speed–accuracy: under time pressure a subject presses early and counts the tone only if it arrives in time. Slow presses on tone trials are then withheld (the tone was heard), which removes slow presses from the misses only | < 0, and it grows with the heard rate |
| h. Criterion: a strict criterion makes more misses, and those misses carry more evidence (further from silence). Across subjects and blocks, M then varies with the heard rate | > 0 under b only; shifts the size, not the sign |

- **Handled by the measure:** f (the first 10 trials of every block are dropped); slow state at the scale of a block (block terms); slow state at the scale of a set of 10 trials (secondary Ms).
- **Not handled, and no measure on these data can handle them:** d at the scale of single trials, e and g. A timed press exists only when the answer is "not heard", so on tone trials the answer selects which moments are timed, and on no-tone trials it hardly does (CR rate 0.91). Every call label below is worded for that.
- h is described (M against each subject's heard rate), never tested.

## 3. Data
- AAN4 behaviour logs, figshare 10.17045/sthlmuni.8281406, CC BY 4.0. Provenance and hashes: `DATA.md`. 53 logs; subject 50 is left out, as by the authors (stopped half-way; fixed here, before any time was read), so **52 subjects**.
- 600 trials in six blocks of 100; three blocks "press if heard", three "press if not heard", alternating. Each set of 10 trials holds 8 threshold tones, 1 clearly audible tone (+10 dB) and 1 no-tone trial (checked in every set, from the trial-type column alone).
- One event (fixation cross going off) cues tone and no-tone trials alike (paper, read). **Unverified:** that the logged time starts at that event on both trial types. The task script is in `AAN4_Python.zip` (11 kB), which was not downloaded (section 9).
- Label-free facts (`run.py check`): timed presses per subject after the drop: missed tones median 120 (16–207); CRs 25 (16–27); audible tones 0 (0–6). Usable times 0.994. Median 0.686 s. Within-block SD of log time 0.25. Correlation of a press's log time with the mean of its neighbours: 0.196 (1 each side), 0.149 (2), −0.010 (10).
- Published "heard" rates are reproduced from counts: threshold 43.1% / 46.4%, audible 98.4% / 96.7%, no tone 6.4% / 9.0%.

## 4. Measure (per subject)
1. Timed presses of the "press if not heard" blocks, without the first 10 trials of each block. Usable: 0.15–2.4 s. Log; winsorised at the subject's median ± 3 robust SDs over all usable presses (label-free).
2. **M (the only tested measure)** = mean log time of misses − mean log time of CRs inside each block, combined over blocks with weights 1 / (1/n_miss + 1/n_CR). This is the least-squares difference with a term for every block. × 100, so about per cent.
   - A block counts with ≥ 3 usable misses and ≥ 3 usable CRs; a subject needs ≥ 10 of each.
   - Presses on clearly audible tones are in neither class.
3. Group: unweighted mean over subjects, two-sided 95% t-interval.
4. Secondary, intervals only, never a call:
   - **Ms**: mean over sets of 10 of (mean log time of the set's misses − its CR); needs ≥ 10 such sets.
   - M against the subject's heard rate (rival h): correlation, described in RESULTS only.

## 5. Calls (each label says only what the interval shows)
- **SLOWER:** lower bound > 0. Says: timed "not heard" presses after a missed tone are slower on average than after no tone. It does **not** say that the tone slowed any answer (rival d).
- **FASTER:** upper bound < 0. Says the reverse, and does **not** say that the tone sped any answer (rivals e, g).
- **EQUAL-WITHIN-4:** the interval lies inside ±4. Says only that |M| < 4, which is 40% of the published heard-vs-unheard gap.
- **INCONCLUSIVE:** anything else, or fewer than 40 subjects with an M.
- Direction is tested first: an interval inside (0, 4) is SLOWER.
- **No-effect world:** it earns EQUAL-WITHIN-4, which is true there.

## 6. Kill test (label-free, `killtest.py`; 1,000 studies per world; one process)
- Each study and subject: inside each block, the real numbers of timed misses, CRs and audible-tone presses are dealt at random over that block's timed presses. The times stay in place and in order.
- Worlds:
  - **NULL:** truth 0.
  - **P+4, P−4:** ±0.04 log units (the bound) added to each pseudo-miss, × m, m ~ N(1, 0.5) per subject.
  - **LAPSE k/w** (the spec's lapse world "as in round 21 #4 v3", so its five settings, all gating): truth 0, but a press is more likely called a miss when its k neighbours each side are slow (weight w): 10/0.3, 1/0.3, 1/0.6, 2/0.3, 2/0.6.
  - **SETS** (reported, gates nothing): truth 0, labels dealt inside each set of 10 at the set's real counts, which keeps the real link between a stretch's miss count and its speed.
- **Gates (the spec's only; fixed before the run; on M)** and their null-world arithmetic. The spec's kill-test SE is 0.91 and half-width 1.95 (planner, 53 subjects, 400 studies):

| Gate | Arithmetic | Expected |
|---|---|---|
| G1. NULL called EQUAL ≥ 0.80 | needs \|M̂\| < 4 − 1.95 = 2.05; z 2.25 | **0.976** (≥ 0.90: allowed) |
| G2. P+4 called SLOWER ≥ 0.80 | planted spread adds 4 × 0.5 ÷ √52 = 0.28: SE 0.95, half-width 2.03; needs M̂ > 2.03; z 2.07 | **0.981** (≥ 0.90: allowed) |
| G3. NULL called SLOWER ≤ 0.07 and FASTER ≤ 0.07 | 0.025 each by construction (planner measured 0.0375 for both) | 0.02–0.025 each |
| G4. each LAPSE world called SLOWER ≤ 0.07 and FASTER ≤ 0.07 | bias = w × ρ_k × 1.8 × SD 0.25, with ρ_k from section 3 and 1.8 the selection gap at a 0.83 miss share. 10/0.3: −0.1. 1/0.3: +2.6. 1/0.6: +5.3. 2/0.3: +2.0. 2/0.6: +4.0 | SLOWER 0.02, 0.76, 1.00, 0.52, 0.99. **Expected to FAIL in four of five** |
| G5. P+4 and P−4 called EQUAL ≤ 0.07 | truth on the bound: the interval's far end is inside in at most 0.025 | ≤ 0.025 |

- G4's arithmetic was done before any study was simulated. It says that M with block terms cannot tell a trace from short lapses. The kill test was still run once, to measure it.

**Result (1,000 studies, run once, 2026-12-08; `out/killtest.json`, `out/killtest.log`):**

| World | SLOWER | FASTER | EQUAL-WITHIN-4 | INCONCLUSIVE | mean M | SD of M | half-width |
|---|---|---|---|---|---|---|---|
| NULL | 0.034 | 0.031 | 0.915 | 0.020 | −0.00 | 1.01 | 1.94 |
| P+4 | 0.964 | 0.000 | 0.020 | 0.016 | +4.01 | 1.06 | 2.03 |
| P−4 | 0.000 | 0.958 | 0.025 | 0.017 | −4.01 | 1.04 | 2.02 |
| LAPSE 10/0.3 | 0.014 | 0.018 | 0.917 | 0.051 | −0.07 | 0.97 | 2.12 |
| LAPSE 1/0.3 | **0.896** | 0.000 | 0.040 | 0.064 | +3.47 | 0.98 | 2.18 |
| LAPSE 1/0.6 | **1.000** | 0.000 | 0.000 | 0.000 | +7.00 | 0.86 | 2.82 |
| LAPSE 2/0.3 | **0.733** | 0.000 | 0.137 | 0.130 | +2.84 | 0.98 | 2.18 |
| LAPSE 2/0.6 | **1.000** | 0.000 | 0.000 | 0.000 | +5.82 | 0.86 | 2.79 |
| SETS (reported) | 0.064 | 0.002 | 0.926 | 0.008 | +0.47 | 0.88 | 1.91 |

| Gate | Measured | |
|---|---|---|
| G1. NULL EQUAL ≥ 0.80 | 0.915 | PASS |
| G2. P+4 SLOWER ≥ 0.80 | 0.964 | PASS |
| G3. NULL SLOWER, FASTER ≤ 0.07 | 0.034, 0.031 | PASS |
| G4. LAPSE worlds SLOWER, FASTER ≤ 0.07 | SLOWER 0.014, 0.896, 1.000, 0.733, 1.000; FASTER ≤ 0.018 | **FAIL** (four of five worlds) |
| G5. P+4, P−4 EQUAL ≤ 0.07 | 0.020, 0.025 | PASS |

Kill test: **FAIL** (G4). 52 subjects in every study except one LAPSE 1/0.3 study (51). 21 s.
- **What failed:** when misses are dealt to presses whose one or two neighbours are slow, M reads +2.8 to +7.0 with no slowing of any answer, and SLOWER is called in 0.73–1.00 of studies. Block terms do not protect M against lapses shorter than a block. FASTER is never called falsely (≤ 0.018).
- **What passed:** the no-effect world earns EQUAL-WITHIN-4 in 0.915 (arithmetic 0.976; the measured SE is 1.01 at 52 subjects, not the planner's 0.91); ±4 is detected in 0.96; a lapse spread over 10 neighbours does nothing.
- **SETS (not a gate):** with labels dealt inside each real set of 10, M has mean +0.47. That is the size of the slow-state part that these data carry at the scale of a set or longer. It is small, and it says nothing about single-trial lapses.
- **Ms is not a rescue.** In the LAPSE worlds its interval is below 0 in 0.29–1.00 of studies (mean −1.6 to −6.0): a press with fast neighbours is called a CR, and those neighbours are its set's misses. Ms is null only in NULL and SETS.
- **Before the run:** a 20-study smoke run (`out/killtest_smoke.json`) checked timing and caught one bug (the lapse labels unpacked the count table's keys, not its counts). The worlds, gates, measure and seed were written before the smoke run and were not changed after it. Nothing was changed after the full run was launched.
- **Limits:** the pseudo-labels cannot simulate rivals e and g (which presses are withheld), nor a lapse that changes the CR answer itself.

## 7. Floor and fallbacks (stated in advance)
- No rule is relaxed to reach a floor. A subject without an M is listed and left out.
- Floor: 40 subjects with an M, else INCONCLUSIVE.
- Ms and the heard-rate description are reported whatever the call and change no call.

## 8. What we will not claim
- SLOWER is not evidence of a graded trace or of graded experience: lapses fit it (rival d).
- FASTER is not evidence that an unheard tone alerts: fast guesses and early pressing fit it (rivals e, g).
- EQUAL-WITHIN-4 is not evidence for all-or-none hearing: rivals b–d and c, e, g can cancel, and 4 is 40% of the heard-vs-unheard gap.
- Nothing about EEG. Nothing about the "press if heard" blocks. No claim that the result on Cohen (round 21 #4) is or is not repeated, beyond the sign of M.

## 9. Before sealing
1. **Prior art (done, 2026-12-08):** the paper (PMC6747040, full text read by keyword and in the Behavior section) reports only heard vs unheard times on threshold tones (681 vs 754 ms, difference 73 ms [33, 113]). It reports no time for no-tone trials. PMC lists no supplement; the figshare supplement (file names read from the record and the zip's directory) holds EEG tables, figures and videos only. The authors' R script computes a per-subject mean time for no-tone "not heard" presses (`RT_U_catch`) and never prints or compares it. So the contrast is unpublished.
2. **Kill test:** see section 6. If any gate fails, the spec's rule is to drop the study with no re-cut.
3. Confirm from the task script that the logged time starts at the same event on tone and no-tone trials (needs `AAN4_Python.zip`, 11 kB, CC BY 4.0: a download outside this study's allowance).
4. Study 2 of the round uses the same logs: seal it before either is run.
5. `run.py manifest`, independent review, then seal DESIGN.md, DATA.md, run.py, killtest.py, `out/killtest.json` and `inputs_manifest.txt` in `docs/prereg/HASHES.txt`.

## 10. Decision (2026-12-08): DROPPED at the kill test, no re-cut
- G4 fails in four of the five lapse worlds (false SLOWER 0.73–1.00; gate ≤ 0.07). The other gates pass.
- All five lapse worlds gate. That is how round 21 #4 v3 (`miss_slowing/DESIGN.md` §6, "all gating") defined the lapse world the spec points to, and G4's arithmetic predicted the failure before simulation.
- No real response time was paired with a trial type. Nothing was sealed or run.
- Reading: in this design, M with block terms cannot tell a trace from short lapses. That is a fact about the method, not about hearing.
