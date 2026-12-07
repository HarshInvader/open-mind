**STATUS: DROPPED before sealing (2026-12-07T19:50Z). The J reference cannot be built at real SNR (see the diagnosis at the end). No seen/unseen label was read; no re-cut.**

# Round 20 #3 (AUDIT): does the late TG "square" survive a trial-latency-jitter null on real data? (DESIGN DRAFT, not sealed)

Status: draft, 2026-12-08. Data: ds006171 no-cue task only (CC0, on disk, no hold). No seen/unseen answer (codes 124/125) has been read for this study. `prep_tg.py` and `killtest.py` exist as drafts; `run.py` is not written.

## 1. Question, and what it can and cannot say
- **Claim audited:** a late square in the seen-vs-unseen temporal-generalisation (TG) matrix means one code is sustained on each trial (King & Dehaene 2014; Hutchinson, Dehaene, Slagter & Pitts 2026, bioRxiv 10.64898/2026.01.30.702733, who dismiss latency jitter in words only).
- **Rival J:** a brief P3b-like component whose latency varies across trials gives the same square with nothing sustained. Our own sealed simulation (`tg_square_specificity`, TGS-* ledger rows) already showed one 50 ms code with 50 ms jitter gives a full square (SQ 0.90). The open step is real data.
- **Question:** in ds006171, is the late seen-vs-unseen square better described by a jitter-free copy of the average (S) or by a brief component with latency jitter (J)?
- **Window (decided 2026-12-08): the primary SQ block stays 300–600 × 300–600 ms and is called report-stage throughout.** Alignment and peak window 250–700 ms, epoch −200 to 1000 ms.
  - The report screen's visual response starts at about 350 ms in catch trials (peak 409 ms, `out/screen.txt`), and the screen has no trigger. Five sixths of the block lies after that. This audit is about the TG method on a late report-paradigm signal. It says nothing about consciousness, and it does not test Hutchinson's no-report 200–400 ms data.
  - A pre-screen block (200–340 ms) cannot carry the test. It is 140 ms long: shorter than the SPAN criterion (150 ms) and only 1.4 times the 100 ms component, so a brief component with no jitter nearly fills it and S and J predict the same square. The label-free Gabor − catch wave at Pz also only starts at about 270 ms (0.69 µV, dz 0.40 over 200–340 ms, against 1.5 µV over 300–600 ms).
  - 200–340 ms is reported descriptively (mean diagonal AUC and block mean AUC). It gets no square call and enters no decision.
  - The screen response is in seen and unseen trials alike, so it cancels in the difference wave. It is still a jittered component on every trial that the alignment can lock to; the references carry the same real trials, so it is shared by observed and reference sets.
  - The epoch runs to 1000 ms because the Cohen latency-spread study went INVALID on a plateau cut off at 598 ms.
- **Asymmetry, stated in advance:** the unobserved screen time adds at least 29 ms SD of jitter (uniform over 100 ms) to anything locked to the screen. A J call therefore cannot be separated from rival R. An S call is the stronger result: the pattern holds despite that jitter.

## 2. Rivals and predictions
SQ, D, r_split are defined in section 3.

| Rival | SQ before alignment | D (sharpening index) | r_split (latency agreement) | τ̂ vs response time | EOG-only decoding |
|---|---|---|---|---|---|
| S. Sustained code on each trial | ≥ 0.80 | ≈ 0 | ≈ S reference | ≈ 0 | 0.5 |
| J. Brief component, jittered latency | ≥ 0.80 | ≈ 1 | > S reference | ≥ 0 | 0.5 |
| R. Seen-specific processing locked to the report screen | ≥ 0.80 | > 0 (≥ 29 ms SD built in) | > S reference | > 0 likely | 0.5 |
| D. Ocular (blinks, saccades to the answer positions) | ≥ 0.80, frontal | any | any | any | > 0.5; posterior-only result differs |
| N. No square in this dataset | < 0.80 | undefined | — | — | — |

- S vs J is the primary contrast. R is not separable from J here (no screen trigger), so the J call is worded "jitter, paradigm or neural".
- Mixtures (a sustained code with onset jitter; a brief plus a sustained part) predict D between 0 and 1 and land in INCONCLUSIVE.

