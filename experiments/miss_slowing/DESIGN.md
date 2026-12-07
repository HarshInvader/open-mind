# Round 21 #4: is a miss slower than a correct rejection? (DESIGN DRAFT, not sealed)

Status: draft, 2026-12-08. Fable round 21, ranked fourth. Behaviour only. Kill test version 3 passed, after the coordinator's ruling (calls on M alone) and the independent review (verdict: seal after listed fixes; all applied, section 9). No trial's response time has been paired with its answer for this study; `run.py run` has not been run.

## 1. Question
When a stimulus is shown and the observer answers "not seen" (a miss), is that answer slower than the same answer to an empty trial (a correct rejection, CR)? This is the only tested question. Whether the slowing grows with stimulus strength is described, not tested.

## 2. Rivals (stated first)
| Rival | Miss − CR | Change with strength |
|---|---|---|
| a. High threshold, all-or-none: an unseen stimulus leaves nothing behind | 0 | flat |
| b. Graded evidence near the criterion | > 0 | grows |
| c. Slow state: misses gather in slow moments (drowsy, off task), CRs happen everywhere | > 0 with no slowing of any single answer | grows |
| d. Delayed report absorbs the difference (ds006171, Sergent) | 0 whatever is true | flat |
| e. Timing anchor (Cohen): a response timed from the mask starts SOA ms after the face | 0 from mask onset; + SOA from face onset | flat from the mask; + 1 ms per ms from the face |
| f. Head start (Cohen): the unseen face still acts as a warning signal | < 0 from mask onset | falls |
| g. Physical difference (Cohen): face + mask is not the same display as mask alone. A face just before the mask weakens the mask's onset transient, which can delay any mask-timed answer | > 0 with no decision evidence | unknown |

- c is handled by the primary-level rule and the local baseline (section 4), and tested in the kill test's lapse worlds.
- e and f push M down; g pushes it up. So the sign of the bias on Cohen's M is **not known**, and neither a positive nor a null result is conservative.

## 3. Data (all on disk; no download)
| Set | Role | Response | Subjects | Absent trials | Strength levels |
|---|---|---|---|---|---|
| Cohen 2024, report block (`cohen_fixed_soa/trials.csv`) | **primary** | immediate key press, median 503 ms after mask onset | 40 | mask-only (S150), about 151 CRs | face–mask SOA 17, 33, 50, 67, 83 ms |
| ds006171 no-cue task (events TSVs, CC0) | descriptive | yes/no screen 250–350 ms after the Gabor, random answer positions, unspeeded; median 0.97 s | 35 | 40 catch trials, about 38 CRs | one (staircased Gabor) |
| Sergent 2021 (`sergent2021_decoded/*.npz` trialinfo, CC BY 4.0) | descriptive | first question's latency, asked 1.5–3 k samples after trial start; "not heard" = later rating 0–4 | 18 | SNR level 1, about 149 CRs | SNR levels 2–6 |

- Cohen has no licence: derived statistics only, publishable from 2026-12-08T00:00Z (`run` checks the date).
- "Not seen" rates by level (behaviour counts): Cohen 0.99 (absent), 0.99, 0.96, 0.48, 0.13, 0.06.
- **Cohen response time is taken from mask onset** (the SOA code for faces; S150 for mask-only; marker check in section 9). `trials.csv` stores response − face onset, which adds the SOA itself to every face trial.
- Sergent: column meanings come from the authors' `Params.m`; the trial function and raw sampling rate are not on disk (unverified). The audibility response is a cursor rating whose latency depends on the rating; it is not used.
- Kinds S151/S152 in Cohen ("other") are not used.

