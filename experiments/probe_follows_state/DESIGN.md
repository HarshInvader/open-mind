# Round 26 #3: does the early response to an always-heard probe sound follow the local heard rate of threshold sounds?

Status: DRAFT, 2026-12-08. Not sealed. Spec: `experiments/rules/round26_draft.md`, study 3, and coordinator ruling 5 (directional calls only, no detection gate). `run.py run` has not been run. The real local heard rate has not been paired with the real probe response, in any window, in either dataset; the real S and every real secondary are uncomputed.

**Blindness, stated plainly.**
- The AAN4 heard − unheard contrast on threshold tones is public and partly non-blind (round 26 draft, disclosure). This study never uses it: no answer given on a probe trial is read against EEG, and threshold-tone EEG is not used at all.
- Section 7 measures two trends separately (the probe response over time, EEG only; the heard rate over time, answers only), as group means, to size the time-on-task rival. Their product is the size that rival would contribute to S **if the two trends were unrelated across subjects**. It is disclosed there. It is not the real S: no per-subject pairing was formed.
- Sections 6–8 were written from `run.py check` (label-free) before `killtest.py` was run.

## 1. Question
When threshold sounds nearby in time are being heard more often, is the early response to a clearly audible probe sound larger?

The probes are heard on almost every trial (AAN4 audible tones, +10 dB: 0.976 answered "heard", one subject at 0.80; Sergent −5 dB: 0.98 rated ≥ 3), so their response cannot differ by awareness, only by state. No answer on the probe trial is used.