## 3. Measures (each with a reason and an independent check)
**Preprocessing.** Raw re-epoching is required: the saved `xfer_cohen_ds006171/out/feat` features are 50 ms bins to 600 ms, too coarse for a 100 ms component and too short. New `prep_tg.py` reuses `ds006171_van/prep.py` rules unchanged (photodiode timing, 0.1–30 Hz zero-phase FIR, bad-channel interpolation, average reference, baseline −200 to 0, ROI p-p 150 µV and VEOG 80 µV rejection over −100 to 400 ms), 128 channels, resampled to 64 Hz. All measures run on 20 PCA components fitted once per subject on every kept trial (all codes, whole epoch, label-blind); r_split uses 10 components per hemisphere, fitted the same way. It reads stimulus codes and the photodiode only, about 30 s per subject, one process. The time of the response event is stored without its identity (124 and 125 treated as one code).

**Trial sets per subject.** n_h = half the kept unseen trials. Each of 20 random halvings gives unseen halves A and B, and n_h randomly drawn seen trials.
- Observed: seen (n_h) vs unseen-B.
- S reference: unseen-A + S plant vs unseen-B.
- J reference: unseen-A + J plant vs unseen-B.
- Reason: all three share the same real noise, counts and pipeline. Unseen-only noise is used because seen residuals carry the signal's own variability (latency-spread review).

**Plants in the sealed run** (built from training folds only):
- S plant: a_i × the subject's seen − unseen difference ERP (channels × time, 12 Hz low-pass), no shift. a_i is gamma, mean 1, CV 0.5.
- J plant: a_i × P × g_w(t − τ_i). P is the difference topography at the projected peak; g_w is a Gaussian of FWHM w; τ_i is drawn from the non-negative deconvolution of the projected difference wave by g_w, so the trial average matches the S plant's projection.
- w = 100 ms is primary; 60 and 150 ms are reported. A cell is undefined if the observed wave is narrower than g_w.

| Measure | Definition | Reason | Independent check |
|---|---|---|---|
| M1 SQ, SPAN | TG (shrinkage LDA, 5-fold, AUC, 20 PCA components, 31 ms steps). SQ = mean(AUC − 0.5) over the 300–600 × 300–600 ms block ÷ its diagonal mean, on the group-mean matrix. The block is report-stage (section 1). SPAN as in the sealed TG-square prereg, anchored at 450 ms. Square = SQ ≥ 0.80 and SPAN ≥ 150 ms. The 200–340 ms block is described, not tested. | There must be a square to audit; thresholds are reused, not chosen here. | Shuffled-label TG gives a square in ≤ 10% of runs. |
| M2 generative gate | SQ of the J reference vs observed SQ. | Asked for by the brief. For a single pattern it is close to arithmetic (the average is matched by construction), so it gates and does not discriminate. | If the J reference is not square in a subject's noise, J is not a candidate there; counted and reported. |
| M3 D (primary) | Project trials on an LDA filter trained on the 300–600 ms mean (training folds). Woody alignment, 3 fixed iterations, lags ±150 ms, 8 Hz low-pass. The template (seen − unseen average, demeaned over 250–700 ms) is iterated on the training folds, re-aligning both classes at each step; the final template is applied label-blind to every held-out trial. G = peak (250–700 ms) of the aligned held-out seen − unseen wave ÷ peak of the unaligned one. D = mean_s(G_obs − G_S) ÷ mean_s(G_J − G_S). | Alignment sharpens a jittered brief component and not a sustained one. Woody also fits noise, so G is read only against the two references that share the noise. | r_split below; and D recomputed with w 60/150 and with a matched-filter (single pass, no iteration) latency estimate. |
| M4 r_split | Correlation of τ̂ from left-hemisphere channels with τ̂ from right-hemisphere channels, seen trials, minus the same in the S reference. | Shows τ̂ carries real latency, not noise alignment. | τ̂ vs response time (Spearman, seen trials); descriptive, since response time is unlimited and screen-locked. |
| M5 ΔSQ | SQ before minus after shifting each trial's components by τ̂ (training trials in-sample, held-out trials label-blind), against both references. D_SQ = (ΔSQ_obs − ΔSQ_S) ÷ (ΔSQ_J − ΔSQ_S). | The TG-level mirror of D, the form the claim is stated in. | Agreement: denominator > 0 and D_SQ > 0.5 for a JITTER call, < 0.5 for a SURVIVES call; otherwise the call is INCONCLUSIVE. |
| M6 ocular | TG block AUC from VEOG + HEOG only; D on the 64 posterior and central channels. | Saccades to the randomised answer positions and post-report blinks fall in this window. | Seen-vs-unseen AUC of VEOG p-p over 250–800 ms. |