## 4. Measure (per subject)
1. Usable response time: Cohen 150–2000 ms; ds006171 0.45–5 s; Sergent 50–5000 samples. Log; winsorised at the subject's median ± 3 robust SDs over all usable trials (label-free).
2. Take the "not seen" trials in presentation order. From each, subtract the **local baseline**: the mean log response time of the 10 "not seen" trials before and the 10 after (itself left out).
3. d_L = mean residual of misses at level L − mean residual of CRs. A level needs ≥ 10 misses; a subject needs ≥ 20 CRs.
4. **M (the only primary measure)** = weighted mean of d_L over the subject's **primary levels: those where the subject's own "not seen" rate is ≥ 0.9** (behaviour counts, label-free). Weights 1 / (1/n_L + 1/n_CR). Log units; × 100 ≈ per cent.
   - Why: where nearly every trial is a miss, misses cannot gather in slow moments, however brief. The local baseline alone only follows stretches of about 20 trials.
   - On Cohen this gives SOA 17 (39 subjects) and SOA 33 (37); 39 of 40 subjects have a primary M. M is therefore "an almost never seen face against no face".
   - ds006171 has no such level (0 subjects) and Sergent too few (7 of 18, floor 12). Neither can make a call; both are descriptive.
5. Secondary, reported, never part of a call:
   - **pooled M**: all usable levels. Not lapse-protected (section 6).
   - **face-onset M** (Cohen): the same M with response time taken from face onset, the upper bracket of rival e.
   - M without step 2; d_L per level.
   - **B**: weighted slope of d_L on strength × the strength range. **On Cohen, B is not blind: the informal Gate 0 in `cohen_fixed_soa/RESULTS.md` already looked at unseen RT by SOA** (546 → 602 ms from face onset, pooled medians; about −10 ms from the mask). The mask anchor was chosen after reading that line.

## 5. Statistics and calls (the verdict is Cohen's call on M)
- Over subjects: sign-flip test (10,000 flips, one-sided each way) and bootstrap CIs (10,000). Seed 20261211.
- **SLOWING:** M > 0 with p < 0.05 and the 95% CI above 0.
- **FASTER:** M < 0 with p < 0.05 and the 95% CI below 0. Tested before BOUND, so a significantly negative M is never called BOUND.
- **BOUND:** neither, and the 90% CI of M inside ±1.5%. It is a bound on the **mask-timed miss − CR difference at SOA 17–33**, nothing wider.
- **INCONCLUSIVE:** anything else, or fewer than 24 subjects with a primary M.
- Tags: "not present without the local baseline"; "raw slowing removed by the local baseline (slow-state rival)"; "pooled M is called …" when it differs.
- Reading by outcome:
  - SLOWING: an almost never seen face slows the mask-timed "no". This contradicts rival a only if rival g is set aside, and these data cannot set it aside. It does not separate rival b from a strength-independent cost.
  - FASTER: fits the head start (f). No support for rival a.
  - BOUND or INCONCLUSIVE: no support for rival a (e, f and g can cancel).

## 6. Kill test (label-free, `killtest.py` version 3; 2,000 runs per dataset, 262 s, one process)
- Each run and subject: the stimulus levels are permuted over the trials (the response-time sequence stays in place, so drift is real), then at each level a random set of trials of the size the real "not seen" rate gives is called "not seen". Without the permutation random pseudo-misses are not null (present trials of all answers differ from absent ones; Sergent −14%).
- Null worlds, **all gating**: NULL, and five lapse worlds in which a trial is more likely "not seen" when its neighbours are slow (k trials each side, weight w): 10/0.3, 1/0.3, 1/0.6, 2/0.3, 2/0.6. The four short ones were added by the review.
- Planted worlds: S1.5 and S3 (uniform slowing × m, m ~ N(1, 0.5) per subject); D1.5 and D3 (rising with strength; reported).
- Gates, fixed before the run, on Cohen's primary M: SLOWING ≤ 0.05 in every null world; S3 SLOWING ≥ 0.80; S3 BOUND ≤ 0.05.

