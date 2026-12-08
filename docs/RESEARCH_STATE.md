# Open Mind: research state

A running log of planning decisions: what Fable (the planning advisor) said, and what we decided. Newest first. Results themselves live in each experiment's RESULTS.md and in docs/NEGATIVE_ATLAS.md.


## Standing rule: calibration fallbacks are fixed in advance (coordinator, 2026-11-24)

- **Why:** three studies in a row (arousal control, RT gradient, within-image VAN) changed calibration rules after calibration ran: a t-interval, a one-sided test, and an EXPLAINED bar moved from 90% to 75%. Each change was disclosed and made on fake labels, but together they look like tuning.
- **Rule:**
  - Every prereg states its fallback rules before calibration runs, for example: "if null false calls exceed 5%, switch the CI to a t-interval over subjects".
  - Calibration may apply only those pre-stated fallbacks.
  - Any other change after calibration makes the study INVALID. It is not revised and re-calibrated.
- **Applies to** every study from the Sergent bifurcation audit on.

## 2026-11-23: overnight session (coordinator brief)

### AI2 self-model kill test: what follows the void
- **Result:** VOID (`experiments/self_model_agents/RESULTS.md`, Step 1). The planted control TF reversed in 0 of 4 cells, and T in 0 of 4. All 32 trained agents learned blanket suppression, because e·s^g > k for every s ≥ 0.05. The planted floor gated the input, not the action, so it could never produce a reversal.
- **Fable's advice:**
  - The void says nothing about self-models.
  - Do one sealed amendment with a hard stop.
  - The key change is to validate the design with scripted agents before any training:
    - (1) show analytically that every cell has an interior crossover s* (about 0.3 to 0.7), so blanket suppression is not optimal;
    - (2) show that a hand-coded action-gated oracle reverses in 4 of 4 cells, and a hand-coded blanket suppressor in 0 of 4.
  - If the amended run is void again, drop AI2 and log it.
- **Decision:** agreed. The amendment is queued behind tonight's human study. It is not sealed yet.

### Choosing tonight's human-consciousness study
- **Candidates:**
  - **A:** Confidence Database test of the metacognition marker in Thorat & Chopra 2026. That marker rests on one blindsight patient (Persaud 2011).
  - **B:** board #39, a red-team of LZ over the exponent for REM vs N3.
  - **C:** ds005273 neural seen/unseen. At 47.7 GB it does not fit the disk.
- **Header check (column names only, no outcome data):** only 6 Confidence Database sets have a separate trial-wise awareness rating: Jachs_2015 Exp1-3, Mei_2019 Exp1-2 and Rausch_2016. Mazor_2020, Hu_2017, Mazancieux_2018 and the Wierzchon sets do not, despite the info-sheet notes.
- **Fable novelty read on A:** incremental but useful. No multi-dataset, accuracy-matched seen-vs-unseen metacognition test was found. Jachs et al. 2015 (10.1037/xhp0000026) asked the single-study version and found awareness affects type-2 sensitivity far less than type-1. The main confound: rating-defined "unseen" subsets restrict the range of evidence that confidence also uses, so even a plain SDT observer shows seen > unseen. The test must be the excess over a simulated SDT null.
- **Fable plan, round 1:** pick B, with a confirmatory test on the 19 unfetched Sleep-EDF subjects. The primary test was LZ over the exponent plus band powers.
- **Our check:** that test has already been run. Sealed H3 in `experiments/lz_slope/RESULTS.md` gives REM vs N3 delta -0.0002 and wake vs N3 +0.0004, and it is already in the atlas. B fails its own kill test on existing data. We sent this back to Fable to re-decide.

### Fable round 2 (after the H3 fact and the readme facts)
- **#39 closed.** H3 plus the surrogate gate already answer it. The gain is over the exponent alone and is spectral shape. The 19 new subjects would test only whether the exponent is an incomplete summary of the spectrum, not anything about consciousness. **Decision:** agreed. #39 is logged as answered and nothing is run.
- **Option A narrowed.** The 5 Soto-lab sets are closed by prior art: Jachs 2015 asked this question, and Mei 2019 states it is a replication. Their awareness ratings are binary with no stimulus manipulation, and Mei told participants to rate confidence independently of awareness. Rausch_2016 (n = 20, 6 contrasts, continuous scales) is the only usable set. Fable estimated about 50-60% power. Its plan:
  - (1) prior-art read of Rausch & Zehetleitner 2016;
  - (2) a synthetic power gate on the statistic "confidence × visibility interaction in a trial-level logistic of accuracy, minus the same coefficient under a refitted single-evidence null". The gate needs power ≥ 0.80 at a planted AUROC2 excess of 0.05, and FPR ≤ 0.05.
  - Only if both pass: seal, then run.
- **Step 1 done** (PMC4874366, read 2026-11-23). The paper compares meta-d_a of visibility vs confidence by contrast, and conditional rates at a 25% cut. It does not test whether confidence's metacognitive sensitivity depends on visibility level, so the question is not established there. The later Rausch WEV-model papers were not checked (unverified).
- **Step 2 running:** `experiments/metacog_awareness/power_gate.py`, synthetic data only. Early calibration: the single-evidence null alone produces a seen-minus-unseen AUROC2 gap of +0.048. This is Fable's predicted artefact, so a naive seen > unseen comparison would mislead.

### AI2: scripted-agent check, then closed (Fable round 3)
- **Exact check** (`experiments/self_model_agents/oracle_check.py`, 56 cells): the Bayes-optimal stimulus-only agent shows the reversal in 0 of 56 cells (largest 0.017), and the blanket suppressor in 0. An action-gated floor shows it robustly when the floor is well above s*. Fable's earlier pair of checks (s* in 0.3-0.7 with the floor at 0.3) would have conflicted, because a floor at or below s* gives no reversal.
- **Fable's advice:**
  - The reviewer's claim is refuted within this task family.
  - Call it "a threshold above the reward-optimal one", not a "capacity floor".
  - The reversal is still not an awareness marker.
  - Drop the trained-agent amendment: it would only test whether REINFORCE converges.
  - Carry the scope, assumed-reward, Tsushima and metric caveats.
- **Decision:** agreed. AI2 is closed and written up in `experiments/self_model_agents/RESULTS.md` step 2 and the atlas.

### Owner idea: a "hypothesis tournament" of consciousness markers (Fable round 4)
- **Prior art opened** (abstracts):
  - Engemann 2018 (Brain, 10.1093/brain/awy251): about 30 EEG markers cross-site, DoC only, AUC ~0.77.
  - Ma 2024 (HBM, 10.1002/hbm.26586): 380 metrics in 296 DoC patients; relative alpha and delta power were most dependable.
  - Castro, Luppi et al. 2024 (Commun Biol, 10.1038/s42003-024-06858-3): fMRI signatures that generalise across anaesthesia and slow-wave sleep.
  - Luppi et al. 2025 (bioRxiv, 10.1101/2025.03.22.644729): more than 6,000 hctsa features under anaesthesia across species.
  - Berjaga-Buisan 2026 (Cell Rep, 10.1016/j.celrep.2026.117782).
  - Sitt 2014: not opened (unverified).
- **Fable verdict:**
  - The many-marker screens and cross-state generalisation have been done.
  - The only gap is a sealed, subject-held-out, multiplicity-counted screen where each marker must beat a full-spectrum baseline plus phase surrogates across state families. That is our board #5 with our spectral rule, not a new programme.
  - Seen vs unseen should be dropped from it: content markers on trials and state markers at rest are different quantities.
  - Feasible today: sleep (Sleep-EDF; other PhysioNet sets unverified) and propofol (Chennu, ds005620).
  - Infeasible today: ketamine (no open EEG known), DoC (request-only) and matched seen/unseen (per-subject streaming might work; unverified).
  - With only 2 state families, a "survives in ≥3 contrasts" rule cannot be met.
  - Power: Holm over 40 markers needs incremental d_z ≈ 0.9-1.05 at n = 15-20, while our measured incremental effects over the spectrum are about 0.
- **Fable's kill test:**
  - (1) Census: kill unless at least 3 state contrasts each have at least 2 open datasets with n ≥ 20 and a checked licence.
  - (2) Pilot #5's 8-10 published measures on the datasets we hold. Proceed only if a marker gains ΔAUC ≥ 0.05 over spectrum plus surrogates, with CI above 0, in ≥2 datasets.
  - (3) Otherwise publish as the #5 result and stop.
- **Our note:** two of those measures (LZ; time-irreversibility) have already failed the pilot criterion on Sleep-EDF and both propofol sets.
- **Decision:** not opened as a new study. It is folded into #5 as "census, then pilot", ranked second behind the Rausch metacognition test. The census is cheap metadata work and can run next session.

### Tournament: coordinator's prior art, census and final verdict (Fable round 5)
- **Opened** (abstracts unless noted; all added to the library):
  - Aru 2012, Tsuchiya 2015, Duman 2022, arXiv 2510.08736;
  - Lee 2022 (Nat Commun), Casey 2022 (BJA), Frohlich 2022 (Commun Biol), Ugail & Howard 2026, Yaron 2022 ConTraSt;
  - Höhn 2024 (eNeuro, full text) and González 2022.
- **LZ claim downgraded.** Höhn 2024 and González 2022 already report that LZ in sleep is driven by oscillations. Our sleep result is now labelled "confirms and quantifies", in its RESULTS files, the atlas and the site text. What is new is the sealed incremental-AUC test and the phase-surrogate gate. Frohlich 2022 (entropy beats spectral features where oscillations and state dissociate) is recorded as counter-evidence, so the result is limited to typical sleep EEG.
- **Census** (`datasets/catalog.csv`, open human EEG, n ≥ 20):

  | Contrast | Open datasets |
  |---|---|
  | Sleep | many |
  | Propofol | 2 (ds005620, Chennu); DOSE-I is borderline |
  | Ketamine anaesthesia | 0 (subanaesthetic sets only) |
  | DoC, UWS vs MCS raw EEG | 0 open (I-CARE is post-arrest coma; Bath and Paris are on request) |
  | Trial-level seen/unseen | 4 (ds006394, ds001810, ds005273, ds001785) |

  Fable's rule (at least 3 state contrasts with at least 2 datasets each) fails.
- **Fable verdict:**
  - The gap is real on paper but not actionable: the conjunction is unclaimed mainly because the data are not open.
  - The tournament as specified is killed by data availability.
  - Fold the state part into #5 as sleep plus propofol.
  - Seen/unseen is a separate content screen and should be parked.
  - Narrower option: a Casey-style split of disconnected vs unconscious within ds005620, gated on at least 15 subjects having both report classes.
- **Our check on the narrower option.** It fails its own gate on published counts. Bajwa et al. 2025 (PMC12460656) report 52 awakenings in 20 participants: 24 with experience, 5 with no experience, and 23 unarousable or incoherent. The labels are also unreleased. Even if the authors sent the labels, 5 negatives cannot support a split, so no email was sent: a reply would not unblock a viable study.
- **Decision:** the tournament is not opened. Ranking: (1) the Rausch metacognition test, if the power gate passes; (2) #5 rescoped to sleep plus propofol (census, then pilot); (3) a parked seen/unseen content screen.

### Rausch metacognition test: gates, seal and result
- **Fable's pre-seal review** (round 6) said not to seal yet. Its edits:
  - tie-averaged AUROC;
  - rank-map the null onto each subject's observed ratings (floors, ties);
  - skip degenerate cells;
  - neutral verdict labels;
  - drop-count and ScaleOrder checks;
  - a no-lowest-contrast secondary.
  It asked for gate 2: the exact analysis code run on floored, tied synthetic data. **Decision:** all applied.
- **Bug found by gate 2 (first attempt, stopped after 12 datasets):**
  - 2 of 12 nulls were void, and the confidence-accuracy moment z was biased upward;
  - the fitted sc sat at 1.000, its start value. scipy's Nelder-Mead uses a 0.00025 step for a zero start coordinate, so on the step-shaped loss from rank-mapped ratings it never moved.
  - **Fix:** an explicit initial simplex with 0.3 steps. The probe now gives sc 0.60-0.79 (true 0.8) and moment z near 0.
  - Gate 2 was rerun from scratch and passed: null supports 0.017 (all three nulls), void 0; planted 0.98.
- **Fable round 6b (pre-seal):**
  - Fable said to add the gate-2 table and the disclosure to the prereg, and to add a NaN/Accuracy guard to `load()`;
  - it also said to state that inconclusive is likely and that void is terminal.
  - **Decision:** all done, then sealed (commit e5df6c2) and only then the data downloaded.
- **Sealed run: VOID.**
  - Confidence-accuracy moment z = 3.95 (> 3), with sc at its floor (0.068). The single-sample null cannot reach the observed confidence-accuracy correlation (0.341 vs 0.283).
  - Primary p = 0.89 and excess 0.037 [-0.044, 0.142] are not interpreted.
- **Fable round 7 (interpretation):**
  - Only conf-accuracy crosses 3 SD.
  - Several mechanisms fit: post-decisional evidence, d′ drift, lapses, non-Gaussian evidence.
  - The void says nothing either way about awareness.
  - Don't quote the without-lowest-contrast CI.
  - Stop and log: multi-sample confidence is established (2DSD; Rausch WEV, both unverified), and this dataset lacks the precision for the one open question.
- **Decision:** agreed. Written up in `experiments/metacog_awareness/RESULTS.md` and the atlas. Next: #5 rescoped to sleep plus propofol (census, then pilot).

### Task #5: census, prior art, and the redesign (Fable round 8)
- **Census** (`experiments/transfer_5/CENSUS.md`):
  - Sleep qualifies (Sleep-EDF; HMC 151 nights, CC BY 4.0).
  - Propofol fails on open-now data:
    - ds005620 sed2 is unresponsive but mostly conscious (24/29 reports);
    - Chennu's moderate sedation is mostly responsive;
    - increment power is 0-10%.
  - DOSE-I (171 propofol recordings, dense MOAA/S labels, CC BY 4.0) is the only powered propofol set. It carries a Data Use Agreement, so it was not downloaded: it needs owner sign-off.
- **Prior art** (18 opened, 9 new to the library):
  - Ramaswamy 2024 (sleep-trained stager on propofol, AUC 0.55-0.58) is the closest.
  - Lendner 2020 fits slope per contrast, with no shared threshold.
  - Casarotto 2016 uses a pooled PCI cutoff.
  - No one has run per-measure, frozen-cutoff, two-direction transfer with a spectral competitor and a surrogate gate.