- Contrast (seen about 4% higher) can create a difference but not its time structure. Matched Δ ln c is reported; one sensitivity run uses 1:1 caliper pairs (0.01).
- Amplitude variability in the real signal is unknown. D is also computed against references at CV 0, CV 1.0 and 30% signal-absent trials.

## 4. Decision rule
- **Subjects:** kept trials ≥ 60 seen and ≥ 120 unseen. With the 35 re-epoched subjects and kept Gabor trials split at each subject's behavioural hit rate, **exactly 24 qualify** (30 would at ≥ 60 and ≥ 60). The real kept counts can differ by a few trials, so the run may fall below the floor. **Fewer than 24 → not run.**
- **Statistics:** D is a ratio of subject means; 95% CI by bootstrap over subjects (5000), each subject's values averaged over the 20 halvings. Denominator gate: mean(G_J − G_S) must have a CI above 0, else INCONCLUSIVE (method blind).

| Call (checked in this order) | Condition |
|---|---|
| NO SQUARE TO AUDIT | Group SQ < 0.80 or SPAN < 150 ms. |
| INCONCLUSIVE (OCULAR) | EOG-only block AUC CI excludes 0.5 and the posterior-only D gives a different call. |
| EXPLAINED BY JITTER | D CI lower bound ≥ 0.67 at w = 100 ms, in every amplitude variant, the J reference is square, r_split CI > 0, and ΔSQ agrees. Wording: "jitter, paradigm (screen) or neural". |
| SQUARE SURVIVES | D CI upper bound ≤ 0.33 at w = 100 ms in every amplitude variant, and ΔSQ agrees. Wording: "no more sharpening than a jitter-free copy of the average; a brief component of ≤ 100 ms is excluded". The w = 150 ms result is stated beside it. |
| INCONCLUSIVE | Anything else, including variants that disagree. |

- One run. No change to windows, w, thresholds or subjects after sealing.
- A SURVIVES call does not prove a single code: a chain of codes is not tested here (the simulation covered it).

## 5. Label-free kill test (before sealing)
`killtest.py`, on the real re-epoched ds006171 trials, behaviour counts and pseudo-labels only.
- **Pseudo-labels:** Gabor trials split at random into pseudo-seen and pseudo-unseen at each subject's real counts. Real seen signal is then spread equally over both sets as extra noise, which is conservative.
- **Plant (no difference wave is available without labels):** a fixed parietal topography (Gaussian on the scalp centred at Pz) and analytic time courses.
  - S world: plateau 320–600 ms, 40 ms ramps, onset SD 20 ms.
  - J world: Gaussian FWHM 100 ms, latencies drawn so the average equals the S plateau.
  - SJ world: the S plateau with 60 ms onset jitter. This case fooled the earlier coupling test; it must not be called JITTER.
  - NULL world: no plant.
- **Amplitude: 3.2 µV at Pz (plateau mean), label-free, fixed 2026-12-08.**
  - Source: the grand-average Gabor − catch difference at Pz over 320–600 ms is 1.53 µV (30 subjects with ≥ 10 kept catch trials, SD 2.18, dz 0.70). This is stimulus presence, not seen vs unseen. Divided by the pooled behavioural hit rate (0.474) it gives 3.2 µV.
  - The division assumes unseen trials equal catch trials at the P3b. The GitHub reanalysis reports that (t = 0.31, BF10 = 0.2; `ds006171_van/PRIORART.md`, unverified). If unseen trials carry any positive share, the true value is lower, so 3.2 µV is an upper bound.
  - Chosen over a literature value because it comes from these subjects, this montage and this preprocessing, and no opened source gives the µV for this dataset.
  - Between-subject SD: set so that true plus sampling variance gives dz 1.67 (true SD 1.0 µV, sampling SD 1.6 µV at 24 subjects). Half amplitude (1.6 µV, about the undivided Gabor − catch value) is reported, not gating.
