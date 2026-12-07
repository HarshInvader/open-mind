# Round 23 #4: at the same sound level, is the early response larger when the sound is heard?

**STATUS: kill test FAILED (single run, 2026-12-08). Recommendation: DROP before sealing, no re-cut.** Gate 2 gave 0.752 against ≥ 0.80: the kill-test SE is 0.028, not the spec's 0.025, so a no-effect world gets its upper bound under 0.08 too rarely. Gates 1 and 3 passed.

Status: draft, 2026-12-08, not sealed, not reviewed. No audibility rating has been paired with a decoder output for this study. `run.py run` has not been run. Spec: `experiments/rules/round23_draft.md`, study 4.

## 1. Question
In Sergent et al. 2021 (active session), at −13 to −7 dB, is the 100–250 ms decoder output higher on heard trials (audibility ≥ 3) than on unheard trials at the same level? How large is the difference?

## 2. Rivals (stated first)
| Rival | Predicts for D |
|---|---|
| a. Linked: early evidence feeds the report | > 0. **Both the unimodal and the bifurcation account allow this**, so the sign separates nothing. Only the size is informative |
| b. Not linked at this resolution | about 0 |
| c. All-or-none already early: the early output is present only on heard trials | about 0.4 (label-free reference, section 4) |
| d. Slow drift in both output and rating | handled by centring within level × block cells |
| e. Same level, different stimulus: the vowel and the noise token vary within a level | gives D > 0 with no internal cause. Not separated here (section 8) |
| f. State before the sound (attention, arousal) raises both the early response and the report | gives D > 0. Not separated here (section 8) |
| g. The difference lies off the decoder's axis (it was trained on no sound vs −5 dB) | pushes D toward 0. It limits BELOW-0.08 (section 8) |
| h. Response preparation inside the window | excluded by timing: the response screen comes at least 2 s after onset (round 23 #1 DESIGN.md, section 3) |

## 3. What this study is and is not blind to
**Blind to:**
- Any pairing of ratings with decoder outputs at −13 to −7 dB. None has been made in this project. Round 18 (`sergent_eeg`) used level codes only; `aud_latency` was dropped before any labelled look.
- The measure, the two size limits (0 and 0.08), the worlds and the gates were fixed in the round plan before round 23 #1 was run. Nothing here was changed after its result.

**Not blind to:**
- **Round 23 #1's public result** (same subjects, same decoder, no-sound trials only, rated ≥ 1 vs 0): early window +0.023 [−0.107, +0.152]; late window +0.046 [−0.055, +0.148]; rated ≥ 3 vs 0, late, +0.158 [−0.018, +0.334]. The builder had read it. Those are other trials and another cut, and they say little about trials with a sound. No design choice here used them.
- **The paper.** It says early activity before 200 ms is unimodal and "probably preconscious". Fig 3B shows heard vs not-heard potentials at −7 dB with significant time points marked; the text on disk does not say which early samples are marked, and the figure was not read. Supplementary Fig 3 splits decoded activity by report "for all latencies"; it was not read. A reader of those figures is not blind to the likely sign.
- Label-free anchors: level means of the output, behaviour totals, pseudo-label spread (section 4 and `run.py check`).

## 4. Data and measure
- Data: `datasets/local/sergent2021_decoded` (18 subjects, CC BY 4.0). Per-sample decoder output `diag` (no sound vs −5 dB, 10-fold), 500 Hz.
- Early output: mean of `diag` over 100 to just under 250 ms. Secondary: 250–600 ms.
- Unit: the subject's within-block SD of the same window's output over no-sound trials. It needs no labels.
- Heard: audibility ≥ 3 on the 0–10 scale (the authors' cut). Levels: −13, −11, −9, −7 dB.
- Per subject: D_s = least-squares heard − unheard difference with output and label both centred inside level × block cells (80 cells, median 8 trials). This equals the inverse-variance pooling of the per-level, block-centred differences. Cells with one label add nothing.
- Weight: w_s = sum of squared cell-centred labels. It uses ratings, levels and blocks only.
- Group: D = weighted mean of D_s. Two-sided 95% t-interval over subjects, weighted variance, effective n − 1 degrees of freedom.
- Subjects: at least 20 heard and 20 unheard trials over the four levels. From behaviour totals, all 18 qualify.
- Code reused unchanged from the sealed round 23 #1 module (`experiments/false_alarm_late/run.py`, hash checked on import): file list, window mean, centring, SD unit, weighted interval. The sealing guards follow the same pattern.
- **Reference size (label-free, not a call):** the early level means are 0.04, 0.11, 0.26, 0.69 and the median heard rates are 0.16, 0.29, 0.56, 0.92. If the early output were present only on heard trials, heard − unheard would be about 0.25, 0.38, 0.46, 0.75, or about 0.4 with this study's weights. The 0.08 limit is one fifth of that.

## 5. Calls (each label is a size limit on D, and nothing more)
| Label | Condition | It is evidence for |
|---|---|---|
| **ABOVE-0** | 95% lower bound > 0, upper bound ≥ 0.08 | D > 0 |
| **BELOW-0.08** | 95% upper bound < 0.08, lower bound ≤ 0 | D < 0.08 |
| **ABOVE-0-BELOW-0.08** | both | 0 < D < 0.08 |
| **UNRESOLVED** | neither | nothing |
| **INVALID** | fewer than 15 eligible subjects | nothing |

- The spec's names were LINKED (lower bound > 0) and NOT-LINKED (upper bound < 0.08). The conditions and numbers are unchanged; only the names are. NOT-LINKED claimed an absence that an upper limit of 0.08 cannot show, and LINKED named a sign that both accounts allow.
- A no-effect world earns BELOW-0.08 (and ABOVE-0 in about 2.5% of studies). BELOW-0.08 claims only "D < 0.08", which is true there.
- The call rests on D at 100–250 ms alone. The size reading is the interval itself, set against 0.08 and 0.4.

## 6. Kill test (label-free; `killtest.py`)
- Pseudo-labels are drawn at random inside each level, at each subject's real number of heard trials at that level. Only those totals are read from behaviour.
- Plant: D × the subject's SD unit is added to the early output of pseudo-heard trials.
- Worlds: D = 0 (the null world, reported in full), 0.08, 0.12. 1,000 studies each. The estimator and call rule are those of `run.py`, unchanged.
- **Gates (exactly the spec's three).** A gate counts the spec's condition, whatever else holds.
  1. Lower bound > 0 in ≤ 0.07 of studies at D = 0.
  2. Upper bound < 0.08 in ≥ 0.80 of studies at D = 0.
  3. Lower bound > 0 in ≥ 0.80 of studies at D = 0.12.
- **Null-world arithmetic (can each gate pass?):**
  - Kill-test SE: the spec's anchor is 0.025. One label-free pseudo-label pass in `run.py check` gave 0.029; the 5-study plumbing smoke gave means of 0.024–0.027. Planning value 0.026; t critical 2.11 at effective n 17.7.
  - Gate 1: pseudo-labels are exchangeable, so a 95% interval excludes 0 from above in 0.025 of studies. Against 0.07, with Monte Carlo SE 0.005, the margin is 9 SE. It can pass.
  - Gate 2: needs D̂ < 0.08 − 2.11 × SE. At SE 0.025 (spec, z 1.96): D̂ < 0.031, z 1.24, expected 0.89. At SE 0.026: D̂ < 0.025, z 0.96, expected 0.83. At SE 0.027: 0.80. **It can pass, but this is the thin gate**, as the spec says. It is not moved.
  - Gate 3: needs D̂ > 2.11 × SE = 0.055 at truth 0.12: z 2.5, expected 0.99. It can pass.
  - The D = 0.08 world has no gate. Expected: upper bound < 0.08 in about 0.025.
- One run. No gate changes after launch. If a gate fails, the study is dropped with no re-cut.
- `out/killtest.json` stores the hashes of `run.py`, `killtest.py`, the reused module and the input manifest (a gap noted in round 23 #1's review).
- **Result (single run, 2026-12-08, `out/killtest.json`, log `out/killtest.log`): FAIL.** Nothing was changed after launch (`out/prelaunch_sha.txt` holds the pre-launch hashes; this section and the status line were filled in afterwards).

| World | Mean estimate | SD of estimate | Mean SE | Lower bound > 0 | Upper bound < 0.08 | UNRESOLVED |
|---|---|---|---|---|---|---|
| D = 0 (null) | +0.000 | 0.028 | 0.028 | 0.031 | 0.752 | 0.218 |
| D = 0.08 | +0.081 | 0.027 | 0.028 | 0.777 | 0.021 | 0.205 |
| D = 0.12 | +0.121 | 0.028 | 0.027 | 0.987 | 0.000 | 0.013 |

  - Gate 1: 0.031 (≤ 0.07) PASS. Gate 2: 0.752 (≥ 0.80) **FAIL**. Gate 3: 0.987 (≥ 0.80) PASS.
  - Why gate 2 failed: at SE 0.028 it needs D̂ < 0.021, z 0.75, expected 0.77. The spec's 0.025 anchor was too low for cell-centred labels on trials with a sound.
  - The estimator is unbiased and the interval is calibrated (null false-positive rate 0.031; bound world 0.021). The design cannot bound a null below 0.08 often enough.
  - Not done, because each would be a re-cut: widening the 0.08 limit, lowering the gate, or changing the centring.

## 6b. Known limits of the kill test (from round 23 #1's pre-seal review, applied here)
- Gate 1 tests only interval calibration, since pseudo-labels are exchangeable. The kill-test SE is sampling only; the spec budgets the real SE at 0.030.
- Pseudo-labels ignore the block clustering of real ratings. From ratings, levels and blocks only: real weights sum to 1474 against 1522 for pseudo-labels (sampling SE × 1.02; effective n 17.7 in both).
- Blocks can span two decoder folds, so centring leaves fold offsets in. This is noise, and the kill test includes it.
- The plant is the same size at every level. A real difference could vary by level; the by-level intervals are reported, with no call.

## 7. Floor
- At least 15 eligible subjects, or the result is INVALID.
- `run` stops if the per-level rating totals or the eligible set differ from those stored by the kill test, if an input file differs from the manifest, or if `out/result.json` exists.

## 8. What each outcome means, and what we will not claim
- **ABOVE-0:** at the same level, the early output is higher when the sound is heard. Both accounts allow this, so it does not favour either. The informative part is the interval: near 0.4 would mean the early response already splits with the report; well below 0.4 would mean most of the early response is present on unheard trials too. We will not claim that early activity is conscious, or that it causes the report (rivals e and f).
- **BELOW-0.08:** any heard − unheard difference in the early output is below 0.08 no-sound SD, one fifth of the all-or-none size. We will not claim that early activity is unrelated to the report: a true D up to about 0.05 gives this call often, and a difference off the decoder's axis would be missed (rival g). A wholly negative interval also gets this label; it would be stated as unexpected.
- **ABOVE-0-BELOW-0.08:** a real but small difference, between 0 and 0.08.
- **UNRESOLVED:** no claim. At the real SE budget (0.030), a true D of about 0.03–0.07 mostly gives this.
- Power at the real SE budget (spec): truth 0.10 → lower bound > 0 in 0.91; truth 0 → upper bound < 0.08 in 0.76.
- Secondary, interval only, no call: the same D at 250–600 ms, and the early D at each level.
- One dataset, 18 subjects, decoder outputs from our port of the authors' pipeline.

## 9. Before sealing
1. Kill test: all three gates pass (`out/killtest.json`). If not, drop.
2. `python -I run.py check` and `python -I run.py manifest`.
3. Independent review of DESIGN.md, run.py and killtest.py.
4. Write the prereg; seal DESIGN.md, run.py, killtest.py, out/killtest.json and inputs_manifest.txt in `docs/prereg/HASHES.txt` (the reused module is sealed already).
5. Only then `python -I run.py run`, once.