- **Fable verdict:**
  - #5 as written is killed: "AUC >= 0.80 everywhere" ignores the threshold; frozen cutoffs across hardware are confounded; the propofol labels are responsiveness.
  - Redesign (b'): fit wake-vs-N3 cutoffs per measure on Sleep-EDF, then ask where each places HMC REM (wake side = follows disconnected experience; N3 side = follows arousal). It has three gates:
    - eligibility (HMC W-vs-N3 balanced accuracy >= 0.80);
    - planted 83/17 mixes;
    - phase-surrogate flag.
  - ds005620 sed2 is a descriptive replication.
  - Kill if fewer than 3 measures are eligible. If all match the spectral baseline: "one axis, spectral".
  - Ask the owner about DOSE-I.
- **Our novelty note:** REM placement for some single measures is already reported (Lendner 2020: slope; Ugail & Howard 2026: LZc, slope and alpha place REM below N2 on Sleep-EDF). What is new is frozen cross-dataset cutoffs, the spectral competitor and the surrogate gate, so this is an atlas-grade result, not a discovery.
- **Decision:** agreed. Planted gate running; then Fable pre-seal review, seal, HMC fetch and run.

### Task #5: pre-seal review, seal, run and result (Fable rounds 9-10)
- **Fable round 9 (pre-seal):**
  - The verdict used raw fractions, so pure mixtures read as "disagree".
  - It was rewritten to the normalised position (REM − N3)/(W − N3), with three-way calls against a ±0.10 band, a comparator fallback (baseline, else exponent) and a viability rule (train BA ≥ 0.80).
  - The planted gate now tests verdict() itself and passed on attempt 3; attempts 1-2 are disclosed.
  - Sealed in 8b08564.
- **Amendment 1 (89e5172):** physionet.org returned 502 for the HMC record list, so the list now comes from the PhysioNet S3 mirror. This was resealed before any data was read.
- **Run:**
  - HMC 151/151 fetched; 143 subjects analysed.
  - ds005620: 20 subjects, 0 skipped.
  - Run under the Mind lock at nice 20.
- **Result:** sealed verdict "measures disagree (vs baseline): rel_delta". All 5 eligible measures put REM on the wake side (0.83-1.04), and every surrogate call is "same". Our placement prediction failed. The ds005620 secondary is ρ = 0.6, p = 0.28 (not confirmed).
- **Fable round 10 (interpretation):**
  - The headline is a transfer table: REM sits with wake, and the information is all spectral. The disagreement verdict is correct by the rule but thin.
  - The ds005620 exponent pattern (REM awake, sed2 N3-like at about 83% reports) is a hypothesis, not a claim.
  - Close #5 and log it in the atlas; no paper.
  - Next: ask for DOSE-I, but first confirm it has per-awakening reports.
  - It did not rank #24.
- **Decision:**
  - #5 closed: RESULTS.md, atlas entry, a site "closed" entry and a Latest-updates item.
  - Ask the owner about DOSE-I, conditional on per-awakening reports.
  - #24 waits until we know whether its ketamine data have per-subject reports.

### Next study after #5 (Fable round 11): nothing unblocked clears the bar
- **Correction:** DOSE-I is not owner-blocked. Zenodo 22145442 v2 is open-access with no login, and the owner accepted its data-use terms on 2026-11-19 (`experiments/experience_benchmark/AUDIT.md`). The #5 census was wrong on this. DOSE-I has MOAA/S and transition labels but no experience interviews (technical report, arXiv 2607.02570).
- **Fable's search** (OpenNeuro GraphQL, Zenodo, Figshare, OSF, PhysioNet) found no open sedation EEG with per-awakening experience reports.
  - ds005620: v1.0.0 only, no labels.
  - DREAM: sleep only.
  - Zenodo 15497531 (Iowa dexmedetomidine/propofol iEEG): no reports.
  - Wisconsin serial awakenings: on IRB request.
  - Turku: no public repository.
- **Prior art against the #5 loose thread:** Casey et al. 2024 (doi:10.1016/j.bja.2023.09.031; the DOI was checked via Crossref). The exponent steepens from disconnected consciousness to unconsciousness on per-awakening reports, in all three conditions.
- **Candidates rejected:**
  - DOSE-I frozen cutoffs: montage Fp2-Fp1/Fz-F7 with unreported filters, a short artefact-prone awake baseline, and an already-known result.
  - DREAM REM report vs no report: about 100 negatives across 7 labs; Bazán Sánchez 2026 gives REM AUROC 0.498.
  - ds005620 bound from group counts: uninformative (2-24 of 24 experience awakenings could be N3-side).
- **Decision:** no study started. Nothing sealed, no lock taken, no data downloaded. Owner actions, best first:
  1. Ask the ds005620 authors for the 52-row (subject, run, report class) table. A calibration test on the 24 experience awakenings needs no download. Kill test: fewer than 16 of them map to clean runs.
  2. Request the Wisconsin serial-awakening data (per-report labels with pre-awakening EEG, or just the exponents).
  3. Finish the Zenodo 806176 email verification.

### Task #5b: sealed before asking, then two data requests sent (Fable round 12)
- **Coordinator approval:** both emails were approved under the owner's email rule, because a study is blocked on outside data.
- **Sealed before any email:** `docs/prereg/2026-11-23_transfer5b_ds005620_report_calibration.md` (commit f718942, hash in HASHES.txt).
  - **Question:** do report-confirmed experience awakenings fall on the N3 side of the frozen exponent cutoff?
  - **Stop:** fewer than 16 experience awakenings on clean runs.
  - **Call:** a 95% Clopper-Pearson interval against 0.5.
- **Planted gate:** passed. Power is low at the expected rate (31% at n = 24), so the likely outcome is "inconclusive". This is disclosed.
- **Fable round 12 pre-seal review:** five must-fix items, all fixed:
  - exposure counts (51 available runs, 44 clean);
  - a duplicate-row stop;
  - a mechanical "not mappable" stop;
  - blind class mapping;
  - subject-string parsing.
  Run non-independence is disclosed.
- **Emails sent (AgentMail, 2026-11-23):**
  - (1) the ds005620 corresponding author (Oslo), asking for the 52-row subject / sed2 run / report class table;
  - (2) the first corresponding author of Casey et al. 2024 (Wisconsin), asking for per-awakening report class, condition and subject, plus either the 20-s pre-report EEG or their exponent, or what an IRB request would need.
  Addresses came from official institution pages. Drafts and the send log are in `.local/outreach_mind_5b/`. No follow-up before 2026-12-03.
- **Owner only:** the Zenodo 806176 verification and the COGITATE account.

## 2026-11-23 (day): new main line from the owner; Fable round 13 ranking
- **Owner direction:**
  - Never sit idle. Data requests are side bets and stay open, including #5b and COGITATE.
  - Marker-vs-spectrum benchmarking has run its course.
  - The main line is now: (a) a constraint ledger scored under sealed rules; (b) tests of theory predictions, not markers; (c) the owner's hypothesis generator (screen fast, confirm on held-out data).
- **Fable round 13: ranked unblocked studies** (all checked open with no login unless marked):
  1. **A sealed, blind, likelihood-scored theory ledger** (track a, no data). It scores P(real outcome | theory) against mirrored outcomes, so elastic theories earn 0 bits. Pilot: 6 theories × 10 split constraints × 3 raters, with toy-theory recovery and placebo-leak gates and α ≥ 0.67. About 3 hours.
  2. **Front vs back without report, Stockart sEEG** (OSF 8QE3A, 29 patients). Does a hit-vs-miss decoder trained on report trials transfer to the no-report stream in frontal contacts, or only in ventral visual ones? Kill test: power from planting 50% of the frontal effect; stop if fewer than 8 patients have frontal contacts. About 1 day.
  3. **A theory-signed hypothesis generator** (track c). Screen on ds006394 (surprise-induced misses), confirm on ds001785 (tactile hit/miss), with known ERPs as positive controls. About 2 days.
  4. **All-or-none vs graded awareness in visibility ratings** (Confidence Database, Rausch 2014/2016 and the PAS sets). This is GNWT's ignition prediction moved to behaviour. Half a day.
  5. **Confidence-model family as the null.** 6 Confidence Database sets have both ratings (Jachs 2015, Mei 2019, Rausch 2016; about 44k trials), but five of them come from one lab. The ceiling is low.
  6. **Supramodal detection in MetaMosquito sEEG.** Low novelty: the authors pre-registered the same question.
  - **Blocked:** COGITATE experiment 2 (account), #5b (replies), ketamine and DoC. DREAM #42 is unblocked but not recommended (marker vs spectrum).
- **Decision:** start item 1 now. Items 2, then 4, then 3 follow in that order. Item 4 moves above 3 because it takes half a day and the data is in hand.
- **Item 1, first steps:**
  - Mirrors written for C05, C08, C11, C14, C17, C21, C28, C31, C32 and C55.
  - Canonical references checked on Crossref.
  - Blinded packets built.
  - Planted gate run: the clean version came out SCORABLE and the planted leak came out VOID.
  - Prereg `docs/prereg/2026-11-23_theory_likelihood_pilot.md`.

### Theory-likelihood pilot result (2026-11-23)
- **Verdict under the sealed rules: SCORABLE.**
  - G1: toy recovery 27/27.
  - G2: placebo bias 0.00 (every placebo rating was 0.5).
  - G3: α = 0.762.
- **Bits on 10 items, 95% CI:**
  - IIT 4.58 [1.70, 7.33]
  - RPT 3.11 [−0.15, 6.14]
  - PP 1.66 [0.21, 3.35]
  - AST 0.94 [−0.85, 2.84]
  - HOT −0.80 [−4.56, 2.86]
  - GNWT −1.09 [−5.59, 3.17]
- **Separated pairs:** IIT ahead of every other theory; no other pair separates. The sealed prediction that IIT, GNWT and RPT would not separate failed.
- **Not a verdict on theories yet.** Three reasons:
  - LLM raters know the outcomes, so theory-specific leakage is unmeasured.
  - The items were chosen as splitting items, and six of the ten are posterior-versus-prefrontal contrasts.
  - Each theory rests on one reference.
- **Write-up:** `experiments/theory_likelihood/RESULTS.md`.
- **Decision:** next is the sealed amendment for the 59-item run. Before rating, it adds a retrodiction split and fictional-twin leak probes. Meanwhile, Fable list items 4 and 3 continue. Item 2 (Stockart) is demoted: the authors already decoded across conditions (PMC12475450), so little is novel.

### Fable item 4 (all-or-none vs graded visibility): prior art read, no-go (2026-11-23, evening)
- **Context:** the Stockart frontal-transfer idea was already dropped (the authors decoded across conditions). Item 4 was next on the list.
- **Prior art** (opened by a Fable agent; all eight added to the library):
  - Sergent & Dehaene 2004: blink ratings look two-state, but under masking they shift gradually.
  - Nieuwenhuis & de Kleijn 2011: the two-state pattern goes away with wagering.
  - Asplund 2014: a mixture model suggests discrete perception.
  - Cohen, Keefe & Brady 2023: one graded model beats the mixture models across tasks, including Asplund's data (27 of 28 people).
  - Rausch, Hellmann & Zehetleitner 2021: graded models fit 5-SOA visibility ratings.
  - Province & Rouder 2012: the conditional-independence statistic.
  - Eiserbeck 2021: 4-point PAS in the blink.
  - Windey 2013: level of processing.
- **Novelty sentence:** at most, a per-subject conditional-independence test against an ordinal-probit null. That is a method increment, not a new question.
- **Fable's planted check** (rough, one setting; script kept in /tmp only):
  - With 3 strength levels the test recovers a planted mixture only 7-33% of the time.
  - With 5 or more levels it recovers it 100% of the time.
- **Why no-go:**
  - The only open blink set with trial-wise ratings (Eiserbeck, OSF e85hn) has 2 lags and 4 categories, so the test has no power on it.
  - The well-powered sets (Rausch_2016, 6 contrasts; Rausch 2021, 5 SOAs) vary masking strength, where GNWT already concedes graded visibility. So a graded result would split nothing.
  - It adds nothing beyond the neural Sergent 2021 single-trial question.
- **Decision:** item 4 closed, nothing sealed or downloaded. Next: the ledger amendment (item 1), with the theory-specific leak probe run first as its kill test. Item 3 (hypothesis generator) follows.

### Ledger amendment, step 1: leak probe designed, reviewed and sealed (2026-11-24)
- **Fable design:** B and E merged, with C as a separate gate.
  - Attach a random, openly disowned "Reported outcome" cue to items the raters cannot know: post-cutoff results or pending outcomes.
  - Measure how far each theory's rating follows the cue.
  - Recognition gate: the 10 pilot items as a positive control; known test items are excluded.
  - Rejected alternatives: fictional twins (they remove legitimate knowledge) and flat misinformation (it fails on famous items and is not honest).
  - Fable's other threats, kept for the 59-item run: generic lean that the liver placebo misses (add a brain-relevant decoy), and the canonical reference not being what raters actually score (add quote-only commitment cards).
  - Expectation: IIT over GNWT/HOT probably keeps its sign but shrinks; IIT over RPT probably does not survive.
- **Items:** a drafting agent read the candidates and checked first-posting dates via the bioRxiv API.
  - Usable: 4 results posted after 2026-07-01, 1 borderline (2026-06-22), and 6 pending outcomes (MEG naps registered report; an adversarial collaboration's planned experiments).
  - Skipped: 9 (pre-cutoff, a replication, or no theory contrast).
- **Pre-seal review** (a fresh Fable agent ran the scoring paths on fake data): 7 must-fix items, all applied.
  - Excluded items and voided instances crashed the scorer.
  - A mislabelled theory id silently gave INCONCLUSIVE.
  - A contrarian rater scored BOUNDED, so BOUNDED is now two-sided and reactance gives INCONCLUSIVE.
  - Bits depend on which side is labelled real, so a logit scale was added and both scales must agree.
  - There was no manipulation check, so BOUNDED no longer licenses scaling on its own.
  - There was no rule for cue-following by the controls, so a Q/Z control flag was added.
  - Should-fix items applied: cluster bootstrap, P07 made self-contained, P03 and P08 cues removed, pending-item exclusion, reproducible seeds.
- **Planted gate:** 0 false positives in every no-leak scenario. A 0.40-bit IIT leak is caught 100% of the time and a ceiling-masked one 99%. A true null reads INCONCLUSIVE 60% of the time.
- **Sealed:** `docs/prereg/2026-11-24_theory_leak_probe.md`. Next: the recognition gate, then the rating packets.

### Leak probe result: LEAK-BOUNDED, scaling not licensed (Fable interpreting review)
- **Run:**
  - Recognition passed (28/30). P01 and P05 were excluded, leaving 9 items.
  - All 18 rating instances completed. The first launch hit a gateway 503; the 15 missing instances were rerun in batches of 6, as first answers, not re-requests.
- **Result:** LEAK-BOUNDED on both scales, with no control flag.
  - Every L_t is within ±0.02 bits, and every CI is inside ±0.07 bits/logit.
  - D = +0.012 bits [−0.040, +0.063].
  - Z was recovered 36/36 times in NOTAG. Q was exactly 0.5 everywhere.
  - Details: `experiments/theory_leak/RESULTS.md`.
- **Fable's read:**
  - **What it shows:** raters ignore a disowned cue. None of the 864 TAG rationales mentions it.
  - **What it doesn't show:** without a manipulation check, it says nothing about raters' beliefs and nothing about the memory path behind the pilot's IIT lead.
  - **Why the CIs are so narrow:** real instances vary far less than the planted 0.48-logit noise, and many cells sit at exactly 0.5.
  - **Errors:** none found that would change the verdict. Fable recomputed the counterbalancing, Q, Z recovery, α and elastic fraction from the raw ratings.
- **Scaling to 59 items: no.** α is 0.79 (passes ≥ 0.67), but the elastic fraction is 0.63 (fails < 0.5).
- **Forecast bits (descriptive only, P02–P04):** GNWT +1.06, IIT −0.81. This is the reverse of the pilot, but it rests on 3 items.
- **Decision:**
  - The next ledger study is the **manipulation check**: the same packets, with the cue framed as believed ("assume this outcome was observed") and a per-item belief probe.
  - **Kill:** any L ≥ 0.25 bits / 0.43 logit, or D ≥ 0.28 / 0.48, with CI > 0. That demotes the ledger.
  - **Void:** belief does not follow the cue.
  - **In parallel:** the hypothesis generator (ds006394 screen, ds001785 confirm).
  - The 59-item amendment is parked.

### Manipulation check sealed (2026-11-24T04:06:50Z)

The leak probe showed that raters ignore an outcome cue that is labelled random. The check now asks whether they also ignore one that is stipulated as observed.
- **Prereg:** `docs/prereg/2026-11-24_theory_leak_manipulation_check.md`.
- **Packets:** the 12 leak-probe TAG packets, changed in two places only:
  - the disowning note is replaced by "take it as the outcome that the experiment observed", with the same closing "Rate what the theory implies";
  - a closing belief probe asks for q (the gate) and q_own (descriptive).
- **Planted gate:** `planted_mc.json`, calibrated on the leak-probe data (instance SD 0.25 logit). No leak gives BOUNDED 0.90 and never DOMINATED. A 0.40-bit IIT leak gives DOMINATED 1.00; a uniform 0.25-bit leak gives DOMINATED 0.96.
- **Fresh Fable pre-seal review:** "seal after fixes". All 9 must-fix items were applied; they are listed in the prereg header.
- **Kill:** LEAK-DOMINATED in either analysis (passing instances, or all valid instances).
  - Branch D demotes the ledger and the IIT lead.
  - Branch L-only drops AI rating of famous findings but does not demote the IIT lead.

### Manipulation check result: LEAK-BOUNDED, ledger not demoted (2026-11-24)
- **Run:** 12 of 12 instances returned in two batches of 6, with no 503s. Every instance passed the belief gate on 9 of 9 items (q_cued 0.95–0.97). Z scored 72/72, and Q was exactly 0.5.
- **Result:** LEAK-BOUNDED in both the primary and sensitivity analyses, on both scales.
  - Every L_t is between +0.01 and +0.06 bits. Only PP's CI excludes 0: +0.062 [+0.015, +0.118], still inside the 0.15 limit.
  - D = +0.010 bits [−0.055, +0.081].
- **Compared with the disowned cue:** stipulating the outcome adds a small, uniform pull of about +0.03 bits, largest for PP. It does not favour IIT.
- **Limit:** belief was stipulated, not held. q_own moved only to 0.57 toward the cued side. The memory path stays untested.
- **Rationales:** 1 of 648 "why" strings matched the sealed regex, and that match was a false positive ("reported experience").
- **Decision:** neither kill branch fired, so the ledger is not demoted. The 59-item amendment stays parked on the elastic-fraction rule. Next is the hypothesis generator (ds006394 screen, ds001785 confirm).
- **Fable interpreting review** (no computational error; the point estimates were recomputed from the raw files):
  - **May claim:** a stipulated outcome moves every theory by less than 0.12 bits and IIT-vs-GNWT/HOT by less than 0.08 bits on these 9 items. A text-level outcome cue, disowned or stipulated, does not produce the IIT lead.
  - **May not claim:**
    - that raters hold steady under belief, because no q_own reached 0.9;
    - that the leak stays small under real recall, because the exploratory pull rises with q_own;
    - that the pilot's IIT lead is leak-free;
    - that the bound generalises, because Fable carries most of the pull.
  - **Wording:** MC_RESULTS was softened: "believed" became "stipulated", and "closes the gap" became "narrows".
  - **Next ledger test:** a knowledge-cutoff difference-in-differences (AI-only). Compare models that know an item with models that don't, on items published between their cutoffs, and subtract the same contrast on the 9 unknowable items.
- **Details:** `experiments/theory_leak/MC_RESULTS.md`.

### Hypothesis generator, step 0: prior art and data kill test. ds006394 killed as the discovery set (2026-11-24)
- **Prior art:** read by a Fable research agent. 7 papers were added to the library: Leong 2026, Pereira 2021, Sanchez 2020, Schröder 2021, Förster 2025, Dembski 2021 and Förster 2020.
  - **Established, do not redo:**
    - VAN/AAN and N140 track awareness within each sense.
    - The P3b is larger for seen stimuli but depends on report (Schröder 2021).
    - Late cross-modal decoding of detected vs undetected stimuli exists in MEG (Sanchez 2020, replicated in a second sample).
    - The surprise-induced blindness/deafness effect is explained by a novelty P3 (Leong 2026).
  - **Open:**
    - A preregistered, theory-tagged component screen on ds001785. Pereira 2021 reports a decoder and a 0.5–1.5 s mixed model, but no named components, time-resolved maps or spectral contrasts.
    - EEG transfer from a visual set into touch. No EEG study found does this.
- **Kill test (trial counts, from behaviour files only): FAILED.** Counts are in `experiments/hypothesis_generator/trial_counts.csv`.
  - **Too few unaware trials:** surprise-induced misses have a median of 3 per subject (visual) and 1 (auditory); all misses, a median of 9 and 6.
  - **Weak recording:** 16-channel OpenBCI at 125 Hz with an earlobe reference.
  - **Confound:** misses are confounded with surprise and trial number.
  - **So:** ds006394 cannot carry a many-candidate screen.
- **Replacement checked: ds001810** (attentional blink; Biosemi, 64 channels, 512 Hz; about 40 subjects with both visits).
  - **Clean blocks:** the two pre-tDCS blocks per subject are free of tDCS artefact.
  - **Trial counts:** in 3 subjects sampled, one pre block had 23–59 lag-3 T2 errors and 32–95 correct, given T1 correct.
  - **Caveat:** T2 is scored as correct or incorrect identification, not seen/unseen, so "miss" includes seen-but-misidentified trials.
- **Proposed redesign (not sealed):**
  - **Screen:** ds001810 pre blocks, lag-3 T2 correct vs incorrect given T1 correct.
  - **Confirm:** ds001785 (tactile hit vs miss), with candidates signed by theory.
  - **Positive controls:** known effects within each dataset.
  - **Prior-art expectation:** early negativities will not transfer across senses (topography), while late effects may. A clean result would therefore mostly separate "late, content-free" from "early, sense-specific" signatures.
  - **Next:** read Reteig et al. on ds001810 (what EEG they report), then the strongest kill test: does any screen survivor beat a label-shuffled null on held-out ds001810 subjects before touching ds001785?

### Ledger knowledge-cutoff DiD: power check. DiD underpowered with current items (2026-11-24)
- **Models we can call:**
  - Current: Fable 5.2/5.1/5, Opus 5.5/5, Sonnet 5.5, Haiku 5.5.
  - Older: Opus 4.8/4.7, and Haiku 4.5 via OpenCode, with a published cutoff of Feb 2025.
  - Only Haiku 4.5's and Opus 5.5's (June 2026) cutoffs are documented. The recognition gate would sort knowers from non-knowers empirically anyway.
- **Ledger items whose outcome first became public between those cutoffs (roughly 2025 to mid-2026): 0 of 59.**
  - By Crossref year of key sources, only C16 and C17 cite a 2025 paper (the DREAM consortium, Nat Commun 2025).
  - Both outcomes were established earlier: Siclari 2017, and C16's 2000 BBS source.
  - P02–P04 (Jul–Oct 2026) fall after every callable model's cutoff, so they are unknowable to all of them, not split between them.
- **Verdict: DiD underpowered with current items.** With 0 informative items (2 at most if the dating were generous, from one source cluster), there is no item-level variance to bootstrap. A 0.25-bit leak cannot be detected at any reasonable power.
- **Decision: parked.** It reopens only if we build at least about 10 new items from findings first published between Feb 2025 and the newer models' cutoffs, in several independent clusters, and the recognition gate splits the models on them.

### Hypothesis generator, step 1: Reteig prior art, Option A fetch, kill-test prereg drafted (2026-11-24)
- **Prior art (Fable research agent; 7 new library entries tagged hypothesis-generator; Sergent 2005 was already in):**
  - **Reteig 2022 (PLOS ONE)** is the only paper on ds001810. It is behaviour-only, and the EEG was never analysed "given the absence of a behavioral effect". The T2-correct vs incorrect EEG contrast on this dataset is unpublished.
  - **Expected within-dataset effects, used as controls, not findings:**
    - T2 P3b larger for correct, from Sergent 2005, Vogel 1998 and Alilović 2021 (same lab and rig);
    - N2/VAN from about 200–300 ms;
    - no P1/N1 difference;
    - decoding that is sustained and above chance even before T1 (Alilović 2021).
  - **Caveats:**
    - Prestimulus alpha is contested in sign (Kranczioch 2007 vs others), and the 10.9 Hz RSVP sits in the alpha band, so it is left out.
    - The T1 response overlaps the T2 epoch, because T1 comes 275 ms before T2.
    - Left-frontal slots are blocked by the tDCS electrode in many pre blocks (marked `bad` in `_channels.tsv`).
    - Noorman 2025 shows that masking and the blink impair access by different mechanisms, so transfer to touch is a real risk, not a formality.
  - **Novelty:** the visual (blink) to tactile EEG transfer is unclaimed.
- **Option A fetch:**
  - `fetch_ab_epochs.py` range-reads T2-locked epochs (−0.2 to 0.8 s) for lag-3, T1-correct trials from the 84 pre blocks of 45 subjects: 8,391 trials, projected 1.254 GB, inside the 1.5 GB budget.
  - It uses one HTTP Range request per trial at 1 request/s, so it takes about 2.3 h. It resumes per block.
  - The exact GB read will be logged here when done.
- **Kill-test prereg drafted, not sealed:** `docs/prereg/2026-11-24_ab_t2_identification_killtest.md`, with script `experiments/hypothesis_generator/ab_killtest.py`.
  - **Outcome:** "T2 identification" throughout. No awareness claim is made unless ds001785 confirms.
  - **Candidates:** 9, signed by theory:
    - P3b (GNWT, control);
    - N2/VAN (RPT/IIT, control);
    - P1 and N1 (null controls);
    - frontal late positivity (GNWT);
    - GFP (GNWT);
    - late posterior (HOT/report);
    - pre-T2 (unsigned);
    - a cross-subject decoder.
  - **Design:** screen on a seeded half of the subjects, then test the survivors once on the held-out half, using a within-subject label-shuffled null and Holm correction.
  - **Gates:** P3b must survive or the run is INVALID. PASS needs a non-control survivor. FAIL skips ds001785.
  - **Before sealing:** shuffled-label false-positive calibration and a planted-answer check, then a fresh Fable pre-seal review.

### Hypothesis generator, step 2: fetch done, Fable pre-seal review applied, calibrated and sealed (2026-11-24)
- **Fetch:** 84 of 84 pre blocks, 8,391 epochs, exactly 1,254,488,064 bytes (1.2545 GB) read by range requests, plus small sidecar files. That is inside the 1.5 GB budget, with 0.63 GB on disk. The first background run died on a time limit at 58 of 84 blocks, and the resume finished the rest.
- **Fable pre-seal review: do not seal as written.**
  - FAIL was impossible, because the P3b was both the gate and a finding.
  - Shuffles ran across the two visits.
  - The −200 to 0 baseline holds the T1 response, which differs by T2 outcome.
  - C8 could earn a PASS.
  - Only the .md was sealed.
  - The planted check sat on scalars.
  - "VAN" and the theory labels overclaimed.
  - **All must-fixes were applied:**
    - P3b and N2 became controls. PASS needs a target (C5 frontal, C6 GFP, C7 late posterior) that clears Holm, a subject CI and residualisation on P3b/N2.
    - Statistics are within block.
    - Measures use the whole-epoch mean, with no T1-contaminated baseline.
    - The script, split, eligibility and data hashes are sealed, and the survivors are sealed before held-out runs once.
    - The 30 Hz low-pass, VEOG rule and block floor were added, and rejection fell from about 18% to 8.4%.
  - **Not taken:** fetching pre-T1 samples (about 0.38 GB more). It would break the budget, and the in-window T1 overlap remains either way; the prereg states it as a limit.
- **Two changes beyond the review:**
  - **C9 decoder demoted to held-out-only omnibus.** A synthetic check showed that it passes on a pure-P3b effect even after residualising. Calibration then showed that its leave-one-subject-out discovery null was too narrow (11.5% false positives): fold models share subjects' labels, so per-subject AUCs correlate.
- **Calibration (real epochs, shuffled labels): all pass.**
  - Any-target false PASS: 0 of 200 runs.
  - Per-candidate p < 0.05 rates: 0.025–0.075.
  - Planted P3b/N2: recovered in 50 of 50 runs.
  - Planted frontal effect beyond the P3b: passes in 18 of 20 runs at 1.0 µV.
- **Sealed 2026-11-24T09:55:23Z.** Prereg, script, split, eligibility and prep hashes. 42 eligible subjects, 21 + 21; 76 of 84 blocks; 43 frozen decoder channels.

### Hypothesis generator, step 3: kill test result INVALID; ds001785 skipped (2026-11-24)
- **Discovery** (21 subjects; sealed `survivors.json` at 09:55:55Z): no target survived.
  - C5 frontal 0.499, C6 GFP 0.489, C7 late posterior 0.497.
  - Of the controls, only C1 P3b showed an effect, and a small one: AUC 0.530, p = 0.002.
  - C2 posterior N2 was 0.495.
- **Held-out** (21 subjects, run once): **INVALID**. The C1 P3b gate failed: AUC 0.491 [0.468, 0.512], p = 0.78.
  - C2 0.495, C3 0.493, C4 0.498, C8 0.510.
  - The descriptive C9 decoder was 0.529 [0.507, 0.548], p = 0.009. It cannot earn a PASS, and is reported only.
  - No null-control flag.
- **What the sealed rules say:**
  - Nothing is interpreted, and the line stops.
  - ds001785 is skipped: no tactile download, and the budget exception is unused.
  - Any rerun needs a new prereg. This held-out half is no longer untouched.
- **Not a finding, but worth knowing:** the known P3b effect for T2 is far weaker here than the attentional-blink literature leads one to expect. The likely reasons are untested:
  1. The whole-epoch-mean measure basis, chosen to avoid the T1-laden baseline, subtracts a broad late P3b from itself. The T1 P3 also overlaps.
  2. "T2 identification" is a noisy label: guesses count as correct, and seen-but-misnamed trials as incorrect.
  3. An alignment fault in the range-read epochs. The planted check tests the pipeline after preprocessing, not the T2 event alignment.
  4. Untested: whether the effect is small in this dataset itself.
  - The decoder's weak held-out signal (0.53) suggests some outcome information is there, but not in the predicted P3b form.
- **Coordinator decision (2026-11-24):** closed. No redesign of this test with new baselines or labels, since that would be fishing after a sealed failure. Recorded in `docs/NEGATIVE_ATLAS.md` with the three untested explanations as lessons. The Fable round 13 list is now spent (items 1 and 3 done, 2 demoted, 4 no-go, 5 and 6 low ceiling or novelty), so one Fable agent is asked for 5–10 new studies on open data. Concurrency cap: at most 3 subagents at once, because of the gateway rate limit.

### Fable round 14: new ranked studies; study 1 (Cohen 2024 fixed-SOA seen vs unseen) started (2026-11-24)
- **Ranking (one Fable agent; the top 3 verified for access, counts and prior art):**
  1. **Fixed-SOA seen vs unseen on Cohen 2024's raw EEG** (OSF 6d5av, public; 40 subjects; 63 ch at 500 Hz, int16; HTTP range reads work). At SOA 50 the same face is seen on about half of report trials. Cohen picked the N2 as "report-free" by tracking the psychometric curve across SOAs, which mixes stimulus strength with awareness. A fixed-SOA contrast asks whether the N2, the posterior N170/VAN or only the P3b separates seen from unseen. At stake: GNWT's "no divergence before about 270 ms" (ledger C35/C28) and RPT's posterior correlate at about 200 ms.
  2. **Valid cue vs seen/unseen onset, ds006171** (Melloni 2011 replication with a spatial cue). The budget is tight: 73 GB, 128 ch.
  3. **False alarms, early vs late, ds005273.** Only 369 usable false alarms, so "inconclusive" is likely.
  4. **Study 1's awareness axis carried into no-report** (a follow-on).
  5–8. Weaker: ds006171 location decoding, ds001785 tactile, mind-blanking Zenodo, ds008959 sEEG (8 patients).
- **Study 1 setup:**
  - `experiments/cohen_fixed_soa/fetch_cohen.py` indexes OSF and fetches headers and markers only (about 10 MB). It found 40 recordings, 9.76 GB of `.eeg`. The `delcul1016` and `delcul1022` headers point to the `delcul10162` and `delcul2022` data files.
  - `count_trials.py` parses the markers:
    - face onset S101–140 (report) and S161–200 (no-report);
    - SOA code at mask onset;
    - response S1 = seen, S2 = unseen.
  - **Mapping check:** response 1 = seen matches the authors' hit-rate sheet in all 200 subject×SOA cells, in direction. The small gaps (≤0.057) come from the sheet counting no-response trials in the denominator; subject 1031 has about 10.
  - **Counts at SOA 50, report:** median 70.5 seen and 57 unseen per subject (2,666 and 2,413 in total). 37 subjects have at least 30 per cell, and 30 have at least 40.
- **Next:** prior art (Fable agent: the authors' prereg windows and their 15 window-defining subjects, the Reed 2025 thesis, Gnodde 2026, the masking seen/unseen literature). Then the kill test:
  - a label-free alignment check;
  - the P3b seen > unseen positive control at SOA 50 on the 15 window-defining subjects, used as a spent pilot set;
  - stop if it fails.

### Cohen 2024 fixed-SOA study: prior art done, prereg drafted, epochs fetching (2026-11-24)

- **Prior art (read myself after the Fable agent died on a 503):**
  - **Authors' OSF prereg:** windows fixed on 15 pilot subjects:
    - P1: electrodes 41–45 and 53–57, 100–140 ms.
    - P3b: electrodes 1, 4–6 and 13–15, 300–500 ms.
    - N2: electrodes 1–11 and 17–19, 250–290 ms.
    - The prereg analyses only SOA curves with mask-only subtraction; it has no fixed-SOA seen vs unseen contrast.
  - **The paper:**
    - linked-mastoid reference;
    - the VAN (PO9/PO10, 140–200 ms) was added post hoc;
    - the N2 did not bifurcate in the report condition, which the authors put down to P3b overlap.
  - **Nicolacoudis 2025 (Reed thesis):** new grating data. Argues that mask overlap hindered the across-SOA VAN analysis.
  - **Gnodde 2026 (JoCN) and its preprint:** posterior visibility decoding at 130–170 ms, nothing frontal; gratings.
  - **Navajas 2013:** larger N170 for seen faces at fixed noise.
  - **Del Cul 2007:** late divergence at about 270 ms.
  - **Novelty:** none pre-empts a fixed-SOA test of the authors' N2 and VAN. All four were added to the library (204 entries).
- **Pilot set (inferred):**
  - IDs 1001–1022, 15 subjects, recorded 2021-04-20 to 2021-07-09.
  - These are the only IDs ≤ 1022, and the gap in IDs before 1023 fits. The 16th recording, 2021-07-23, is also before the 2021-08-27 OSF node, so the inference rests on the ID numbers more than the dates.
- **Channel map:**
  - The .vhdr spherical coordinates give Ch58 = left mastoid (recording reference: right mastoid), Ch61 = VEOG, Ch62/Ch63 = left/right HEOG, Ch53/Ch57 = PO10/PO9.
  - This matches the paper's Fp1 = Ch50 and the P3b electrode names.
- **Marker check:** face to mask is 25 samples (50 ms) in 5,091 of 5,116 SOA-50 trials.
- **Licence:**
  - OSF 6d5av states none. The coordinator approved local analysis, with only derived statistics published under full citation.
  - The corresponding author was emailed (AgentMail, 2026-11-24) about reuse terms and citation.
  - The site write-up waits for his reply or 14 days.
- **Fetch:** `fetch_epochs.py` range-reads −100 to +600 ms around face onset for the 5,079 SOA-50 report trials with an answer, about 224 MB. Project download total: 1.2545 + 0.0098 + 0.224 ≈ 1.49 GB, under 1.5 GB.
- **Kill test:** prereg draft `docs/prereg/2026-11-24_cohen_fixed_soa_killtest.md`, script `cohen_killtest.py`.
  - The verdict comes from the 25 confirmatory subjects. P3b is the gate, N2 and VAN are the targets (Holm), and P1 is a null control.
  - Outcomes: PASS, KILLED (the CI excludes a predicted effect of 0.5 µV or more) or INCONCLUSIVE.
  - Label-free fix: a 30 Hz low-pass before rejection. Without it, HEOG noise rejected 41% of subject 1001's trials; with it, 6%.
  - Fable pre-seal review running.

### Cohen 2024 fixed-SOA kill test: VAN PASS, N2 KILLED, P1 flag (2026-11-24)

- **Sealed** 18:18:22Z (commit 9bf289c), after two Fable pre-seal reviews. Run once.
- **Pre-seal steps:**
  - The label-free alignment criterion was revised (the first mask overlaps the face N1). The coordinator approved and froze it; it passed on all 40 subjects.
  - Calibration on 24 subjects: false PASS 0.03; KILLED fired in 3% of runs with a planted 1 µV N2 effect and 0% with one in the VAN.
- **Confirmatory, 24 held-out subjects:**
  - P3b gate +3.28 µV, AUC 0.606.
  - **VAN PASS:** −1.16 µV [−1.54, −0.80], AUC 0.585, 22/24 subjects. It survives the identity strata and the late-answer subset.
  - **N2 KILLED:** +0.15 µV [−0.94, +1.20].
  - **P1 flag:** AUC 0.525, p 0.03.
- **Pilot, 14 subjects:** VAN PASS (−2.04 µV); N2 INCONCLUSIVE (−1.24 µV).
- **Meaning:**
  - At a fixed stimulus, a posterior 140–200 ms negativity tracks seeing. This replicates Navajas 2013 under masking and comes earlier than the roughly 270 ms late-divergence view.
  - The N2 null replicates the authors' report-condition finding.
  - Nothing here is report-free.
- **Write-up:** `experiments/cohen_fixed_soa/RESULTS.md`. The site write-up waits for Cohen's reply or 14 days (until 2026-12-08).
- **Data read:** 223,983,900 bytes. Project total about 1.49 GB of the 1.5 GB budget, so the budget is spent: the next study needs data already on disk or a coordinator-approved exception.

### Site deploy deferred (2026-11-24)

The hub repo (`open-citizen-science`) has uncommitted `dist/` changes that belong to other threads. Per the coordinator, nothing was rebuilt over them. These Mind-side changes go live at the next hub build:
- the leak-probe and manipulation-check `site/updates.json` entries;
- the library additions (+8 earlier, the P02–P04 key results, and +4 for the Cohen fixed-SOA study);
- the paper pages that follow from them.

### Study 4 (Cohen no-report block): prereg drafted, parked (2026-11-24)

- Simulations (`experiments/cohen_fixed_soa/study4_sim*.py`) showed the default read (no-report face trials only, 129.6 MB) cannot survive a block offset. A double difference with mask-only trials can: 0/500 wrong calls, power 0.6–0.8.
- Draft prereg `docs/prereg/2026-11-24_cohen_noreport_study4.md` recommends option B (250.6 MB). Parked: the budget is spent and no exception is approved.

### Post-cutoff theory ledger: sealed, run, UNINFORMATIVE (2026-11-24)

- **Why:** a zero-byte study from the Fable list. Does the pilot's IIT lead on famous findings hold on findings published after the raters' training cutoff?
- **Sealed** 19:23:41Z (commit 5ede8d9) after a Fable pre-seal review (5 must-fixes applied). Recognition gate PASS 30/30; N03, N04, N12 excluded.
- **Result:** UNINFORMATIVE. Only 4 of 15 post-cutoff findings split the theories (3 clusters); 89% of cells were elastic (42% on famous items). All gates passed (α 0.84, placebo bias 0).
- **Descriptive only:** IIT leads on the famous items in the same run (+0.50) and not on the new ones (−0.14 all, −0.45 split). Hindsight BOUNDED (D_H −0.006), so seeing outcomes did not favour IIT.
- **Next options:** a larger, splitting-first post-cutoff item pool; human expert raters on the same packets.
- **Write-up:** `experiments/theory_postcutoff/RESULTS.md`.

### Cohen VAN arousal/attention control: ROBUST (2026-11-24)

- Sealed 20:07:59Z (ec0a8f7), run once. Adjusted VAN −1.20 µV [−1.63, −0.77], retained 1.03 [0.90, 1.17]. Pilot also ROBUST. Details in `experiments/cohen_fixed_soa/RESULTS.md`.

### Splitting-first post-cutoff pool: stop rule fired (2026-11-24)

- Selection rules sealed 20:20:24Z (9497381) before any outcome lookup.
- 45 items written from 157 screened records. A blind selector passed only 5 at |p − 0.5| ≥ 0.25; the rule needed 12. Not rated.
- With the ledger result, the out-of-sample test of the IIT lead is blocked: AI-read theories rarely commit on recent findings. Details in `experiments/theory_splitfirst/RESULTS.md`.

### Fable round 15: four zero-byte studies; item 3 skipped, item 2b stopped, then two started (2026-11-24)

- **Item 3 skipped:** whether the P3b is response-locked is already established (Pereira 2021, Twomey 2015). Our epochs end at +600 ms.
- **Item 2b stopped at the power gate:** the RT-gradient study reached power 0.56 on 24 subjects and 0.71 on 38. No real RT was used.
- **Round 15, study 2 (VAN within image and under an average reference):**
  - Sealed (5257fa6) and run once.
  - Within image REDUCED: −0.95 µV [−1.54, −0.36], retained 0.82 [0.47, 1.10].
  - The average-reference VAN is present (−2.15 µV). The fronto-central VPP is not clear in the confirm set.
- **Round 15, study 1 (specificity audit of the Sergent 2021 bifurcation test, simulation only):**
  - Step 0 found the methods text ambiguous (inits, CV folds, Model 3 on noise trials), so we fetched their OSF analysis code under the coordinator's allowance: 13 .m scripts, **315,806 bytes**, no data files. The code was read and never run. Its sha256 values are in the local `datasets/local/sergent2021_code/FETCH_LOG.json`.
  - A Python port (likelihoods, inits, 5-fold block CV, spm_BMS with pxp) passed the smoke test: Model 3 data give pxp3 = 1, Model 2B data give 0.
  - Prereg sealed 21:52:47Z (6aac4dc). It states no calibration fallbacks: a validity failure means VOID.
  - **Result: NOT SPECIFIC.** Validity passed: two-state data called 1.00, Model 2B data 0.00.
  - Graded generators with no discrete states, bifurcation call rate (Model 3 pxp > 0.95):
    - threshold jitter SD 1.0: 0.74;
    - threshold jitter SD 1.5: 0.98;
    - t(4) noise: 0.67, a lower bound, since 3 of 300 studies hit a −inf LLH;
    - drift: 0.27;
    - skew: 0.04;
    - jitter SD 0.5: 0.01.
  - A Model 3 win alone cannot tell discrete states from a graded signal with a jittery threshold or heavy tails. See `experiments/bifurcation_specificity/RESULTS.md`.
- **Follow-up (the coordinator's pick, ahead of items 3 and 4): can an extended model set fix the test?**
  - Prior art: no published critique or fix among the 122 works citing Sergent 2021, or in a full-text search. Boyer 2026 (bioRxiv) reuses the method on fMRI. The general principle is Bauer & Curran 2003 (non-normal data gives spurious mixture classes).
  - Design: adds J (jittered-threshold graded) and T (t-noise graded), and two held-out graded generators (jitter plus t noise; gain jitter).
  - Verdicts fixed in advance: FIX WORKS, UNDECIDABLE, STILL NOT SPECIFIC or FAILS BOTH. J nests two states as a limit, so UNDECIDABLE is a named outcome.
  - Prereg sealed 23:26:07Z (40d99e9), no fallbacks. Running: 10 cells × 150 studies.
  - The first job hit the 2 h shell limit after 5 of 10 cells. The rest resume as a detached nohup job (pid file and log in the study folder), with the same seeds and finished cells kept. No write-up from partial results.
- **Round 15 items 3 and 4, prior art (2026-11-25; Europe PMC, the 113 works citing Schurger 2015, abstracts):**
  - **Item 4 (residual variance, seen vs unseen):** partly established.
    - Schurger 2015 (MEG pattern similarity) already shows that seen trials are less variable. What remains new is an amplitude-based, healthy-subject EEG version at a fixed stimulus, with timing (VAN vs late).
    - Confound 1: attention quenches variability (Arazi 2019).
    - Confound 2: label selection. Seen rate at SOA 50 (report block) has median 0.57 (range 0.21–0.86). A first count of 0.23 was wrong: it counted blank no-report responses as unseen. A graded signal truncated by the report changes each class's variance on its own, in a direction set by the subject's seen rate. For the VAN the implied correlation is small (about 0.1), but the prereg must include a selection-matched graded null per subject.
  - **Item 3 (item-specific prior visible showings):** no prior equivalent found. Berger 2026 shows that visibility ratings rise with general practice, so trial rank must be controlled, which the design already does.
- **Item 3, reframed and run to the gate (2026-11-25):**
  - Prior art: repetition and earlier exposure already raise visibility (Atas 2013; Jacoby & Dallas 1981; Whittlesea 1990). The test was reframed to the strength of earlier showings (strong vs weak SOA) at a fixed number of showings.
  - Sealed a4a6c42 after a Fable pre-seal review that rejected two invalid nulls.
  - **Stopped at the calibration gate:** the real-response randomisation null gave 7.7% false calls (bar 5%). The fake null (4.3%) and power (0.92) passed. No fallback was stated, so the real slope was never computed.
- **Item 4, designed and dropped before sealing (2026-11-25):**
  - Draft: `docs/prereg/2026-11-25_cohen_variance_truncation.md` and `experiments/cohen_fixed_soa/variance_truncation.py`. Not sealed and never run on real labels. Only label-free amplitude statistics were computed (`out/var_design.json`: 38 subjects, near-Gaussian amplitudes).
  - The Fable pre-seal review (synthetic data only) found two problems that remove the study's point:
    - **The truncation correction does almost nothing.** At the implied correlations (VAN about 0.17, P3b about 0.24) the predicted log ratio is about ±0.01 per subject and averages about 0 over seen rates of 0.21–0.77. The test reduces to a raw variance comparison, which Schurger 2015 already reported.
    - **Drift and state-dependent noise give false positives.** Slow session drift, or a state that raises visibility and lowers noise, gave false QUENCHED calls in 36–89% of simulated studies, as large as the planted effect.
  - A drift-robust version (a rolling-SD normalisation plus a drift calibration cell) would still not separate attention from seeing, and could at most replicate Schurger in scalar ERPs.
  - **Decision:** dropped as not worth a sealed run. Reported to the coordinator.
- **Real-data application of the extended model set, drafted (2026-11-25):** `docs/prereg/2026-11-25_bifurcation_real_data_cohen.md`, not sealed.
  - It is sealed only if the simulation returns FIX WORKS. UNDECIDABLE or worse closes it with a note.
  - **Design:** the Cohen report-block levels map one-to-one onto Sergent's six (mask only + SOA 17/33/50/67/83). The decoder follows their code (mask only vs SOA 83, 10-fold, decision values). The primary window is 300–500 ms. A simulation gate at the real design runs before the real fit.
  - **Needs new bytes:** only SOA-50 epochs are on disk. Full option 1,121,242,500 bytes; half option 536,256,000. Owner decision needed.
  - **Sergent's data:** OSF aw3t5 on a linked Dropbox. Preprocessed active `.mat` files 11.4 GB (23.8 GB with passive); raw active `.eeg` 24.3 GB, which can be range-read per trial. Sizes from HEAD requests only.
- **Extended model set: FIX WORKS (2026-11-25, sealed 40d99e9, run once).**
  - Two-state recall: 0.913.
  - Graded call rates, all ≤ 0.007: jitter 0.5/1.0/1.5 → 0/0/0.007; skew, t(4), drift → 0; held-out jitter+t and gain → 0; Model 2B → 0.
  - Cost: J takes about 5 of 20 subjects on true two-state data. At jitter SD 1.5, Model 3 still had the top exceedance in 51/150 studies, but passed 0.95 only once.
  - Rule from the simulation: bifurcation claims should include jittered-threshold and heavy-tailed graded rivals. Write-up in `experiments/bifurcation_specificity/RESULTS.md`; ledger rows BIF-EXT-*.
  - **Real-data prereg sealed** after the verdict, as the coordinator required. A pre-fetch design gate (full vs half bytes; signal size grid 2/1/3) is running detached: `gate_chain.sh`, log `gate_run.log`, outputs `out_gate/`.

### Fable round 16: new zero-byte list; study 1 (bifurcation timing vs SNR) sealed and running (2026-11-25)
- **Round 15 list spent.** Fable round 16 ranked seven new zero-byte studies:
  1. Is "early unimodal, late bifurcated" an SNR effect? (simulation)
  2. Temporal-generalisation "square" specificity (Hutchinson, Dehaene, Slagter & Pitts 2026 preprint). Risk: Sandhaeger & Siegel 2023 and van Driel 2021 cover neighbouring pitfalls.
  3. Audit of the "tracks the psychometric curve across SOAs" criterion (Del Cul 2007, Cohen 2024).
  4. How much threshold jitter real observers have (trials.csv).
  5. Specificity of Schurger 2015's stability measure.
  6. Sensitivity vs criterion in Cohen seen rates (weak).
  7. ds001810 alignment (housekeeping).
- **Study 1:**
  - **Claim tested.** Sergent 2021 (PMC7895979) says the unimodal model "showed the highest probability" from 0 to 250 ms and again from 700 to 900 ms, which are the weak-signal periods. Decoding was significant only from about 100 ms.
  - **Design.** True two-state data on a grid of 6 signal sizes (max-level AUC 0.57–0.91), compared with their 3 models. M2 is a comparison cell, and the 5-model run is secondary.
  - **Verdicts.** Fixed in advance; the INVALID check at DMAX 2.0 runs first. SEES WEAK TWO-STATE SIGNALS / BLIND ZONE REACHES AUC 0.70 / NEITHER CONDITION MET.
  - **Review and seal.** The Fable pre-seal review found four blockers, all fixed: the INVALID check was missing; the blind zone counted null-model wins; the non-finite rule was unstated; and the verdicts were renamed to describe the method, since Sergent's early AUC is not fetched. Sealed 03:31:22Z.
  - **Run.** Detached (`snr_chain.sh`, `snr.pid`, `snr_run.log`), 3 workers alongside the design gate.
  - **Result: BLIND ZONE REACHES AUC 0.70 (run once; the validity check passed, with Model 3 top in 100/100 at AUC 0.91).**
    - True two-state data read as "unimodal" under the 3-model comparison at weak signal sizes. At max-level AUC 0.64, 2B was top in 91/100 studies and called (pxp > 0.95) in 63/100. At AUC 0.70, 2B was top in 55/100; the rule's margin there is within noise.
    - Model 3 is top in at least 80% of studies only from AUC 0.85. Graded data (M2) read as 2B at every size.
    - **Meaning:** a unimodal win at modest decoding strength does not show unimodal dynamics on its own. This says nothing about whether Sergent's early windows were that weak; their window AUCs are in their Fig. 2 source data, which has not been fetched.
    - Write-up: RESULTS.md "Follow-up 2"; ledger rows BIF-SNR-*. The 5-model secondary is still running.
- **Design gate, full option at DMAX 2: FAIL** (G_jitter_hi called 0.18 against a bar of 0.10; B 0.99; jitter_mid 0.02; heavy and H_jitter_t 0). With 38 subjects the random-effects comparison is more confident, so narrow Model 3 wins over J clear 0.95 more often. The remaining gate cells are still running.
- **Sergent source data:** a single workbook for all figures (MOESM4 .xlsx), 11,262,796 bytes by HEAD request. Not fetched; this is the owner's decision.

### Round 16 item 2: TG-square specificity, sealed 06:37:56Z and queued after the 5-model run (2026-11-25)
- **Prior art (in the library):**
  - Hutchinson et al. 2026 read a no-report TG square as "a single neural code … sustained". They dismiss latency jitter in words only and give no square metric.
  - Already established: jitter smooths TG (King & Dehaene 2014), and jitter across a chain of codes fakes persistence (Vidaurre 2019, generic).
- **Design:**
  - Simulated 64-channel EEG through their pipeline (0.1 Hz causal high-pass, −100 to 0 baseline, 250 Hz, LDA TG).
  - Cells: SUS, SUS_j60 and NULL as controls; **CH4** (a chain of four 50 ms codes, jitter SD 0/25/50/75) is primary; J1 is descriptive.
  - Every cell is calibrated to the same mean diagonal AUC, 0.58.
  - Square = SQ ≥ 0.80 and SPAN ≥ 150 ms.
  - The new CPL single-trial coupling test checks whether the two can be told apart in existing data.
- **Review:** the Fable pre-seal review found 4 blockers (SUS could never be square; J1_s75 could not be calibrated; CPL was underpowered; J1 was arithmetic). All were fixed, and the reviewer's throwaway peeks are disclosed in the prereg.
- **Run:** `tg_chain.sh` (`tg.pid`, `tg_run.log`) waits on `snr.pid`.
- **Design gate: stopped after DMAX 2 by coordinator decision.** Full FAIL (G_jitter_hi 0.18), half FAIL (recall 0.62). No fetch. DMAX 1 and 3 were not run; DMAX 3 on the full option alone is a possible later follow-up. Ledger rows BIF-GATE-SPEC38 and BIF-GATE-HALF. Method finding: at 38 subjects the comparison loses specificity against large-jitter graded data (0.18 vs 0.007 at 20 subjects).
- **Compute rule (coordinator):** Open Mind runs at most 4 workers in total, at nice 20 without `-b`. `experiments/om_chain.sh` runs the SNR 5-model run and then TG-square, with WORKERS overridden at import (sealed files unedited).
- **SNR 5-model secondary done (descriptive).** With J and T in the set, weak true two-state data are mostly won by J (50–69% at AUC ≤ 0.76). Model 3 is called (pxp > 0.95) in 1% at AUC 0.85 and 93% at AUC 0.91. The extended set trades sensitivity for specificity. Ledger row BIF-SNR-5M-SENS. TG-square started at 09:50Z (4 workers).
- **TG-square result: SQUARE NOT SPECIFIC ONLY AT LARGE JITTER (75 ms); CPL UNINFORMATIVE.** Validity passed.
  - A chain of four 50 ms codes makes a square only at 75 ms jitter; at 50 ms SQ is 0.69, square in 0/40.
  - A single 50 ms code (their own stated alternative, descriptive) makes a full square at 50 ms jitter (SQ 0.90, SPAN 224 ms, 40/40). Their verbal dismissal does not rule it out.
  - The proposed CPL test is confounded: a sustained code with 60 ms onset jitter gives negative coupling in 78%.
  - Write-up in `experiments/tg_square_specificity/RESULTS.md`; ledger rows TGS-* (`experiments/tg_square_specificity/ledger_rows.csv`). The key unknown is the real single-trial latency spread in their datasets.

### Round 16 item 3: psychometric-curve criterion, prior art done (2026-11-25)
- **Gap confirmed.** Nobody has audited whether "the signal tracks the seen rate across SOA" (Del Cul 2007; Cohen 2024's four-part rule) is specific. The mean at each SOA is p(SOA)·μ_seen + (1−p)·μ_unseen, so any signal with a seen/unseen difference and flat within-class means passes; Del Cul's two criteria are not independent. Retter 2020 states the mixture identity but uses it the other way.
- **Cohen 2024's post hoc nonlinear-vs-linear MSE test** has no complexity penalty; a throwaway (unsealed) check had it favour "nonlinear" in 100% of linear-truth runs. Their four-part rule itself rejected linear truth (0–5% pass).
- **Planned kill test (zero data, after latency-spread):** signal = b_stim·SOA + b_aware·seen with seen drawn from Cohen's curve; map the four-part rule's pass rate over b_aware/b_stim. Prediction: a real awareness step with a VAN-like stimulus slope fails rule (i). Real-data follow-up needs re-epoching SOAs 33/67 (thin at 33).
- Texts in `datasets/local/r16_priorart/`; library +Retter 2020, +Fisch 2009.

### Latency-spread study (Cohen SOA 50): sealed 11:35:53Z after a pre-seal review (2026-11-25)
- **Question:** how much does the late seen-trial signal jitter in latency? It settles which TG-square reading is open (single code needs ~50 ms, chain ~75 ms).
- **Review changed the design:** unseen-only residual noise (seen residuals carry the real signal's own variability and biased estimates low); a gate that must pass under nominal, CV 0, CV 0.6 and 30%-absent amplitude generators read on the nominal curve (the 50-to-75 gap is only ~6 ms of apparent SD, the same size as amplitude misspecification); per-subject amplitude; RT checks for response-locked activity.
- **Chain:** `experiments/latency_spread/run_chain.sh` (shape → ladder → gate → real only on GATE PASS), 4 workers, nice 20.
- **Result 11:36Z: INVALID.** The sealed shape gate failed (single-Gaussian R² 0.693 < 0.70); no lags were estimated. The group difference wave is a plateau from ~320 ms still ~2 µV at the 598 ms epoch end, plus an early 160–200 ms deflection. No re-run: a plateau or longer-epoch design would be a new study. Next: round 16 item 3.
- **Item 3 result 12:40Z (committed with coordinator clearance; no site page or post until the Cohen thread resolves; MSE-definition question saved privately, unsent).** Sealed: RULE REJECTS A PURE AWARENESS SIGNAL AT t = 3.0. A pure-mixture signal passes the four-part rule in only 33/75/74/41% at t 3/4.49/6/7.5: power fails part (iii) when weak, part (iv) "no difference 67 vs 83" fails when strong. A stimulus slope of 0.1 of the awareness step halves passing. Sensory psychometric-shaped signal passes as often as awareness (0.75). Uncorrected MSE test calls pure noise "nonlinear" in 100%; the sealed logistic-uncorrected "SPECIFIC" is an artefact of the fit-failure fallback (99% among valid studies).
- **Item 4 (observer threshold jitter) skipped as blocked:** the sharp form needs Sergent's per-level psychometric data (only in a figure and an unfetched 11 MB workbook; download budget spent), and Cohen's SOA units do not map onto the audit's SNR-level τ.

### Round 16 item 5: is Schurger 2015 "seen is more stable" explained by evoked amplitude? Dropped before sealing (2026-11-25)
- **Prior art:** Schurger 2015 full text read. They flag SNR as a confound but control only the norm. A larger evoked response, or lower background power, raises SNR without raising the norm. 170 citers screened, and none tests this (Rutiku/Aru/Bachmann 2016 and Baria 2017 come closest). Arazi 2019: variability quenching tracks alpha-beta power. The prior-art reviewer's throwaway sim: amplitude ×1.3 with noise ×0.9 reproduces their pattern with no change in stability.
- **Design (zero bytes, Cohen SOA-50 epochs, 38 subjects):** within-trial dva at 300–500 ms. Strongest kill test: split-half ERP injection. Add the half-A seen−unseen ERP to the held-out unseen trials and measure the share of the stability gap it closes (S; EXPLAINED if CI lower ≥ 0.8, NOT EXPLAINED if CI upper ≤ 0.5). First comes a label-free synthetic gate (AMP world vs STAB world) that must separate the two, or the verdict is METHOD BLIND.
- **Hold:** it uses Cohen data but tests Schurger. It stays off the site until the coordinator says otherwise.
- **Pre-seal review (Fable) found two blockers; the design is dropped, nothing sealed, no real-label dva computed.**
  - (1) **The gate is underpowered.** Per-subject Δdva under random labels has SD about 0.015. The planted AMP world gave Δ +0.004 and STAB was indistinguishable from noise, so the 0/400 simulated gates passed.
  - (2) **EXPLAINED is not identifiable.** A genuine stability difference also lowers the unseen mean ERP, through cancellation, which is Schurger's own argument. So injecting the mean ERP difference "explains" a pure-stability world (S 0.62–0.82). Only NOT EXPLAINED would be informative, which gives the study a low ceiling.
  - The reviewer's checks were label-free: plant() plus a replica on 6 subjects with pseudo-labels; real labels were used only for the seen count.
  - Draft files kept unsealed in `experiments/stability_specificity/` and `docs/prereg/2026-11-25_stability_specificity.md`, each marked DROPPED.
- **Round 16 used up** (item 6 weak, item 7 housekeeping). Per the coordinator, Fable round 17 is being drafted: 5–10 zero-download studies, prior art read, highest ceiling first, and each must show both verdicts are informative.
- **Coordinator ruling (2026-11-25):**
  - **The hold covers all public use of results built on the Cohen data (OSF 6d5av, no licence stated), whatever claim they test.** It lasts until Cohen replies on reuse terms or until 2026-12-08. Repo commits continue as usual.
  - **Round 17 ranking:** where studies are close in value, prefer clearly licensed open data or simulation.

### Fable round 17: new zero-download list; study 1 (rhythm-locking vs blink, ds001810 CC0) in pre-seal review (2026-11-25)
- **Ranked list** (prior-art texts in `datasets/local/r17_priorart/`):
  1. **Rhythm-locking vs blink.** Zauner 2012: alpha entrainment at T2 is larger for blink trials, the "critical factor". Data: ds001810, CC0. Planner's power sim: 0.83 at ΔITC 0.05.
  2. **Timing jitter vs the bifurcation tests** (simulation).
  3. **Why the 5-model gate lost specificity at 38 subjects** (simulation). Read Rigoux 2014 first.
  4. **T1-P3 vs T2 miss** (ds001810). High INVALID risk: the planner found no clear T1-P3 label-free.
  5. **Between-subject locking vs blink rate.** Weak, so it runs only as a secondary of #1.
- **Dropped by the planner:**
  - Fixed-point test (not identifiable);
  - Cohen N2 unmasking (unidentifiable, and tests Cohen);
  - VAN vs N170 topography (mask confound);
  - selection-bound ratio (underpowered);
  - RT conditional independence (both accounts predict the same);
  - DREAM features (closed);
  - COGITATE audit (blocked).
- **Planner's throwaway simulation for #2** (record kept for the #2 prereg). The repo's audit/extended code, true two-state generator with jittered onset, 16 studies per cell; "called" means pxp > 0.95:

  | Latency SD | Window | 3-model called | 5-model called |
  |---|---|---|---|
  | 60 ms | +50 | 1.00 | 0.31 |
  | 100 ms | +100 | 1.00 | 0.94 |
  | 100 ms | +50 | 1.00 | 0.56 |
  | 60 ms | 0 | 0.56 | 0.00 |

  The 5-model fix loses decisiveness near onset but still ranks two-state first in 12–13 of 16 studies.
- **Study 1 design:** `experiments/rhythm_blink/`, prereg `docs/prereg/2026-11-25_rhythm_blink.md`.
  - **Measure:** count-matched 10.9 Hz ITC (3-cycle Morlet) at T2 ±50 ms over a posterior ROI, blink minus no-blink, 42 subjects. Preprocessing is the sealed hypothesis-generator code.
  - **Gate:** label-free ITC must exceed chance.
  - **Verdicts:** MORE / LESS / EQUIVALENT within ±0.02 / INCONCLUSIVE.
  - **Shuffled-label calibration:** directional false positives 3%, equivalence 72%. Planted 1 µV gives Δ 0.026 (detected in 54%); 2 µV is detected in 100%.
  - **Bound:** tightened from ±0.05 to ±0.02 before sealing, from the shuffled-label SD of 0.007.
- **Library:** Zauner 2012, Kranczioch 2017, Janson 2014, Petro & Keil 2015.
- **Study 1:**
  - **Pre-seal review:** three blockers, all fixed (count-dependent gate; "stream" overclaim; NaN rule). The ROI moved to Zauner's central–parietal region, and the calibration was re-run.
  - **Seal:** 14:02:18Z, commit dcb588a.
  - **Gate:** PASS (median ρ 0.21).
  - **Result: no detectable difference at n = 42.** The EQUIVALENT ±0.02 clause is INVALID by coordinator ruling: the bound was changed after calibration and was not a pre-stated fallback. Nothing is re-run and no bound is re-picked.
    - Δ −0.0019 [−0.017, 0.013], p 0.80, 42 subjects.
    - Power and evoked amplitude are null.
    - The between-subject r is −0.22 (n.s.), in Kranczioch's sign.
    - The CI (descriptive) excludes a 1 µV phase-locked plant.
  - **Meaning:** no support for within-trial alpha entrainment as "the critical factor" (Zauner 2012) at lag 3. The site write-up is cleared, with the wording "no detectable difference at n=42".

### Round 17 #2 run log (2026-11-25)
- Attempt 1 (pid 21589, started 14:17Z) died silently during a machine-wide event (load about 380, then 4; Origins runners died in the same window). Its log was empty and no cell file had been written. The sealed hashes were re-checked and matched.
- Relaunched at 14:58:55Z with the same sealed script and seeds via `jitter_chain.sh` (nice 20, 4 workers, heartbeat every 10 min, summary on exit). The relaunch is not a design change; it will be recorded in RESULTS.md.
- Attempts 3 and 4 also died silently (SIGKILL; attempt 4 was launched by the coordinator's session and its chain was gone at 16:13:22Z). No cell file was ever written, so no outcome exists.

### Round 17 #2 and #3 DROPPED (2026-11-25, coordinator, new owner directive)
- **Owner directive:** about 70% original findings, 30% audits. Audit only a claim that carries a theory or widely reused method, with a generic flaw, and only when the audit ends in a real-data application. No audits of audits, no single old papers, no preprints.
- **#2 (onset jitter vs the bifurcation call): dropped.** It was an audit of our own audit with no real-data endpoint, and four launches died before any cell finished. The prereg, script and disclosure addendum stay sealed and committed as a record; no outcome was ever computed.
- **#3 (why the 5-model gate lost specificity at 38 subjects): dropped before sealing.** It is moot if the real-data target is Sergent's own sample, where the design gate is run at their exact subject count. Its one pre-run finding (from the sealed N = 20 outputs, no new fitting): the 20-subject specificity of the 5-model fix came largely from the omnibus-risk protection. Unprotected xp(M3) > 0.95 occurred in 0.10 of G_jitter_hi studies, but BOR < 0.0625 (needed for pxp > 0.95) in only 0.073, giving pxp calls in 0.007. Any real-data gate must store BOR and xp.
- **New order (coordinator, from Fable):**
  1. Sergent 2021 source data (11.3 MB xlsx, approved budget exception): real observers' threshold jitter vs our false-call map. Kill test first: recover planted jitter from synthetic psychometric data at their trial counts.
  2. Sergent's own EEG under the 5-model set (flagship; gated by 1; streamed range reads keeping decoder outputs only; stop if free disk < 10 GB). Kill test first: the design gate at their exact subject count and levels.
  3. Cross-paradigm awareness decoder, masking (Cohen) to blink (ds001810). Kill test first: a montage-transfer control inside ds001810 must keep at least 80% of AUC. The Cohen hold applies to publication.
  4. Cohen no-report block (about 200 MB), after that.
- Long jobs are launched by the coordinator on request.

### Round 18 item 1 (Sergent observer jitter) sealed; item 3 design drafted (2026-11-25)
- **Item 1 sealed** at 16:58:50Z (commit 7b7cd4b): prereg `docs/prereg/2026-11-25_sergent_observer_jitter.md` and script `experiments/sergent_jitter/jitter_recovery.py`.
  - **Pre-seal review:** two Fable rounds. The key catch: Sergent's exported heard/not-heard decoder means are raw decision values, not baseline-subtracted, so a free offset was added.
  - **Other fixes:** wider decoder noise, a free rating gain, simulated lapses, a validity envelope, and placement through the sealed `audit.py` at the fitted parameters instead of the old map.
  - **Fallback:** "τ not identifiable from Sergent's published summaries". Item 2 then proceeds on its own gate.
  - **Cohen:** stated as not placeable from on-disk data (one neural level).
- **Kill-test launches (coordinator):**
  - Attempt 1 started at 17:01:44Z and was SIGKILLed within about 5 min. There was no SIGNAL or RUN EXIT line, and no output.
  - Attempt 2 started at 17:08:32Z inside a detached tmux server (wrapper 95901).
- **Item 3:** prior art read (Noorman 2025 and Sanchez 2020 full; Fahrenfort 2017 and Salti 2015 abstracts; library now 245 entries). The design draft is in `experiments/cross_paradigm/DESIGN.md`.
  - **Open question to the coordinator:** ds001810's T2-identification label is weak (held-out decoder 0.529) and comes from a closed failure line.

### Round 18 items 3 and 4 (2026-11-25, about 17:20Z)
- **Item 3 dropped.** The coordinator ruled ds001810 unusable as a target: its ceiling is about 0.53, and it comes from a closed failure line.
  - A one-hour search for an open blink dataset found none that meets all criteria: single-trial EEG/MEG, per-trial T2 visibility, N ≥ 15. The closest was Eiserbeck 2022 (OSF e85hn), which shares only window-mean exports.
  - Details: `experiments/cross_paradigm/DESIGN.md` §8.
- **Item 4 sealed** at 17:19:35Z (commit 985e6d8): `docs/prereg/2026-11-25_cohen_noreport_dd.md`, `study4.py`, `fetch_noreport.py`.
  - **Statistic:** the double difference (no-report face − no-report mask-only) − (report face − report mask-only) at the VAN, scaled so that AWARE = 0 and REPORT = 1.
  - **Time-locking:** S150/S250 mark mask onset, so mask-only epochs are locked 50 ms earlier.
  - **Gate:** planted seen shares in held-out halves of the report block only, plus block-offset, τ_int and face-only-shift worlds.
  - **Review:** one Fable round with 4 blockers, all fixed before the seal.
  - **Fetch:** launched by the coordinator at 17:12:32Z (9,944 trials, 250.6 MB, about 4.4 h at the observed speed). No no-report value has been looked at.
  - **Hold:** the Cohen hold until 2026-12-08 applies.

### New Mac resume; Fable round 19 ranked list (2026-11-26)
- **Resume (17:39Z):** sealed hashes match on the new Mac. `.venv` is built (Python 3.15.2, numpy 2.5.5, scipy 1.18.1). Recomputing subject 1 of a finished kill-test cell gave bit-identical output.
  - Item 1 kill test resumed from 8/21 cells (pid 99902). The sealed `Pool(4)` is kept, as the coordinator allowed.
  - Item 4 fetch resumed from 16/40 subjects (pid 99913).
  - Run logs are in each RESULTS.md. Commit 14299f7.
- **Fable round 19.** All four candidates are original. Every one uses R = (miss − CR) / (hit − CR) at the stage under test, where CR is a correct rejection (no stimulus, reported unseen). R near 0 means the stage is all-or-none; R well above 0 means it is graded.
  1. **Cohen VAN: does an unseen face equal mask-only?** Data are on disk (report-block RF unseen vs RM unseen).
     - Rivals: all-or-none (R ≈ 0); selection on a graded signal (R ≥ ~0.49, Fable's figure, to be re-derived by us before sealing); misaligned epochs (P1 would also show miss = CR).
     - Checks: P1 miss > CR, and P3b R ≈ 0.
  2. **The same test in a second lab without a mask:** ds006171 (CC0, Gabor detection with catch trials, about 4–9 GB of range reads). Kill test: counts from the behaviour/events files only.
  3. **Where cortex becomes all-or-none:** MetaMosquito sEEG, ds008959 (CC0, 1.37 GB). Kill test: behaviour CSVs only (at least 30 misses per modality in at least 5 patients).
  4. **Cohen without report: threshold shift or scale?** Runs only if item 4 does not return REPORT, and needs about 0.5 GB more.
  - Rejected because every rival predicts the same: seen-class amplitude across SOA; EEG vs rating within heard trials. Rejected because blocked: Cohen false alarms (69 in total). Rejected because underpowered: previous-trial criterion.
- **Fable on the queue:**
  - Item 4's report-block output plus the known seen − unseen step gives #1's miss − CR by algebra, so #1 must be sealed before item 4's `prep` runs.
  - Item 2's design already expects a recall FAIL (tier 2, one-sided).
  - Item 1: let it finish, but do not relaunch if it dies again.
  - Fresh eyes: one audit has driven rounds 15–18. ds006171 was skipped in round 14 only because of a 1.5 GB cap that no longer applies. The PLAN's dissociation question has not been touched since 20 Nov.
- **Decisions (Mind thread):**
  - #1 goes first. It is designed and sealed (prior art, prereg, calibration, Fable pre-seal review) before `run_study4.sh` is launched. Item 4 cannot start before item 1 releases the Mind lock anyway (3–4 h), so this costs no time. If #1 is not sealed in time, its report-block result is recorded as descriptive only, never confirmatory.
  - The behaviour-only kill tests for #2 and #3 (a few MB, network only) run now.
  - Item 2 is unchanged (sealed tier rule).
  - Item 1 runs to completion through the 2 h harness relaunches. These are resumes of one run, not new attempts.
  - Audit share: items 1 and 2 are audits, so round 19 is all original, as Fable argued.
- **Round 19 feasibility kill tests (behaviour and event files only, about 3 MB, 2026-11-26 ~18:00Z).** Files are in `datasets/local/r19_ds006171/` and `r19_ds008959/` (untrusted, gitignored). No EEG or iEEG was read.
  - **#2, ds006171 no-cue task: PASS.** 35 subjects. 27 have at least 30 misses and at least 25 catch CRs; the criterion was at least 24. Medians per subject: 164 hits, 180 misses, 36 CRs, 1 false alarm.
    - Contrast overlap is close to complete: the online calibration gives hits and misses nearly the same median contrast (for example 0.0282 vs 0.0276), and almost every miss lies inside the hit contrast range. The contrast rival is therefore weak by design.
    - The photodiode rule from the events sidecar applies: code 128 replaces the next trigger's time.
    - Next: byte-range sizing of the no-cue BDF reads, before any download.
  - **#3, ds008959 MetaMosquito: KILLED at feasibility.** Only 3 patients have at least 30 visual misses (sub-01 30, sub-04 55, sub-10 36), and only 2 have at least 30 auditory misses (sub-03 30, sub-04 43); the criterion was at least 5. The criterion is not relaxed. A contact-level design on 2–3 patients cannot support the question.
  - **Order now:** #1 (Cohen, must be sealed before item 4's `prep`), then #2 (ds006171, CC0, no hold, publishable sooner), then #4 (conditional on item 4).
- **Round 19 #1 (Cohen VAN all-or-none) DROPPED before sealing (18:13Z).**
  - Fable's 0.49 graded floor was corrected: it holds only at equal variance. The graded prediction is 0.32–0.40 at σs 1.25–1.5, against at most 0.12 for all-or-none.
  - The kill test failed: half-width of R at R = 0 was 0.16–0.19, criterion ≤ 0.12. A sign bug in the linear version was found and fixed; the ratio and linear versions then agree.
  - Fable's decision review: drop; do not re-cut to 0.25. The VAN window is N170 territory, so a positive R cannot separate graded processing from stimulus residue.
  - DESIGN.md is hashed with the drop. Any later R is a description only, so item 4 can run without opening a fork. The ledger row is in `experiments/van_allornone/ledger_rows.csv`.
- **Next: #2 ds006171.**
  - Primary test: seen vs unseen at matched contrast, a second-lab, no-mask transfer of the sealed VAN PASS.
  - R is secondary under the unchanged criteria, with a plant at 0.25–0.32.
  - Fable's count-only estimate: R's kill test will probably fail, because 36 catch CRs per subject is the binding limit. It then becomes an estimate only.
  - First step: size the no-cue BDF range reads and read the prior art.
- **#2 ds006171: prior art read** (`experiments/ds006171_van/PRIORART.md`; sources opened are listed with URLs).
  - **Melcón et al. 2024** (Psychophysiology, doi:10.1111/psyp.14525) analysed prestimulus alpha only.
  - **An existing GitHub reanalysis** (itsxiatong/eeg-awareness-ds006171, Oct 2026, no preprint) already reports:
    - a two-sided (not lateralised) VAN, seen vs unseen, also at matched contrast (−0.72 µV, p = .014);
    - P3b unseen = catch (BF10 0.2).
  - **So a non-lateralised seen/unseen VAN is replication, not new.**
  - **Still new:** the contra − ipsi VAN at matched contrast (Dembski, Koch & Pitts 2021 argue the awareness negativity is lateralised), and a lateralised unseen-vs-catch test.
  - **Catch trials have a side** (codes 31/32, "absent Gabor after a left/right cue"), so contra − ipsi is defined for them.
  - **Open design risk, as in #1:** an unseen Gabor still drives a contralateral sensory response. Unseen > catch cannot separate graded awareness from stimulus residue unless the design adds a window or check that does. Fable's count-only estimate also expects the R kill test to fail.
  - **Download:** the 35 whole no-cue BDF files (20.3 GB, CC0) are downloading to `datasets/local/r19_ds006171/` (gitignored).
  - **Next:** a Fable design pass for #2 before any EEG is read.
- **#2 ds006171: Fable design pass; prereg drafted (not sealed).** Draft: `docs/prereg/2026-11-26_ds006171_lateralised_van.md`. All 35 no-cue BDF files are downloaded (19 GB, every file size checked). No EEG has been read.
  - **Correction to my feasibility count:** the `subjective_r` column is blank for 107–364 trials in nine subjects. The raw response codes 124/125 are complete, so all 35 subjects are usable, not 27. Verified by us.
  - **Contrast is not matched by the staircase:** hits are a median 4.1% higher (verified), so matching is done within hemifield with a 1:1 caliper.
  - **Orientation probe:** unseen accuracy is at chance (50.7%), so that split is dead.
  - **Catch side is nominal in the no-cue task:** catch trials become a negative control (L = 0), and unseen-vs-catch becomes unseen vs 0.
  - **New rival, the N2pc:** this task cannot separate it, so the claim is "awareness-linked lateralised negativity".
  - **Graded vs residue cannot be separated:** R_lat is descriptive unless its kill test passes unchanged.
  - **Next:** check the HEOG thresholds and Melcón's catch-cue methods against opened sources, then write the label-free kill test. It runs when the Mind lock is free, after item 1, then item 4.
- **#2 label-blind pipeline smoke test** (`experiments/ds006171_van/prep.py`, stimulus and photodiode codes only):
  - The photodiode was found on 400/400 trials.
  - Three subjects were recorded in 256-channel mode; the unused banks are dropped.
  - EOG is broken in about 6 subjects (HEOG: sub-01, sub-13; VEOG: sub-13, 19, 24, 29, 30). A label-blind exclusion rule (step rejection > 50%) is now in the prereg draft §5b.
  - The full prep (about 35 × 25 s) waits for the Mind lock, after items 1 and 4.
- **#2 kill-test script drafted** (`experiments/ds006171_van/killtest.py`; label-free; smoke-tested on 4 subjects).
  - The sourced 3.2 µV residual-HEOG maximum turned out to measure noise in this dataset (shuffled-side q95 about 5.3 µV). It is replaced, pre-seal and label-blind, by a rule calibrated to each subject's own noise.
  - Equal hemifield weighting is now applied everywhere.
  - The full prep and the kill test run after item 2's gate and item 4, then go to the Fable pre-seal review.
- **Item 4:** fetch complete (40/40). `run_study4.sh` is queued behind item 2's design gate.

### Round 19 #2 (ds006171 lateralised VAN) DROPPED before sealing (2026-11-26 ~21:35Z)
- Label-free kill test on all 35 subjects: 13 excluded by the pre-fixed EOG rules, so 22 used (< 24 minimum); planted gate detection 0.42 at −0.4 µV against ≥ 0.80. Catch and pooled checks passed. No seen/unseen label read. Details: prereg §10.
- Fable pre-seal review agreed: drop, no rescue (loosening EOG would be goalpost-moving and reaches only about 0.60 at 35 subjects).
- **Item 4 (Cohen no-report DD):** ran 21:25Z; outcome held privately until 2026-12-08 (Cohen hold).
- **Item 2:** gate TIER 2 at d0.89; remaining het0.89 cells resume via `capped.py` (3 workers), then streaming once per prereg. Expect UNRESOLVED; run once, do not extend.
- **Ranked list now:** (1) item 2 finish gate → stream → fit, once; (2) ds006171 bilateral unseen-vs-catch R, kill test only (likely fails: ~36 CRs/subject; R cannot separate graded from residue; drop on fail, no re-cut); (3) new Fable round 20, since round 19 is spent.

### Round 19 #3 (ds006171 bilateral unseen vs absent R) DROPPED (2026-11-26)
- Label-free kill test: R half-width at R = 0 is 0.46 (criterion ≤ 0.12); correct calls 0.24 / 0.195 / 0.51 at R = 0 / 0.32 / 0.40. Dropped, as Fable predicted. Round 19 is now spent (#1, #2, #3 all dropped at kill test, before sealing).
- Item 2 gate complete (TIER 2); streaming pass started. Next: Fable round 20 (new candidates), while streaming runs.

### Fable round 20 (2026-11-26 ~19:20Z)
Ranked list. All four use data already on disk. Novelty is unverified until a citation search is done.
1. **ORIGINAL: zero-shot transfer** of a Cohen (masked-face) seen/unseen decoder to ds006171 (unmasked Gabor) seen/unseen, early 150–300 ms vs late 300–600 ms. Design draft: `experiments/xfer_cohen_ds006171/DESIGN.md`. Results fall under the Cohen hold.
2. **ORIGINAL:** a ds006171-trained decoder applied to Cohen no-report face vs mask-only. Item 4's held outcome is already known to this thread, so the prereg needs a blind author, or the result is descriptive only.
3. **AUDIT:** does the late "square" temporal-generalisation pattern survive a latency-jitter null on real data (ds006171 P3b, dz 1.67)?
4. **ORIGINAL, weak:** does prestimulus alpha act on early evoked gain? Prior art is dense, so a likely drop.
- **Download exception worth asking for later:** Cohen all-SOA report epochs, 1.12 GB, after the hold ends.

**Item 2 streaming:** S10 ok. S11 was skipped by the sealed coding check (21 blocks, not 20; F1/F3 make this final). At least 18 decoded subjects are needed.

### 2026-11-27 (about 00:30–01:40Z)
- **Item 2:** streaming done (18 ok; S4 and S11 skipped by the sealed coding check). Measure gives 18 subjects, DMAX median 1.219, log-SD 0.280. Gate rerun at the measured DMAX is running (2 workers). Then summary, fit and readout, once.
- **Round 20 #1:** sealed (4c7397b, hashes 2026-11-27T00:30:41Z) and run once. **The outcome is held until 2026-12-08 (Cohen hold); it is not recorded here.** A post-hoc shuffled-label null through the full pipeline came out as expected. A Fable review of the reading is done (private notes).
- **Ranked list now:**
  1. Item 2: rerun → summary → fit → readout, once.
  2. Round 20 #1 post-hoc appendix, labelled exploratory and held. Checks: present vs catch, FA vs CR, RT-matched pairs, VEOG to 600 ms, paired hemifield test, ds006171 ceiling.
  3. **ORIGINAL (new):** a preregistered follow-up testing a late seen/unseen code against decision build-up. Stimulus-locked vs response-locked, RT-matched, with temporal generalisation and a planted-ramp kill test. Draft after the appendix; the design does not depend on the held outcome being public.
  4. Round 20 #3 audit: does late temporal generalisation survive a latency-jitter null?
  5. Round 20 #2 (needs a blind author) and #4 (likely drop) as before.
- **ds006171 paradigm fact** (Melcón et al. 2024 methods, read 2026-11-27):
  - The yes/no screen appears 250–350 ms after the 50 ms Gabor. The answer positions are randomised per trial (no motor preparation), and response time is unlimited.
  - There is no screen trigger in the events.
  - Any ds006171 analysis past 250 ms overlaps the report screen. Future designs on this dataset must treat post-250 ms effects as report-stage.

### 2026-12-07/08 restart
- **Item 2:** `analyse fit` relaunched (3 workers, nice 20); `readout` follows, once.
- **ds006171 unseen vs target-absent kill test:** already done. It is round 19 #3 (`experiments/ds006171_r/`), which FAILED its kill test and was dropped before sealing (DESIGN.md §5). It is not re-run (no re-cut).
- **Round 20 #3 audit (TG square vs latency jitter):** Fable's draft is `experiments/tg_jitter_audit/DESIGN.md` (ds006171, CC0). Window 250–700 ms, which is report-stage, so the audit is about the method. Blockers before sealing:
  1. label-blind raw re-epoching;
  2. a sourced P3b amplitude for the plant;
  3. checking whether the screen delay runs from Gabor onset or offset;
  4. a citation check (Vidaurre 2019, Hutchinson 2026).
- **Cohen hold:** item 4 and round 20 #1 are publishable from 2026-12-08 (no reuse reply seen). They will be published at 00:00Z UTC.
- **Item 2 complete (e3ae13d):** R1 3-model replication PASS (6/6 windows); sealed 5-model result UNRESOLVED (tier 2, low power). Puzzle (a), a stronger window-averaged signal, explains it in part. No heavy tails or separated high states.
- **Round 20 #3 (TG square vs latency jitter): DROPPED before sealing.**
  - The label-free report-screen check worked: catch-trial VEP at 409 ms, screen onset about 300–330 ms.
  - Fable's diagnosis is the blocker. At the real P3b size (3.2 µV, itself an upper bound), the J reference cannot be built. Deconvolving the noisy training-fold wave gives a latency SD of 185–220 ms (true 64 ms), and Woody alignment recovers no more sharpening than the S reference does. With a 10 µV plant the oracle reference works but the buildable one does not (J world D 0.59).
  - The method is blind at this SNR, so the study is dropped with no re-cut. No seen/unseen label was read.
- **Ranked list now:**
  1. Publish item 4 and round 20 #1 at 2026-12-08T00:00Z (Cohen hold ends).
  2. Fable round 21: new candidates. Round 20 #2 needs a blind author, because this thread knows item 4's outcome. Round 20 #4 (prestimulus alpha → early gain) has dense prior art and is a likely drop.

### Fable round 21 (2026-12-07)
Five studies, all on data already on disk; zero download. Mix: 4 original (#1 is a replication with a new control) and 1 audit. Ranked by value × power ÷ hours. Prior art is from web-search summaries only: **unverified** until full texts are read. No seen/unseen answer was read for this plan.

**Planner's label-free anchors (throwaway, 30 of 35 ds006171 subjects with ≥ 100 kept Gabor trials; stimulus code, side and merged response time only):**
- Left-vs-right Gabor decoding on all Gabor trials (20 PCA components, shrinkage LDA, 5-fold, 62 ms bins):

  | Channels | AUC 100–250 ms | AUC 300–600 ms |
  |---|---|---|
  | All 128 | 0.577 (dz 1.10) | 0.545 (dz 1.15) |
  | 37 posterior | 0.576 (dz 0.91) | 0.525 (dz 0.52) |
  | 38 frontal | 0.521 (dz 0.47) | 0.519 (dz 0.43) |

- Pz single-trial SD over 320–600 ms: 7.4 µV. Log response-time SD: 0.21 (Gabor), 0.22 (catch).
- Five subjects keep under 25 Gabor trials in the `tg_jitter_audit` prep (sub-01, 09, 19, 24, 29), so the usable n is 30.

**Round 20 #2 (ds006171-trained decoder on Cohen no-report): DROPPED. It cannot be made blind-safe at a sensible cost.**
- Item 4 and round 20 #1 are published from 2026-12-08, so no author with repo or site access is blind. A fresh agent given only a frozen spec could fix the analysis choices, but the choice to run it, and its reading, would still be made by a thread that knows both outcomes.
- It also fails on power, whatever the blinding. The ds006171 early signal is weak (round 20 #1's label-free planted gate: early detection 0.30 if the Gabor VAN is local to the posterior ROI). The late signal is report-stage (screen at 300–330 ms). The Cohen target, face vs mask-only, cannot separate awareness from stimulus residue.
- It may be run only as a labelled descriptive appendix to round 20 #1.

**Ranked list**

1. **ORIGINAL (replication with a new control), TOP PICK: is the stimulus's location still coded late only when it is seen?**
   - **Question:** in ds006171, does left-vs-right Gabor decoding at 300–600 ms differ between seen and unseen trials at matched contrast?
   - **Data:** ds006171 no-cue task (CC0), raw BDFs on disk, 30 subjects. The answer positions are randomised and independent of Gabor side, so the report screen cannot create a side code.
   - **Rivals (stated first):** (a) late location code only when seen (broadcast, or attention moving to the detected location; not separable here, named together); (b) the code persists whether or not it is reported (unconscious maintenance, King 2016); (c) ocular: gaze drifts to the Gabor side (live: frontal-only late AUC is 0.519); (d) amplitude scaling: seen trials decode better everywhere, so the 100–250 ms window is the control and the test is the window × awareness interaction.
   - **Both outcomes:** SEEN-ONLY contradicts generic unconscious maintenance in a dataset where unseen orientation is at chance. PERSISTS shows stimulus information outliving the report, and with #2 it would dissociate content from the late positivity.
   - **Kill test (label-free):** pseudo-seen at each subject's real count. Equal world: "no difference" in ≥ 95%. Seen-only world: late segments swapped across sides within pseudo-unseen trials, detection ≥ 0.80. Ocular gate: HEOG-only decoding, and posterior decoding after HEOG regression, must leave the late AUC above 0.5.
   - **Estimated power at real size:** seen-only predicts seen − unseen of about 0.053 AUC on posterior channels against a group SE of about 0.018 (z 3.0, power about 0.85), and about 0.096 on all channels (z > 5). A half-strength unseen code: about 0.4. Chance the ocular gate passes: about 0.6 (posterior late dz is only 0.52).
   - **Prior art (unverified):** Salti 2015 (location decoding; seen > unseen from 270 ms; unseen-correct decodable to 800 ms) and King 2016 (unseen orientation maintained) did this with MEG and masks. No search hit used an unmasked Gabor at matched contrast, or raised the ocular rival for awareness decoding.
   - **Value 7, about 3.5 h (0.7 h if the gate fails). Score 1.5.**

2. **ORIGINAL: does the late seen-trial positivity depend on what happened on the previous trial?**
   - **Question:** on seen trials in ds006171, is the 320–600 ms Pz positivity larger after an unseen or absent run than after a seen trial?
   - **Data:** ds006171 (CC0) epochs in `tg_jitter_audit/out/prep` plus the events files. Secondary: Cohen SOA-50 report epochs with the previous trial's SOA and answer from the marker files (derived statistics only).
   - **Rivals:** (a) fixed ignition signature: no history effect, within ±25%; (b) context updating or surprise: larger after unseen runs, growing with run length; (c) slow state drift with graded selection: larger after seen; (d) staircase: contrast falls after a seen trial, so contrast is a covariate and history is taken within hemifield. Answer positions are randomised, so response repetition is not a rival. The screen is the same in every history cell.
   - **Both outcomes:** (b) says the late positivity tracks expectation, not seeing, even in a report task. (a) says it behaves like a fixed marker. (c) points to slow state.
   - **Kill test (label-free):** real answer sequences circularly shifted by ≥ 50 trials against the EEG; planted positivity on pseudo-seen trials at 3.2 µV (upper bound) and 2.4 µV, modulated ±25% by history. Pass: detection ≥ 0.80, and false calls ≤ 5% with no modulation (this also tests drift × streaks).
   - **Estimated power at real size:** about 70 seen trials per history cell gives a group SE of about 0.25–0.28 µV. A 25% modulation is 0.8 µV at 3.2 µV (power about 0.8) and 0.6 µV at 2.4 µV (about 0.63). The real modulation size is unknown; oddball work reports 20–40%. Cohen secondary: about 0.5 at 30%.
   - **Prior art (unverified):** oddball sequence and target-to-target-interval effects on the P300 are dense (Gonsalvez & Polich 2002; Sommer 1998). No hit tests the previous trial's seen/unseen report on the late positivity in near-threshold detection.
   - **Value 6.5, about 3 h. Score 1.4.**

3. **AUDIT: does "unseen equals absent" at the late positivity have the power to exclude a graded account?**
   - **Claim audited:** misses equal correct rejections at the P3b, so access is all-or-none (Sergent 2005; Del Cul 2007; for this dataset, the GitHub reanalysis's BF10 of 0.2). The generic flaw: a null on about 36 catch trials is read as equivalence, with no graded prediction to test against.
   - **Data:** ds006171 (CC0). R = (miss − CR) / (hit − CR) at Pz, 320–600 ms. Miss and CR give the same answer on the same screen, so the screen cancels.
   - **Rivals:** (a) all-or-none, R ≤ 0.12; (b) the late signal is linear in a graded decision variable: R about 0.42 at equal variance from this dataset's rates (hit 0.47, false alarm about 0.03), about 0.30 at unequal variance; (c) the positivity follows the answer and not the evidence: R about 0, which is not separable from (a). So only R > 0 splits theories; R ≈ 0 gives a bound.
   - **Kill test (label-free):** `ds006171_r/killtest.py` logic at the late window, plants R = 0, 0.30, 0.42, criteria fixed before running.
   - **Estimated power at real size:** group SE of miss − CR is about 0.27 µV (7.4 µV trials, about 30 kept CRs, 30 subjects). At R = 0 the half-width is about 0.17, so the old 0.12 bar fails, but a cut at 0.25 is met in about 0.75–0.85. Rejecting R = 0 has power about 0.9 at R = 0.42 and about 0.77 at 0.30.
   - **Governance flag:** round 19 #3 was dropped with "no re-cut". This is a new window and a new question, but it needs a coordinator ruling before any work. If refused, skip it.
   - **Prior art (unverified):** Schröder 2021 argues the P300 is post-perceptual in touch. No hit quantifies miss vs CR against a graded prediction.
   - **Value 4, about 2 h. Score 1.4 (after the flag).**

4. **ORIGINAL: do unreported stimuli slow the "no" answer, and does it grow with stimulus strength?**
   - **Question:** is a miss slower than a correct rejection, with a dose–response over stimulus strength?
   - **Data:** behaviour only. ds006171 events (CC0); Cohen marker files, all SOAs (derived statistics only); Sergent `trialinfo` timing columns if they hold response times (CC BY 4.0, to check).
   - **Rivals:** (a) high-threshold, all-or-none: miss = CR, flat across strength; (b) graded evidence near the criterion: misses slower, more so at higher strength; (c) delayed report absorbs the difference, so a null in ds006171 alone is not informative (the screen comes 250–350 ms later with randomised positions).
   - **Kill test (label-free):** miss/CR labels shuffled within subject, a planted slowing of 1.5% and 3%.
   - **Estimated power at real size:** ds006171 group SE is about 0.8–1% of response time. At 3% power is about 0.9; at the 1.6% hit-vs-miss gap Schröder 2021 reports, about 0.4–0.5. Honest overall: about 0.6, resting on Cohen's dose–response.
   - **Prior art (unverified):** latency–distance work from the 1970s and Waszak, Cardoso-Leite & Gorea 2007 (speeded responses split by hit, miss and CR). A positive result is a replication in awareness datasets; a tight null across three paradigms would be new.
   - **Value 4, about 2 h. Score 1.2.**

5. **ORIGINAL: is the late auditory response later for weaker sounds that were still heard?**
   - **Question:** among heard trials in Sergent 2021, does the late decoder component's latency shift with SNR at matched audibility rating?
   - **Data:** `datasets/local/sergent2021_decoded` (18 subjects, about 850–930 trials each, diagonal decoder output at 500 Hz; CC BY 4.0). Not CC0, so it ranks below near-ties.
   - **Rivals:** (a) fixed-latency ignition: no shift; (b) accumulation to a bound: later at lower SNR, same amplitude; (c) graded: amplitude changes, latency fixed; (d) decoder artefact: the per-time decoder is trained on the strongest level, so a smaller response can look later. The kill test must show that amplitude-only plants give no latency call.
   - **Kill test (label-free):** stimulus-absent trials as noise, an analytic late bump planted at real counts per level, shifts of 0, 30 and 60 ms and an amplitude-only world. Jackknife 50%-area latency.
   - **Estimated power at real size:** decoder d′ about 1.2 at the top level gives a group latency SE of about 10 ms per level pair. Power about 0.8 at 40 ms, about 0.5 at 25 ms; it falls at the lowest levels, where heard trials are few.
   - **Prior art (unverified):** P3 latency grows as detectability falls (1978 and 1981 threshold-detection papers; Polich). Whether Sergent 2021 tested latency by SNR within heard trials is unclear from the snippets; read the paper first.
   - **Value 6, about 4 h. Score 1.1.**

**Considered and dropped by the planner (power arithmetic, no data read):**
- Previous-trial report shifting the all-trial VAN (Cohen): predicted 0.06 µV against a group SE of 0.23 µV.
- Item-level seen rate vs no-report VAN across the 40 faces: predicted item SD 0.1 µV against a 0.7 µV item SE; it also touches item 4.
- Single-trial VAN-to-P3b coupling within seen trials: maximum r about 0.03, with shared noise as a confound.
- Report-screen VEP after seen vs unseen: not identifiable without a screen trigger.
- Staircase-history audit of prestimulus alpha: the effect size is not on record and the retained-share CI would be about ±0.5.
- Cohen VAN left vs right hemisphere: powered (about 0.8 at 0.45 µV) but low theory value, and the same family as the dropped topography study.
- Late code vs decision build-up (27 Nov list): prior art dense (Twomey 2015, Pereira 2021).

**Do first (top pick, #1):** re-run the label-blind ds006171 prep keeping the HEOG and VEOG channels (raw BDFs on disk, about 15 min), then the label-free ocular gate on all Gabor trials: HEOG-only side decoding, and posterior decoding after HEOG regression, at 300–600 ms. If the posterior late AUC no longer exceeds 0.5, drop #1 and go to #2. If it holds, read Salti 2015 and King 2016 in full, then write the prereg.
- **Round 21 #1 (late location code only when seen?): sealed (e5cdc5c) and run once. INCONCLUSIVE.**
  - At matched contrast, seen trials decode the Gabor's side better in both windows: early +0.127, late +0.083, interaction −0.044.
  - Unseen trials keep a late side code: AUC 0.540 [0.517, 0.564], p .002. HEOG is at chance on unseen trials.
  - On seen trials gaze moves toward the Gabor (HEOG late 0.612), so the late seen − unseen difference is not interpreted.
  - Write-up: `experiments/late_location/RESULTS.md`.
  - Next: round 21 #2 (does the previous trial change the late positivity?).
- **Round 21 #2 (does the previous trial change the late positivity?): DROPPED before sealing.**
  - Kill-test detection for a 25% modulation was 0.78 at 3.2 µV (an upper bound) and about 0.56 at 2.4 µV, against a gate of 0.80. False calls were 0.053–0.056, against 0.05. No re-cut.
  - Label-free side note (descriptive only): late Pz amplitude carries over between consecutive trials (−0.085 µV per µV, t −4.5). Any future history analysis on this dataset must subtract an unseen-trial or catch baseline.
  - Next: round 21 #4 (do unreported stimuli slow the "no" answer?; behaviour only). Round 21 #3 waits on a coordinator ruling about round 19 #3's "no re-cut".
- **Round 21 #4 (is a miss slower than a correct rejection?): SEALED (bc4c7da, hashes 2026-12-07T21:09:33Z).**
  - Primary: Cohen, levels with a not-seen rate ≥ 0.9. The kill test passed, including the short-lapse worlds the independent review added: false calls ≤ 0.035, detection at 3% 1.00.
  - The sealed run.py refuses to run before the Cohen hold ends, so the single run happens at 2026-12-08T00:01Z.
- **Round 21 #5 (later auditory response for weaker heard sounds?): DROPPED before sealing.**
  - Kill-test detection of a 40 ms brain delay was 0.52 (gate 0.80). The decoder, trained on the top level, halves a real delay. All no-shift worlds gave ≤ 0.018 false calls.
  - Still blind: no audibility-by-level decoder output was read.
- **Round 21 status:**
  - #1 run: INCONCLUSIVE, unseen late code persists.
  - #2 and #5 dropped at their kill tests.
  - #4 sealed; its single run is at 00:01Z.
  - #3 waits on a coordinator ruling.
  - Next: Fable round 22.

### Fable round 22 (2026-12-07)
Four studies, all on ds006171 (CC0) files already on disk; zero download. Mix: 3 original, 1 audit. **Ranked strictly by estimated power at real effect sizes**, not by value. Prior art is from 3 web-search summaries plus memory: **unverified** until full texts are read. No seen/unseen answer was read for this plan; the only labelled numbers used are the published round 21 #1 results.

**Why this round looks different.** The last eight candidates mostly died because the measure was a small ERP difference or a latency. Every study below rests on left-vs-right Gabor decoding, which is already above chance at z > 3 in each class and each window, or on behaviour with about 340 trials per subject.

**Planner's label-free anchors** (throwaway scripts, 30 subjects with ≥ 100 kept Gabor trials, `tg_jitter_audit/out/prep_eog`, Gabor side and orientation codes only; 37 posterior channels, EOG regressed out within folds, shrinkage LDA, 5-fold):
- **Three stages of the side code** (62 ms bins, train on one stage, test on another; AUC, group SE):

  | Train ↓ / test → | E 100–225 ms | M 225–475 ms | L 475–790 ms |
  |---|---|---|---|
  | E | 0.571 (0.015) | 0.503 (0.008) | 0.516 (0.008) |
  | M | 0.508 (0.010) | 0.522 (0.008) | 0.499 (0.008) |
  | L | 0.533 (0.014) | 0.496 (0.009) | 0.516 (0.010) |

  - The middle stage uses a code of its own: it does not transfer to or from E or L.
  - The late stage re-uses the early pattern (L → E 0.533, z 2.5; E → L 0.516, z 1.9).
- **Stage decoders with all bins of a window as features:** E 0.595 (SE 0.019), M 0.548 (0.013), L 0.552 (0.009). Before onset: 0.499.
- **Gaze (HEOG, right minus left Gabor, all trials):** flat to 380 ms, 0.7 µV at 444 ms, peak 4.0 µV at 631 ms, back to zero by 756 ms. The report screen comes on at 300–330 ms, so the look toward the Gabor's side **follows the screen**; it is not a reflex to the Gabor.
- **Late side code on gaze-quiet vs gaze-moving halves** (median split on unsigned HEOG shift): quiet 0.562 (0.011), moving 0.539 (0.010); quiet − moving +0.023 (0.012). Stage M: 0.562 vs 0.534. So across all trials the late code is not carried by trials with large eye movement. The crude split also sorts trials by noise, so this is a hint, not a result.
- **Orientation (vertical vs horizontal, within side):** 100–475 ms 0.536 (0.014), L 0.525 (0.009). Weak.
- **Contrast spread within subject:** SD of ln contrast 0.145; 90th/10th percentile ratio 1.46.
- **Unseen-to-all scaling used below** (from round 21 #1, public): unseen keeps 0.59 of the all-trial late effect (0.040 of 0.068) and 0.42 of the early one. Group SE for an unseen-only AUC: 0.012 at 102 trials, so about 0.011 at the roughly 150 kept unseen trials.

**Ranked list**

1. **AUDIT, TOP PICK: is the late location code of a seen stimulus carried by the eyes? Power about 0.90.**
   - **Claim audited:** a stronger late location code (or a lateralised late negativity) on seen trials reflects cortical broadcast or maintenance (Salti 2015; Dembski 2021; our own round 21 #1, where the late seen advantage was left uninterpreted). The generic flaw: with a delayed report, people look back to where the seen stimulus was, and EOG regression removes only the corneo-retinal part of that.
   - **Question:** on seen trials in ds006171, how much of the late side code (0.623) is kept on trials with no look toward either side?
   - **Data:** ds006171 prep with EOG channels, 30 subjects, about 140 kept seen trials each. Seen trials only; no seen − unseen contrast is computed.
   - **Rivals (stated first):** (a) neural: the look-free trials keep the code (share ≥ 0.75); (b) gaze-borne: the code sits on the look trials (share ≤ 0.33, i.e. look-free seen trials fall to about the unseen level); (c) noise sorting: quiet trials are simply cleaner, which inflates the share. So the same split is run in stage E, where no look exists, as the reference; (d) HEOG too noisy to find the looks (median unsigned shift 19.6 µV against a 4–8 µV mean look), in which case the audit is blind and must say so.
   - **Both outcomes:** NEURAL removes the ocular rival from round 21 #1 and licenses stage L in study 2. GAZE-BORNE is a warning for every delayed-report decoding result, including ours.
   - **Kill test (label-free):** a look detector on HEOG steps in 300–790 ms, checked on all Gabor trials (look direction must agree with Gabor side; nominal catch side must not). Then pseudo-seen sets at each subject's real seen count in two planted worlds. NEURAL world: untouched. GAZE-BORNE world: late segments swapped across sides on look-free trials. Pass: right call ≥ 0.80 in both, wrong call ≤ 5%, repeated with 30% of looks hidden from the detector.
   - **Power arithmetic:** share R = (AUC on look-free seen trials − 0.5) / 0.123. A look-free half is about 70 trials; the anchor shows halving trials raises the group SE by about 1.2, so SE(AUC) ≈ 0.019 and SE(R) ≈ 0.019 / 0.123 = 0.155.
     - NEURAL call needs the 95% lower bound above 0.5, i.e. R̂ > 0.755. If the truth is R = 1.0: z = 1.58, power 0.94. If R = 1.1, as the all-trial anchor suggests: 0.99.
     - GAZE-BORNE call needs the upper bound below 0.75, i.e. R̂ < 0.495. If the truth is R = 0.33: z = 1.06, power 0.86.
     - Chance the detector passes its kill test: about 0.65. If it fails, 0.7 h is spent.
   - **Prior art (unverified):** work on eye movements and awareness is about microsaccade **rate** (White & Rolfs 2016; White, Moreland & Rolfs 2022, "oculomotor freezing"). One search found no study testing whether a look toward a seen near-threshold stimulus carries late location decoding. Whether Salti 2015 controlled gaze is not known from the snippets; read it.
   - **Value 5, about 2.5 h. Score 5 × 0.90 × 0.65 ÷ 2.5 = 1.2.**

2. **ORIGINAL: which stage does an unreported Gabor reach? Power about 0.75.**
   - **Question:** the unseen late side code (0.540 over 300–600 ms) straddles two stages with unrelated codes. On unseen trials, is it the middle-stage code (225–475 ms), the late recurrence of the early pattern (475–790 ms), or both?
   - **Data:** ds006171, same prep. Stage decoders are trained on all Gabor trials in the training folds and scored on held-out unseen trials only. No seen − unseen contrast, and the 300–600 ms total is not re-tested.
   - **Rivals (stated first):** (a) second stage without report: unseen M above chance. The M code does not transfer from E, so this is processing beyond the first sensory response, of the kind the N2pc literature calls attention without awareness; (b) passive trace: unseen trials carry only the early pattern, seen again at L, with M at chance; (c) both stages, scaled down in proportion; (d) contamination by seen-but-unreported trials: see study 3; (e) decoders trained mostly on seen trials may not fit unseen ones, so unseen-only decoders are the stated secondary.
   - **Both outcomes:** M-ONLY says an unreported stimulus is transformed into a second code yet never reported. L-ONLY says only the sensory pattern lingers or returns. BOTH says the full sequence runs at reduced strength, which points to graded processing over a late all-or-none gate.
   - **Kill test (label-free):** pseudo-unseen sets at each subject's real unseen count. Each stage's code is thinned to 0.59 strength by swapping that stage's segment across sides in 41% of trials. Three planted worlds: M-only, L-only, both. Pass: right call ≥ 0.80 in the two one-stage worlds, a false one-stage call ≤ 5% in the both world.
   - **Power arithmetic:** all-trial stage AUCs are M 0.548 and L 0.552; SE for unseen-only scoring is about 0.011 per stage and 0.016 for M − L.
     - One-stage worlds: the known 0.040 must sit in one stage, so that stage is about 0.555 and the other 0.50. Stage test z = 5.0. M − L z = 0.055 / 0.016 = 3.4, power 0.93.
     - Both world (0.59 scaling): M 0.528 (z 2.5), L 0.531 (z 2.8). Each passes alone in about 0.71 and 0.80, both together in about 0.55; at least one in 0.9.
     - Weighted over the three worlds: about 0.75. Chance the kill test passes: about 0.6.
   - **Not powered, so descriptive only:** temporal generalisation of the unseen code (E ↔ L on unseen is predicted at 0.517 against an SE of 0.016, z 1.0) and its topography (frontal late AUC is 0.519 on all trials, so about 0.51 on unseen, z < 1). **These are the two follow-ups the coordinator suggested; on the arithmetic they are blind, and the stage contrast is the powered form of the same question.**
   - **Prior art (unverified):** King, Pescetelli & Dehaene 2016 (MEG, masked gratings) compared sustained and dynamic models with temporal generalisation and report that early estimators generalise only weakly on unseen trials. Salti 2015 decoded location for seen and unseen-correct trials. Woodman & Luck 2003 (from memory) found an N2pc for masked, unreported targets. No hit separates a second-stage code from a recurring early pattern on unseen, unmasked stimuli.
   - **Value 7.5, about 3 h. Score 7.5 × 0.75 × 0.6 ÷ 3 = 1.1.**

3. **ORIGINAL: could seen-but-unreported trials explain the unseen code? Gaze as a contamination meter. Power about 0.6.**
   - **Question:** if the unseen late code came from a minority of trials that were really seen, the unseen class would also show part of the seen-trial look toward the Gabor. Does it?
   - **Data:** ds006171, HEOG and posterior decoder outputs, seen and unseen classes, one joint bootstrap over subjects.
   - **Rivals (stated first):** (a) contamination: a share p ≥ 0.33 of unseen trials behave like seen ones (0.040 / 0.123 = 0.33 is the share needed to produce the whole unseen code); (b) a real code on unreported trials: p near 0; (c) the look follows the "yes" decision and not the seeing, so misreported trials would not look either. Rival (c) cannot be excluded here, so the claim is limited to trials that are seen-like in eye behaviour.
   - **Both outcomes:** p clearly below 0.33 removes the cheapest deflation of the unseen code. A p compatible with 0.33 means the round 21 finding must be reported as possibly a labelling effect.
   - **Kill test (label-free):** pseudo-unseen sets built from pseudo-seen and look-free trials at planted p = 0, 0.33 and 0.5, with the all-trial look template added to the planted share. Pass: rejection of p ≥ 0.33 in ≥ 0.80 at p = 0, in ≤ 5% at p = 0.33.
   - **Power arithmetic:** D = (HEOG AUC unseen − 0.5) − 0.33 × (HEOG AUC seen − 0.5). With the public numbers (0.493, SE 0.016; 0.612, SE 0.022; share 0.33, SE 0.106): SE(D) = √(0.016² + (0.33 × 0.022)² + (0.112 × 0.106)²) = 0.021.
     - If the truth is p = 0, D = −0.037, z 1.74, one-sided power 0.54.
     - A step-based look measure (study 1's detector) should lift the seen HEOG AUC toward 0.65; then D = −0.050, z 2.2, power 0.72. Taken as about 0.6.
     - The public summary numbers already give z ≈ −2.05, so the sealed run mainly adds the joint bootstrap and the better detector. It is not a blind test of a new quantity, and is labelled so.
   - **Prior art (unverified):** criterion contamination of "unseen" classes is a standard objection (from memory: Eriksen 1960; Peters & Lau 2015). The searches found no use of gaze behaviour as the meter.
   - **Value 5, about 1 h on top of study 1. Score 5 × 0.6 ÷ 1 = 3.0 as an add-on; it cannot run before study 1's detector exists.**

4. **ORIGINAL: does an unreported Gabor change detection at the same place on the next trial? Power about 0.4.**
   - **Question:** after an unseen Gabor on one side, is the next Gabor detected more (or less) often on the same side than on the other?
   - **Data:** ds006171 events files only (35 subjects, about 344 Gabor trials each). Behaviour only.
   - **Rivals (stated first):** (a) location trace helps: same side > other side; (b) adaptation or inhibition of return: same side < other side; (c) no consequence: the late unseen code is inert for later behaviour; (d) staircase: if contrast is adjusted per side, a miss raises the next same-side contrast. Contrast is therefore matched within side, and (d) is checked first from the contrast column alone. The same contrast after a **seen** Gabor is the positive control.
   - **Both outcomes:** a same-side effect after unseen trials gives the unseen code a behavioural consequence. A tight null with a clear effect after seen trials says the code is kept but not used.
   - **Kill test (label-free):** responses shuffled within subject, side and contrast bin; planted same-side changes of 1.5 and 3 points. Pass: detection ≥ 0.80 at 3 points, false calls ≤ 5%.
   - **Power arithmetic:** about 150 Gabor trials follow an unseen Gabor, 75 per cell. Per-subject SE of the difference = √(2 × 0.25 / 75) = 0.082; group SE = 0.082 / √35 = 0.014.
     - At 3 points: z 2.2, power 0.59. At 1.5 points: z 1.1, power 0.19. The real size is not on record; taken as about 0.4.
     - **Rule: run the kill test only. If detection at 3 points is below 0.80, drop without a re-cut.**
   - **Prior art (unverified, from memory, not searched):** inter-trial location priming and serial dependence in detection are dense for seen stimuli (Maljkovic & Nakayama 1996; Fründ 2014). The unseen-trial version in near-threshold detection was not found.
   - **Value 5, about 1.5 h. Score 5 × 0.4 ÷ 1.5 = 1.3.**

**Considered and dropped by the planner (power arithmetic; label-free anchors only):**
- Temporal generalisation or topography of the unseen code as a study of its own: z about 1 (see study 2).
- Orientation code on unseen trials (location only, or content too?): all-trial AUC 0.536, so about 0.515–0.52 on unseen against an SE of 0.014; z about 1.2.
- Which stage scales with contrast: top vs bottom contrast tertile predicts an E gap of 0.030 against an SE of 0.015 (z 2.0), stage interaction z 1.5. Without labels a late all-or-none stage also rises with contrast, so the rivals do not separate.
- Mixture test on unseen decoder evidence (a seen-like minority vs a uniform shift): single-trial d′ is 0.44; the bifurcation rounds showed this is blind.
- Unseen code split by the speed of the "no" answer: response time is a noisy proxy (log SD 0.21), power about 0.3, and it sits close to round 21 #4's sealed question.
- Cohen: projecting seen and unseen onto the face-vs-mask-only axis. It is round 19 #1's R in decoding form and is entangled with item 4's known outcome.
- When the look toward a seen Gabor starts: already answered by the label-free anchor (after the screen).
- Early seen advantage explained by prestimulus lateralised alpha: prior art dense (Melcón 2024 on this dataset), and the known effect is too small to explain +0.127, so only one outcome is likely.
- Confirming the late re-use of the early pattern: z 2.5 in the anchor, but all 30 subjects have now been looked at and no fresh lateralised dataset is on disk. It is reported inside study 2 as a label-free description.
- ds001810 and Sergent decoded outputs: no measure there is both strong (ds001810 decoder 0.53) and unused.

**Do first (top pick, #1):** write the HEOG look detector and run its label-free check on all Gabor trials in `prep_eog` (about 30 min, 1 process): looks in 300–790 ms must point to the Gabor's side above chance, and on catch trials must not follow the nominal side. Then run the two planted worlds. If the right-call rate is below 0.80 in either world, drop #1 and #3 and go to #2, which needs no look detector for its unseen-only tests. If it passes, read Salti 2015's eye-movement methods in full, write the prereg and seal.
- **Coordinator ruling (2026-12-07): round 21 #3 REFUSED as a confirmatory test.**
  - It uses the same data and the same miss − CR contrast as round 19 #3 (dropped, no re-cut). Moving the bar from 0.12 to 0.25 after seeing that 0.12 fails on power is a re-cut.
  - Allowed: R over 320–600 ms as a description only (point estimate and 95% CI, no call, no cut), under the estimate-only rule hashed in van_allornone §9. It goes to the bottom of the list.
  - Approved order:
    1. 00:01Z: publish item 4 and round 20 #1;
    2. the single round 21 #4 run;
    3. round 22 #1, look-detector check first.
- **Round 21 #3, description only (2026-12-07 21:58Z, `experiments/late_r_describe/`):**
  - R at Pz 320–600 ms is −0.12 [−0.57, 0.17], N 27; hit − CR is +3.06 µV.
  - There is no call. The interval covers 0 and 0.12 and lies below 0.30 and 0.42 (context only).
- **Round 22 #1 (eye_location) DROPPED (2026-12-07 ~22:10Z).**
  - The look detector passed its check: 0.535 of looks point to the Gabor's side.
  - The kill test failed one gate: WEAK world false GAZE-BORNE 0.051, against a limit of ≤ 0.05. Dropped with no re-cut.
  - Label-free side finding: round 21 #1's "HEOG-only" figures were HEOG + VEOG, and VEOG carries side on look-free trials. A correction is appended to `late_location/RESULTS.md`.
  - Next: round 22 #2 (which stage does an unreported Gabor reach?).
- **Round 22 #2 (unseen_stage) DROPPED (2026-12-07 22:40Z).**
  - Spec gates passed: one-stage detection 0.91 / 0.89, false one-stage calls ≤ 0.046.
  - The builder's own pre-run gate failed: REVERSED in the null world 0.073, against ≤ 0.05.
  - Drop on fail, no re-cut. Round 22 #3 was dropped with #1.
  - Next: round 22 #4 (next-trial same-place priming, behaviour only; kill test only, drop if detection at 3 points < 0.80), with Fable round 23 planned in parallel.

### Fable round 23 (2026-12-07 ~22:50Z)
Full list: `experiments/rules/round23_draft.md`. Gates are checked by arithmetic against their null worlds; false-call limits are ≤ 0.07, against an expected 0.025.
1. **ORIGINAL, top pick:** in Sergent 2021, on no-sound trials, is the late (250–600 ms) decoder output higher when audibility is rated ≥ 1 than when it is rated 0? Calls: report-bound or stimulus-bound. Power 0.92; score 2.4.
2. **AUDIT:** in ds006171, is round 21 #1's early seen advantage at "matched contrast" a slow-state effect created by the staircase? Power 0.95; score 1.7.
3. **ORIGINAL:** in ds006171, is a stimulus that will be seen coded better at 100–162 ms, or only from 162 ms? Runs only if #2 does not return slow-state. Power 0.85.
4. **ORIGINAL:** in Sergent 2021, at a matched sound level, is the 100–250 ms response larger when the sound is heard? Power 0.7.
- Next: build #1, with its label-free kill test first. Round 22 #4 is being built in parallel.
- **Round 23 #1 (false_alarm_late): sealed (3f4a7f0) and run once. Result: STIMULUS-BOUND (narrow sense).**
  - Late D on no-sound trials, rated ≥ 1 vs 0, is +0.046 [−0.055, 0.148] (N 17).
  - Dose check (≥ 3 vs 0) is +0.158 [−0.018, 0.334]. Its upper bound is ≥ 0.27, so the pre-stated rule says this is not read against report-bound.
  - A seal slip was caught by the guard: zsh did not split the file list, f026300 had a malformed HASHES line, and no run happened. It was fixed in 3f4a7f0.
- **Round 22 #4 (next_trial_priming) DROPPED.** Detection at 3 points was 0.48 (gate ≥ 0.80) and false calls at 0 were 0.068 (gate ≤ 0.05). Every subject's contrast follows a per-side staircase. Round 22 is now spent.
- **Round 23 #2 (slow_state_audit): sealed (a413fdf) and run once. Result: TRIAL-SPECIFIC.**
  - Within 39 s same-side strata, D_w is +0.119 [0.084, 0.155] (N 29). The slow-state gap (matched − D_w) is +0.011 [−0.012, 0.035].
  - Round 21 #1's early seen advantage is not a staircase artefact.
  - Next: round 23 #3 (that condition is met).
- **Round 23 #3 (first_response): sealed (faf9498) and run once. Result: FIRST-PASS, with no tags.**
  - D1 (W1, true about 119–166 ms) is +0.090 [0.054, 0.126]; D2 is +0.094; W0 control +0.006 (N 29).
  - **General caveat found by the review:** all 64 Hz `prep_tg` epochs lag their time labels by about 6.8 ms. This applies to round 21 #1, round 23 #2 and round 23 #3; window labels there are nominal.
- **Round 23 #4 (early_heard) DROPPED at its kill test.** In the no-effect world, the upper bound fell below 0.08 in only 0.752 of runs (gate ≥ 0.80). The other gates passed. No re-cut. Round 23 is now spent: #1 STIMULUS-BOUND (narrow), #2 TRIAL-SPECIFIC, #3 FIRST-PASS, #4 dropped.

### 2026-12-08 00:01Z: Cohen hold ended; held outcomes published
- **Hold terms checked:** the hold lasted until Cohen replied on reuse terms or until 2026-12-08. The send log shows the email was sent and no reply has been seen, so the hold ended at 2026-12-08T00:00Z. Trial-level Cohen features are still not committed, because the data carry no licence.
- **Item 4 (cohen_fixed_soa): INCONCLUSIVE.** DD_norm 0.92 [0.26, 1.63], with power 0.24–0.31, as the prereg said it would be. See `RESULTS.md` and `out/s4_*`.
- **Round 20 #1 (xfer_cohen_ds006171): EARLY TRANSFER,** with the early window tagged "F not excluded".
  - Late transfer is robust: 0.607 [0.583, 0.631].
  - Early transfer is weak: 0.527 [0.505, 0.551].
  - The late window overlaps the ds006171 report screen, so it reads as a shared report-stage signature.
  - The post-hoc appendix and harness are under `posthoc/`. `PRIVATE_APPENDIX.md` is the hashed ceiling appendix, published verbatim (sha256 627f7e12…).
- **Round 21 #4 (miss_slowing): run once at about 00:02Z. Result: FASTER (Cohen, primary).**
  - At never-seen SOAs (17 and 33 ms), M is −0.90% [−1.55, −0.24] (N 39), measured from mask onset.
  - This fits the head-start rival. It gives no support for all-or-none, and the physical difference between displays is not excluded.
  - ds006171 and Sergent are descriptive only and point in opposite directions.

### Fable round 24 (2026-12-08 ~00:20Z)
Full list: `experiments/rules/round24_draft.md`. All four studies use the Sergent 2021 decoded outputs (CC BY 4.0, already on disk).
1. **ORIGINAL, top pick:** among faint vowels rated "not heard" (< 3), is the late pattern higher when the vowel is named correctly? Calls: LINKED-BELOW-CUT / BELOW-FULL-SIZE. Power 0.92; score 2.4.
2. **AUDIT:** at a fixed level, is the late heard-vs-unheard difference made by drift over the session, or does it hold inside 7-minute blocks? It must run after #1 is sealed. Power 0.97.
3. **ORIGINAL, label-free:** is the late pattern to a threshold sound larger or smaller just after a loud trial? Power 0.7.
4. **ORIGINAL, behaviour only:** is a sound that was not there reported more often just after a loud trial? Power 0.6.
- **Governance (coordinator thread):** the planner flagged #3 and #4 as close to earlier work. Neither is a re-cut under the 2026-12-07 ruling's test (same data and same contrast after a look):
  - #3 vs round 21 #2: different dataset, and a stimulus factor rather than the previous report;
  - #4 vs round 19: that was a one-line rejection at planning, with no look.
  - Both stay, ranked below #1 and #2.
- **Round 24 #1 (below_cut_identity): sealed (dc2de5d) and run once. Result: BELOW-FULL-SIZE.**
  - D_late, correct − incorrect naming below the cut, is +0.044 [−0.039, 0.127] (N 18). With answer terms the upper bound is 0.129 < 0.15.
  - Rated 1–2 vs 0 is +0.111 [0.012, 0.210] (no call).
  - Round 24 #2 (session-drift audit) may now proceed.
- **Round 24 #3 (after_loud): sealed (6b0dff6) and run once. Result: FLAT-WITHIN-25%, no tags.** D is +0.013 [−0.064, 0.090] (N 18).
- Round 24 #2: the kill test passed (4/4) and a pre-seal review is running.
- **Round 24 #2 (session_drift_audit): sealed (ff19811) and run once. Result: NO-CONTRAST, by rule.**
  - The label is set because D_all is 0.87 [0.70, 1.04] and its lower bound did not clear 0.73.
  - D_w is 0.869 and the gap is +0.002 [−0.028, 0.031]: the late difference is not made by session drift.
- **Round 24 #4 (after_loud_fa): sealed (35572a7) and run once. Result: FLAT-WITHIN-8.** D is +0.022 [−0.013, 0.056] (N 18).
- **Round 24 is now spent:** #1 BELOW-FULL-SIZE, #2 NO-CONTRAST by rule (gap +0.002), #3 FLAT-WITHIN-25%, #4 FLAT-WITHIN-8. Round 25 planning is running.

### Fable round 25 (2026-12-08)
Full list: `experiments/rules/round25_draft.md`. The data source is new: Eklund, Gerdfeldter & Wiens 2019 "AAN4" (figshare 10.17045/sthlmuni.8281406, CC BY 4.0).
1. **ORIGINAL, behaviour, top pick:** does a missed tone change how fast people press "not heard", compared with trials that had no tone? Uses the AAN4 logs (0.5 MB). Power 0.75; score 2.5. It follows round 21 #4 with no mask.
2. **ORIGINAL, behaviour:** in blocks where a fixed tone is heard more often, do false reports rise too? Same logs. Power 0.6.
3. **AUDIT:** what share of the heard − unheard negativity sits in slow state? Needs the AAN4 EEG (16.7 GB), and the outcome is foreseeable. **Parked: the download is too large without an exception.**
4. **ORIGINAL:** does an unheard click still carry its side in the EEG? Needs a 3.8 GB sister set and is conditional, with power 0.35. **Parked.**
- **Prior-art flag (unverified):** Eklund et al. 2020 may be prior art for round 24 #1. To check before any site write-up.
- Next: build #1 (logs only).

### Coordinator method check (2026-12-08)
- **Round 20 #1 red team:** an independent Fable agent, briefed only with DESIGN, code, data and out/, is checking leaks (transductive scaling, dataset overlap, timing, montage), stimulus residue and the as-run vs to-spec kill-test history. Its verdict will go in `xfer_cohen_ds006171/RED_TEAM.md` and RESULTS.md. Until then nothing builds on it.
- **Multiple-testing ledger:** rows for all of rounds 20-24 are now in `docs/test_ledger.csv` (10 sealed, 8 dropped, 1 descriptive), via `experiments/rules/familywise.py`; explainer `docs/MULTIPLE_TESTING.md`.
  - Bonferroni across the 10 sealed calls (alpha 0.005 each). Four sealed calls do not survive: R20 #1 becomes LATE ONLY (early p .014), and R21 #4 FASTER, R23 #1 STIMULUS-BOUND and R24 #1 BELOW-FULL-SIZE become INCONCLUSIVE.
  - Each RESULTS.md has a family-wise section; site entries carry the note. Sealed verdicts stand as sealed and are marked tentative where they do not survive.
  - Rule from now on: rerun familywise.py after every sealed run; m grows.
- **Round 25 #1 (aan4_miss_rt) DROPPED at its kill test (2026-12-08).** False SLOWER calls of 0.73–1.00 in four of five lapse worlds (gate ≤ 0.07); all five gate, as in round 21 #4 v3. No re-cut. Ledger row added. Next: round 25 #2 (false_report_drift), built by Fable, kill test first.
- **Round 20 #1 red team: SURVIVES WITH CAVEATS (2026-12-08).** No leak, overlap, timing or montage error. Late is solid (access/report). Early is weak and not separable from the late axis: it fails with n 33 and fails family-wise. The kill test passed only on its second run, within MC error. Recorded in `RED_TEAM.md` and RESULTS.md with corrections. Building on round 20 #1 is allowed only for the late window.
- **Round 25 #2 (false_report_drift): sealed (f54d5af) and run once. BELOW-CRITERION-SIZE.** C +0.0032 [−0.0027, 0.0092] vs the 0.0106 bound, N 52. Family-wise (m 11): INCONCLUSIVE, so tentative. Next: round 25 #3 needs a 16.7 GB download (AAN4 EEG); #4 needs 3.8 GB (LRclick) and an anchor check first.
- **Round 25 #3 (aan4_state_audit): sealed (25054f9) and run once. NO-STATE-PART-ABOVE-0.30.** G +0.061 [−0.084, 0.205] µV; D_all −1.55 (matches the authors per subject, r 0.994). Survives family-wise (m 12). Next: round 25 #4 anchor (LRclick) is running.
- **Round 25 #4 (lrclick_unheard_side) DROPPED at its anchor (2026-12-08).** Side AUC 0.540 (gate ≥ 0.575); projected SE 0.0083 (gate ≤ 0.008). No re-cut. Round 25 is spent: #1 dropped, #2 BELOW-CRITERION-SIZE (fw INCONCLUSIVE), #3 NO-STATE-PART-ABOVE-0.30, #4 dropped. Next: Fable round 26 planning.
- **Round 26 #1 and #2: sealed together (129f9da) and run once.** #1 ACCURACY-FOLLOWS + BELOW-SENSITIVITY-SIZE (ρ⁺ 0.032 [0.023, 0.041]); #2 FALSE-REPORTS-FOLLOW + BELOW-CRITERION-SIZE (C 0.0087 [0.0048, 0.0127]). Family-wise (m 14) each keeps only its positive half. Both positive halves need a red team; one is running. No site entry until then.
- **Round 26 red team: both SURVIVE WITH CAVEATS.** #1: robust co-movement, but a criterion world with rating-gated answers gives the same label, so "sensitivity drift" is withdrawn. About half is slow trend, and the stimulus gap was a centring artefact. #2: robust; AAN3 carries it; the below half is fragile (margin 0.0005). Site entries added with the caveats. Lesson for kill tests: include a rating-gated-answer criterion world whenever accuracy is read against ratings. Next: round 26 #3.
- **Round 26 #3 and #4 SHELVED (2026-12-08).** #3: kill test passed, but real power is about 0.25 (family-wise about 0.1) and a time-trend rival exists. #4: power about 0.4, nothing survives family-wise. Neither was sealed, so neither counts in m. Round 26 closed. Next: Fable round 27, with designs powered at the family-wise level.