- **Plant and space:** the PCA is fitted before planting, so 12–15% of the topography's norm falls outside the 20 components and is lost. That lowers power; it does not help the test pass.
- **Runs:** 100 per world, the full pipeline including reference building. The first 20 runs of S, J, SJ and NULL also compute the TG measures (M1, M2, M5) and get the full call; the other 80 get the call without the TG gates. Both shares must meet the numbers below. The six truth-variant worlds use the standard references only and no TG. The ocular rival is not tested here: pseudo-labels carry no ocular difference.
- **Cost (smoke, 2026-12-08):** about 9 hours on one process, about 4.5 hours on two (`killtest.py full S J SJ NULL` and `killtest.py full` for the rest).

| Requirement | Number |
|---|---|
| S world called SQUARE SURVIVES | ≥ 0.80 |
| J world called EXPLAINED BY JITTER | ≥ 0.80 |
| S called JITTER, J called SURVIVES, SJ called JITTER (each) | ≤ 0.05 |
| NULL called anything but NO SQUARE | ≤ 0.05 |
| Truth at CV 0, CV 1.0, or 30% absent, read with the standard references: wrong calls | ≤ 0.05 |

- **Fallback, fixed now:** any requirement fails → the study is dropped, DESIGN.md is hashed with the drop, and a ledger row is written. No re-cut of thresholds, windows, w or amplitude. If only the w = 60 or 150 ms cells fail they are removed from the report; they were never gating.
- My estimate (count-only, no data): about even odds of passing. The binding limit is single-trial latency precision with about 90 trials per class per halving.

## 6. Prior art (three web searches, 2026-12-08; summaries from search snippets, **unverified** unless marked)
- **King & Dehaene 2014** (TICS): a sustained process gives a square; "temporal jitter in activation onset smoothes the generalization matrix". Jitter is treated as blur, not as a source of false squares. (Quoted in our sealed TG-square prereg from the library copy.)
- **Vidaurre, Myers, Stokes, Nobre & Woolrich 2019** (Cereb Cortex 29:863): trial-to-trial timing variability makes one pattern generalise across time; their HMM decoder (TUDA) lets decoder timing vary by trial. Generic and MEG-based; not a seen/unseen audit.
- **Hutchinson et al. 2026:** square at 200–400 ms in no-report data; a co-author's page lists it as in press at Communications Psychology (unverified). Jitter is raised and judged "unlikely" with no test (from our library reading).
- **Related tools, not opened:** Woody 1967; RIDE (Ouyang et al.); "ADA: a decoding algorithm for temporally-variable brain responses" (Oxford); King, Pescetelli & Dehaene 2016 split TG by fast and slow response times.
- **Is this audit already done?** Partly (four more searches, 2026-12-08, `PRIORART.md`, unverified). Vidaurre 2019 already states, with real MEG data, that sustained generalisation can be an artefact of trial timing variability. One 2024 study applies RIDE latency correction before TG (face priming; no square). A test of the seen-vs-unseen square against planted sustained and jittered worlds on the same noise was **not found**. Forward citations of Vidaurre 2019 and Hutchinson 2026 are still unsearched.
- **Still worth running?** Yes, as a cheap conditional audit: data on disk, about 20 minutes of prep, a kill test that decides. Its value is capped by section 1: report-stage window, not Hutchinson's data, and a J call that cannot exclude the screen.

## 7. Before sealing
1. Done: P3b amplitude (section 5, label-free).
2. Done: screen onset by the label-free catch-trial check (Pre-seal additions).
3. Done: citation search (`PRIORART.md`, summaries only, unverified).
4. `prep_tg.py` and `killtest.py` are drafted and prep is run. Open: the J-world bias and the two items below, then the kill test, `run.py`, Fable pre-seal review.
   - `prep_tg.py` stores no EOG waveform, so M6 (EOG-only TG) cannot run from the saved files. Prep needs VEOG and HEOG added and a re-run.
   - Exactly 24 subjects qualify (section 4).
5. Seal DESIGN.md and the three scripts with `evidence.seal` into `docs/prereg/HASHES.txt`; `run.py` calls `evidence.require_sealed` on each before reading 124/125.