| Cohen world | Primary M: SLOWING | FASTER | BOUND | mean M | Pooled M: SLOWING |
|---|---|---|---|---|---|
| NULL | 0.023 | 0.030 | 0.947 | 0.00% | 0.029 |
| LAPSE 10/0.3 | 0.021 | 0.030 | 0.949 | 0.00% | 0.040 |
| LAPSE 1/0.3 | 0.028 | 0.026 | 0.946 | 0.03% | **0.341** |
| LAPSE 1/0.6 | 0.035 | 0.021 | 0.943 | 0.06% | **0.847** |
| LAPSE 2/0.3 | 0.025 | 0.025 | 0.949 | 0.02% | **0.238** |
| LAPSE 2/0.6 | 0.032 | 0.021 | 0.947 | 0.05% | **0.649** |
| S1.5 | 0.983 | 0.000 | 0.015 | 1.49% | 0.987 |
| S3 | 1.000 | 0.000 | 0.000 | 2.96% | 1.000 |
| D1.5 (0.74% at the primary levels) | 0.592 | 0.000 | 0.406 | 0.74% | 0.846 |
| D3 (1.46% at the primary levels) | 0.979 | 0.000 | 0.018 | 1.46% | 1.000 |

Kill test: **PASS** (worst null world 0.035; S3 detection 1.000; S3 BOUND 0.000). Group SD of M: 0.33–0.41%.
- The review's finding is reproduced: pooled M gives false SLOWING in 0.24–0.85 of runs under short lapses. This is why pooled M is secondary and why a pooled SLOWING with a primary BOUND reads as the slow-state rival.
- ds006171 and Sergent, pooled M only (descriptive): null-world SLOWING 0.013–0.071 and 0.016–0.040; S3 detection 0.989 and 0.794.
- Earlier versions, each run once and kept: `out/killtest_v1.json` (GRADED call), `out/killtest_v2.json` (pooled M as primary). Both passed their own gates.
- Limits of the kill test:
  - Random pseudo-misses include real "seen" trials, so the noise is the all-answer spread.
  - The primary levels are protected because their "not seen" rate is ≥ 0.9, not because lapses are modelled correctly. A lapse that changed the CR answer itself is not simulated (CR rate 0.99).
  - Rivals e, f and g are not simulated: no label-free plant can say how an answer is timed, or what a weaker mask transient costs.
  - A slowing that exists only at SOA 50 and above is invisible to the primary M (D1.5: 0.59).

## 7. Floor and fallbacks (stated in advance)
- No rule is relaxed to reach a floor. A subject with too few CRs or no usable primary level is listed and left out of M.
- Floor: 24 Cohen subjects with a primary M, else INCONCLUSIVE.
- Pooled M, face-onset M, B and the two other datasets are reported whatever the call, and change no call.

## 8. What we will not claim
- A null, a bound or a negative M is not evidence for all-or-none perception.
- SLOWING is not evidence of graded *experience*, nor of decision evidence: the physical difference between the displays (rival g), unconscious evidence, attention capture and surprise all fit it.
- No dose–response claim: B is descriptive and, on Cohen, not blind.
- Nothing from ds006171 or Sergent beyond description; nothing about EEG. Cohen: no trial-level values are published.

## 9. Resolved before sealing
1. **Cohen mask-only anchor (markers only, all 40 files, response markers removed before reading).** S150 → S153 is 50 samples (100 ms) in 6,117 of 6,163 mask-only trials, 49–51 in all; SOA code → S153 on face trials is 50 samples in 99.3%. No marker lies in the 200 ms before S150 (0 of 6,163). So S150 sits where the mask-onset code sits on face trials. Limit: markers cannot show the screen; this rests on S153 being mask-locked on mask-only trials too.
2. **Dose–response not blind:** M is the only test (coordinator ruling).
3. **Review fixes:** primary M restricted by the ≥ 0.9 rule, short-lapse worlds gating; face-onset M computed; FASTER call; rival g and the BOUND wording; run guards are `raise`, not `assert`; the Sergent answer-total check (a tautology) replaced by the behaviour-count polarity check.
4. Still unverified: Sergent's column meanings. It makes no call, so it does not block.