## 2. Rivals (stated first)
| Rival | Predicts |
|---|---|
| a. Sensory gain drifts and drives the heard rate | S near 1 gain-world unit (0.97 by the arithmetic of section 7) |
| b. The drift is after the sensory stage, or in the criterion | S = 0 |
| c. Saturation: a gain change that matters at threshold is invisible at +10 dB | S = 0 although gain drifts. This makes a zero uninformative: **no bound call is offered** |
| d. The probe changes the state (a loud sound makes the next threshold sounds easier; round 24 #4 found this flat within 8 points) | the local rate uses sounds before and after the probe; a before-only rate is a secondary |
| e. Slow EEG drift unrelated to hearing (impedance, sweat) | the probe response is baseline-corrected (AAN4) and block terms are removed (AAN4) |
| f. **Time on task (added by the builder).** The heard rate falls over a block or session (fatigue, criterion) and the probe response shrinks over the same time (habituation of the N1, decoder drift) with no trial-by-trial link | a positive S with no gain state. Not removed by the primary measure: block terms remove trends between AAN4 blocks, not inside them, and nothing removes a session trend in Sergent, where the state is a block value. Reported as a world (T1, T2) and answered by a detrended secondary. A PROBE-FOLLOWS label says so |

Rival f is this study's version of the criterion-drift lesson of round 26 #1: a slow trend alone can mimic the effect.

## 3. Data
- **AAN4** (Eklund, Gerdfeldter & Wiens 2019; figshare 10.17045/sthlmuni.8281406, CC BY 4.0; `experiments/aan4_state_audit/DATA.md`). 52 subjects. 600 trials in 6 blocks of 100; every set of 10 trials = 8 threshold tones + 1 audible tone (+10 dB, the probe) + 1 no-tone trial (checked for all 52). EEG: the label-blind prep of round 25 #3 (`experiments/aan4_state_audit/prep.py`, imported unchanged; the authors' pipeline, nose reference, baseline −100 to 0 ms, the authors' blind trial rejection). Its saved 15-channel wave (−100 to 600 ms) is averaged over the windows below. Kept probe trials: median 58 per subject (min 49).
- **Sergent** (Sergent et al. 2021 decoder outputs, CC BY 4.0, `datasets/local/sergent2021_decoded`). 18 subjects, 20 blocks each; per block about 8 probe trials (−5 dB) and about 30 threshold trials (−13 to −7 dB, level codes 2–5). Loader pieces reused unchanged from `experiments/false_alarm_late/run.py` (file list, window mean, the within-block no-sound SD as the unit). Results only; no trial-level output is committed.
- Untrusted files: logs are parsed as text, `.npz` files are read with numpy, nothing in a data directory is executed.

## 4. Measure
Per subject, the least-squares slope of the single-trial probe response on the local heard rate of threshold sounds.

| | AAN4 | Sergent |
|---|---|---|
| Probe response | mean of the 15-channel wave at 80–260 ms (µV) | decoder output at 100–248 ms (the existing early window; "100–250" in the spec), in no-sound SD units |
| Local heard rate | share "heard" among the threshold tones of the probe's own set and one set either side, inside the block: 24 tones, 16 at a block's first and last set, mean 22.4 | level-removed heard state of the probe's block: mean over the block's −13 to −7 dB trials of (rated ≥ 3) − (the subject's own share rated ≥ 3 at that level) |
| Terms removed | one intercept per block | one intercept (the state is a block value) |
| 1 gain-world unit (spec, fixed) | −2.4 µV per unit of rate. The sign is negative because the probe response at 80–260 ms is a negativity (−4.43 µV against no tone): "larger when more is heard" is a negative slope | +0.47 SD units per unit of state |

Each slope is divided by its dataset's gain-world slope, so positive = the gain side. **S** = the unweighted mean over the eligible subjects (70 if all are eligible). Eligible: at least 20 kept probe trials and a rate that varies. Answers on rejected EEG trials still count toward the heard rate.

## 5. Calls (spec, unchanged)
Two-sided 95% t-interval over subjects (so the SE is the between-subject SE).
- **PROBE-FOLLOWS** if the interval excludes 0 on the gain side.
- **PROBE-OPPOSES** if it excludes 0 on the other side.
- **INCONCLUSIVE** otherwise, or if fewer than 60 subjects are eligible.

No bound call exists. A no-effect world earns INCONCLUSIVE in 0.95 and can earn no claim. INCONCLUSIVE does not say the probe is flat. A call stands at 95% only: the result also reports the interval at alpha 0.05/13 to 0.05/16, where power is about 0.1 (section 7).

**Secondaries (intervals only, never calls):** late windows (AAN4 350–550 ms, Sergent 250–600 ms); N1 alone (AAN4 80–140 ms); before-only local rate; the detrended slope (rival f: AAN4 adds a linear term for the probe's position inside its block, Sergent a linear term for block order); each dataset alone.
- Scales of the late and N1 secondaries are fixed here by proportional gain, from the planner's stimulus-code anchors: AAN4 late +2.4 × 2.20/4.43 = +1.19 µV per unit; AAN4 N1 −2.4 × 3.86/4.43 = −2.09; Sergent late 0.47 × 2.12/1.10 = 0.906.
- Before-only rate: AAN4, the threshold tones from the start of the previous set up to the probe, inside the block (at least 4); Sergent, the block's threshold trials before the probe (at least 8). It keeps the primary scale although its reliability is lower, so its size is not comparable with S; its sign and interval are what is read.

## 6. Kill test (label-free)
**Null (spec).** The order of the local rates is permuted within subject: AAN4, the 10 sets inside each block; Sergent, the 20 blocks. Every probe response and every local rate is kept; only the pairing is redrawn.

**Why it cannot leak (round 25 #3 lesson).**
- The kill test never receives the real order. Before anything else, each subject's rates are **sorted** (inside each AAN4 block; over the Sergent blocks). Every null is a uniform draw from all orders of that sorted list. Its distribution depends on the two lists of values only, so it is identical whatever the real pairing is.
- There is no sum over shifts that returns the real pairing: all 10!⁶ (AAN4) or 20! (Sergent) orders are equally likely and the real one is not marked.
- AAN4: the slope is linear in the rate vector and the denominator is the same for every within-block order, so the null mean is exactly 0. Sergent: probe counts differ a little between blocks, so the denominator moves slightly; the null mean is 0 to within simulation error (logged).
- The synthetic worlds use no real answer sequence at all: answers are generated, and the real probe responses are shuffled (inside AAN4 blocks; over all Sergent probe trials).

**Builder's reading of "fully permuted within subject".** Permuting inside blocks matches the measure (block terms removed) and keeps the slope exactly linear. Permuting AAN4 sets across the whole session moves between-block rate variance inside blocks and so understates the SE (section 7). Both are run and both are gated.

**Plants.** A plant of β gain-world units adds β × (gain-world slope) × (permuted rate) to the real probe responses. Because the slope is linear, this adds exactly β to the subject's slope.

**Worlds** (4,000 studies each, seed fixed):

| World | What | Role |
|---|---|---|
| N1 | within-block (AAN4) and block (Sergent) permutation, plant 0 | **gate** |
| N2 | AAN4 sets permuted across the whole session, Sergent as N1, plant 0 | **gate** |
| N3 | N1 with a true slope that differs between subjects, mean 0, SD 5.65 gain-world units (makes the SE 1.6 × N1's) | **gate** |
| P1, P0.5 | N1 with a plant of 1 and of 0.5, same in every subject | reported |
| P1b13, P1b16 | plant of 1 with between-subject SD 3.76 and 5.65 (SE 1.3 × and 1.6 ×) | reported |
| Y0 | synthetic: the heard rate drifts (sized to the real drift, section 7), the probe is flat (rivals b, c) | reported |
| Y1 | synthetic full gain world: the probe moves with the true rate at −2.4/0.48 = −5.0 µV per unit (AAN4) and 0.47/0.39 = 1.205 (Sergent) | reported |
| T1 | synthetic time-on-task rival at the measured group trends, no gain link (rival f) | reported, primary and detrended |
| T2 | the same with both trends 2 SE larger in the mimicking direction | reported, primary and detrended |

**Gates (the spec's, and no others):** PROBE-FOLLOWS ≤ 0.07 and PROBE-OPPOSES ≤ 0.07 at truth 0, in each of N1, N2, N3. **No detection gate** (rule 3; coordinator ruling 5). A failed gate means the study is dropped with no re-cut.

## 7. Null-world arithmetic (from `run.py check`, before any simulation)
EEG and answers enter only as separate per-subject summaries: the residual variance of the probe response (EEG only) and the sum of squared residual rates (answers only). Their ratio is the sampling variance of a subject's slope under no link.

- Per-subject slope SD: AAN4 median 4.39 gain-world units, Sergent 1.92.
- SE of the dataset mean: AAN4 0.707 (= 1.70 µV per unit; the planner had 1.20), Sergent 0.509 (= 0.239 SD units per unit; planner 0.25).
- **SE(S) = 0.541 gain-world units over 70 subjects; half-width 1.079.** The spec expected 0.34. The difference is the block terms: the planner's AAN4 figure used the whole variance of the local rate (0.0227), the measure uses only its variance inside blocks (0.0123).
- **N1, each direction at 0: 0.025.** Mean 0.
- **N2:** the AAN4 rate variance inside blocks rises to about 0.021, so the AAN4 SE falls to about 0.54 and SE(S) to about 0.42. Each direction: 0.025.
- **N3:** SE(S) 1.6 × 0.541 = 0.87. Each direction: 0.025 (the t-interval over subjects carries the between-subject spread).
- **Plants (no gate).** Plant of 1: z = 1/0.541 − 1.995 = −0.15, PROBE-FOLLOWS in **0.44**; at 1.3 × SE 0.28; at 1.6 × 0.20. Plant of 0.5: 0.14. Family-wise (t 2.99 to 3.06): 0.11–0.13 at the kill-test SE, 0.05–0.06 at 1.3 ×.
- **Does 1 gain-world unit mean a full gain world?** Dealing each block's heard count at random over its sets (answers only): the variance of the 3-set rate inside blocks is 0.0123, of which 0.0052 is real: reliability 0.42 inside blocks (0.48 was assumed). A full gain world therefore gives 0.42/0.48 = 0.87 units in AAN4. Sergent: block-state variance 0.0098, real 0.0048, reliability 0.49 against 0.39 assumed: 1.26 units. Together (52 × 0.87 + 18 × 1.26)/70 = **0.97**. The spec's scaling holds; it is not changed. **Y1:** mean S about 0.97, PROBE-FOLLOWS in about 0.42. **Y0:** 0.025 each direction.
- **Rival f sizes (each trend alone; group mean, SE).**
  - AAN4 inside a block: probe response +0.16 µV per block length (SE 0.61; positive = a smaller negativity late in the block); heard rate −0.052 (SE 0.016).
  - Sergent over the session: probe output −0.288 SD units (SE 0.102); block state −0.065 (SE 0.039).
  - A pair of linear trends Δx, Δy adds Δx Δy/12 to the covariance. **T1** (the means): AAN4 (−0.052)(0.16)/12 ÷ 0.0123 = −0.056 µV per unit = +0.02 units; Sergent (−0.065)(−0.288)/12 ÷ 0.0102 = 0.153 = +0.33 units; S shifts by **+0.10**. PROBE-FOLLOWS about 0.035, PROBE-OPPOSES about 0.015.
  - **T2** (AAN4 +1.38 and −0.084; Sergent −0.492 and −0.144): AAN4 +0.33 units, Sergent +1.09; S shifts by **+0.52**. PROBE-FOLLOWS about 0.15.
  - Detrended secondary in T1 and T2: 0.025 each direction.
  - Disclosure: the T1 figure is a forecast of what rival f alone adds to the real S (+0.10, of which Sergent alone +0.33) if trends are unrelated across subjects. Subjects whose heard rate falls more may also be the ones whose probe response shrinks more; that part is not computed and is exactly what the detrended secondary is for.

## 8. Power at the real SE
- Truth 1 gain-world unit: 0.44 at the kill-test SE, 0.28 at 1.3 ×, 0.20 at 1.6 ×. At half that size: 0.14. The spec's "about 0.45 taken together" becomes **about 0.25**. Family-wise about 0.1.
- The gain-world size still rests on an assumed psychometric slope (6–8% per dB in AAN4, unverified; 14% per dB from Sergent's levels).
- This is lower than the spec assumed (0.8 at the kill-test SE). It changes no gate: #3 has no detection gate. It is for the coordinator to weigh before sealing.

## 9. Judgement calls and departures
1. **Block terms and the SE.** The spec says both "block terms are removed" and "pooled SE 0.34". They do not agree: with block terms the SE is 0.54. The measure follows the rule (block terms removed, rival e); the SE is what it is.
2. **Permutation inside blocks** as the null that matches the measure; the whole-session reading is also gated (N2).
3. **Rival f, worlds T1/T2 and the detrended secondary** are added. The primary measure, the calls and the gates are the spec's.
4. **Rates are sorted before the kill test** so that the real order cannot enter it.
5. **Late and N1 scales** are derived by proportional gain (section 5); the spec gives none.
6. **Sergent early window** is the existing 100–248 ms window (no sample shared with the late window), not 100–250.
7. **Eligibility and floor** (20 kept probes; 60 of 70 subjects) are added; all 70 are eligible on label-free counts.
8. **One AAN4 subject** answers "heard" on only 0.80 of probes. Kept: the measure uses no probe answer, and excluding on an answer would be a label-based choice.
9. `run()` checks that each subject's "heard" rate rises with level (no tone < threshold < audible; Sergent rising with level) and that heard totals equal those recorded by the kill test.

## 10. Files
`run.py` (check / manifest / run), `killtest.py`, `inputs_manifest.txt`, `out/check.log`, `out/killtest.json`, `out/killtest.log`. Sealed set: this file, `run.py`, `killtest.py`, `out/killtest.json`, `inputs_manifest.txt`, and the reused modules `experiments/aan4_state_audit/prep.py`, `experiments/aan4_state_audit/DATA.md`, `experiments/false_report_drift/run.py`, `experiments/false_alarm_late/run.py`.

## 11. Kill test result (`out/killtest.log`, 4,000 studies per world, written after sections 1–10)
**PASS: all six gates.** Shares of studies; S in gain-world units.

| World | Mean S | SD of S (arithmetic) | PROBE-FOLLOWS (arithmetic) | PROBE-OPPOSES (arithmetic) | Gate |
|---|---|---|---|---|---|
| N1 permute inside blocks, plant 0 | −0.012 | 0.537 (0.541) | 0.0227 (0.025) | 0.0243 (0.025) | ≤ 0.07 each: ok |
| N2 AAN4 sets over the session, plant 0 | −0.006 | 0.415 (0.42) | 0.0225 (0.025) | 0.0270 (0.025) | ≤ 0.07 each: ok |
| N3 between-subject SD 5.65, mean 0 | −0.003 | 0.886 (0.87) | 0.0293 (0.025) | 0.0300 (0.025) | ≤ 0.07 each: ok |
| P1 plant 1 | +0.996 | 0.538 | 0.448 (0.44) | 0.000 | none |
| P0.5 plant 0.5 | +0.496 | 0.538 | 0.151 (0.14) | 0.001 | none |
| P1b13 plant 1, SE 1.3 × | +0.994 | 0.699 | 0.282 (0.28) | 0.001 | none |
| P1b16 plant 1, SE 1.6 × | +1.020 | 0.874 | 0.220 (0.20) | 0.001 | none |
| Y0 synthetic drift, probe flat | −0.005 | 0.513 | 0.025 (0.025) | 0.025 (0.025) | none |
| Y1 synthetic full gain world | +1.079 (0.97) | 0.527 | 0.538 (0.42) | 0.000 | none |
| T1 time-on-task rival, measured trends | +0.097 (+0.10) | 0.505 | 0.038 (0.035) | 0.015 (0.015) | none |
| T1, detrended secondary | −0.003 | 0.528 | 0.022 (0.025) | 0.026 (0.025) | none |
| T2 time-on-task rival, trends + 2 SE | +0.518 (+0.52) | 0.503 | 0.174 (0.15) | 0.001 | none |
| T2, detrended secondary | +0.003 | 0.532 | 0.024 (0.025) | 0.025 (0.025) | none |

- The estimated SE (mean over studies) equals the true spread in every world (N1 0.540 against 0.537; N3 0.863 against 0.886), so the interval carries the between-subject variation.
- **Y1 came out above its arithmetic** (1.08 against 0.97; AAN4 1.03 against 0.87). The synthetic AAN4 state (block offset + AR(1), rho 0.35) is more reliable inside blocks than the dealt-count estimate of the real data implies. A full gain world is therefore somewhere between 0.87 and 1.03 units in AAN4. Nothing was re-tuned.
- **Rival f is real at the pessimistic size:** a time trend alone earns PROBE-FOLLOWS in 0.17 of T2 studies and in 0.04 of T1 studies; the detrended secondary stays at 0.025. A PROBE-FOLLOWS call must therefore be read with the detrended interval beside it.
- Detrending costs almost no precision (SD 0.53 against 0.51).

## Decision (2026-12-08, coordinator): SHELVED before sealing, not run
- The kill test passed (all six false-call gates; there is no detection gate, by ruling). But the label-free `check` shows real power is about half the spec's: SE(S) 0.54, not 0.34, because the block terms remove almost half the local-rate variance. A full-size truth is detected in 0.45 (0.28 at 1.3 × SE). Overall power is about 0.25, and family-wise about 0.1.
- A measured time trend alone shifts S by +0.10 (Sergent +0.33), and at +2 SE gives a false PROBE-FOLLOWS in 0.17. The primary does not remove it.
- A test that is very likely INCONCLUSIVE, and whose positive call could be a trend, adds to the multiple-testing family for little information. It is shelved. No heard-rate × probe-response relation was computed, and nothing was sealed. Not a re-cut: the question can be revived only with a design powered at the family-wise level (e.g. more data), as a new spec.