## Pre-seal additions (2026-12-07)
- **Report-screen onset (blocker 3).** The paper's text gives "after a variable period of 250–350 ms" but not whether it runs from Gabor onset or offset; the timing is shown only in a figure. Label-free check: `prep_tg.py screen` averages kept catch trials (31/32: no Gabor shown) at occipital sites. A visual evoked response at 250–450 ms marks the screen onset. That latency is recorded before sealing and fixes the start of the report-stage window.
- **Response time.** `prep_tg.py` stores the response-event time with 124 and 125 merged, so no identity is read.
- **ROI rejection window.** The window is −100..400 ms as written in §3. `ds006171_van/prep.py` applied it over the whole epoch; the window here is stated rather than inherited. VEOG over 400–1000 ms is stored and reported; the rejection rule is unchanged.
- **Screen check result (2026-12-07T19:10Z, label-free; `out/screen.txt`, 31 subjects with ≥ 5 kept catch trials, occipital mean):**
  - From 0 to 330 ms the catch-trial average is flat or slowly negative (−0.3 to −1.0 µV).
  - It turns positive at about 360 ms and peaks at **409 ms (+1.56 µV, SE 0.53)**. A second positivity follows at 565–600 ms (+1.2 µV).
  - With a P1 latency of about 80–100 ms, the screen comes on roughly 300–330 ms after the photodiode. That fits "250–350 ms after Gabor offset" (300–400 ms after onset), smeared by trial-to-trial variation.
  - **Consequence:** visual input from the report screen enters the signal from about 350 ms on. Anything after that is screen-evoked or report-stage, whichever rival wins. The pre-screen part of the late window is about 250–340 ms. Fable to decide before sealing whether the primary SQ block moves earlier, or the audit is stated as report-stage throughout.
- **Re-epoching done:** 35 of 35 subjects (`out/prep_all.log` lists 34; sub-01 was made in an earlier test run).
- **Kill-test smoke and direction check (2026-12-08, label-free, not the kill test).**
  - Smoke (3 subjects, 4 halvings, 2 runs per world): runs end to end in 13 s; nothing can be read from 3 subjects.
  - Direction check with an oversized plant (10 µV, no between-subject spread, 24 subjects, 4 halvings, 2 runs per world): S world D = −0.02 and −0.26 (called SURVIVES both times). J world D = 0.66 [0.50, 0.82] and 0.14 [0.05, 0.83]; other amplitude variants 0.59–0.69 with lower bounds 0.44–0.55 (INCONCLUSIVE both times). r_split 0.21–0.24 in J, 0.03–0.05 in S.
  - Reading: the direction is right, but a true J world gives D near 0.6, not 1, even at three times the planted amplitude: the J reference sharpens more than the planted J world does (G 1.6–1.8 against 1.4). One run also had a subject-level G ratio large enough to move the group value (G_J 4.78). As written, the J requirement (≥ 0.80 called JITTER at a lower bound of 0.67) is unlikely to be met. The cause is not yet identified.
- **J-world bias diagnosed (2026-12-08, label-free, 24 subjects, 3 halvings; scripts were scratch, `killtest.py` unchanged).** An oracle J reference (true topography, true latency law, true amplitude, same unseen-A noise) was compared with the built one.
  - (a) The built J reference does not match the planted world. Its latency SD is about 185–220 ms against 64 ms, with about 40% of the weight outside 300–600 ms, and its topography norm is 1.4 times the true one at 10 µV. The non-negative deconvolution fits noise in the training-fold difference wave. A whitened (LDA) projection with a 3-sample topography did not change this (latency SD 185 ms).
  - (b) At 10 µV the oracle works: G observed 1.42, S reference 0.83, oracle J 1.34 (D 1.16); built J reference 1.7–1.8 (D 0.59–0.66). At 3.2 µV the oracle J reference sharpens no more than the S reference (G 0.75 ± 0.06 against 0.91 ± 0.02 in the J world; 0.90 against 0.90 in the S world), while the built J reference still gives 1.8–2.0 from its noise.
  - (c) No indexing or scaling fault found: observed and reference sets share trial counts, folds, filter and low-pass, and observed equals oracle within error at 10 µV.
  - Reading: at the sourced amplitude (itself an upper bound) Woody alignment on held-out trials cannot separate a brief jittered component from a sustained one, even with perfect references. The limit is single-trial SNR, not a code fault.
