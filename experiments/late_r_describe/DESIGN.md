# Round 21 #3, description only: late-window R = (miss − CR) / (hit − CR) in ds006171

Status: spec fixed and hashed before any answer-labelled value is computed (2026-12-07).
- **Coordinator ruling (2026-12-07):** round 21 #3 was refused as a confirmatory test because it is a re-cut of round 19 #3.
  - Allowed: a description only, under the estimate-only rule hashed in `../van_allornone/DESIGN.md` §9.
  - The output is a point estimate and 95% CI. There is **no call, no cut, no claim**, and no window, site or rule may be changed after the look.

## Spec
- **Data:**
  - ds006171 no-cue task (Melcón et al. 2024, CC0).
  - Epochs come from `../tg_jitter_audit/out/prep/<sub>.npz`, the existing label-blind prep: −200 to 1000 ms, 64 Hz, average reference, its `keep` rejection unchanged.
- **Site and window:**
  - The site is Pz. If Pz is absent, the subject is skipped and the skip is reported.
  - The measure is the mean over 320 ≤ t < 600 ms (the window Fable named for round 21 #3).
- **Labels:**
  - Trial i is the i-th stimulus row of events.tsv, joined as in `../late_location/run.py` `join()`, with the same asserts.
  - The answer is the next 124/125 before the next stimulus: hit = Gabor (11/12/21/22) + 124; miss = Gabor + 125; CR = catch (31/32) + 125. False alarms are not used.
- **Subject inclusion:**
  - At least 20 kept CR trials, at least 30 kept hits and at least 30 kept misses. These minimums are round 19 #3's, unchanged.
  - An answer-polarity assert checks the counts against `../ds006171_r/killtest.py` `counts()`.
- **Estimate:**
  - Group ratio of means: mean over subjects of (miss − CR), divided by the mean of (hit − CR).
  - 95% CI from a percentile bootstrap over subjects (10,000 resamples, seed 20261208).
  - Also reported, descriptive only: the group means and CIs of hit − CR, miss − CR and hit − miss in µV, and N.
- **Context, not a test:**
  - The round 21 #3 note listed rival values: all-or-none ≤ 0.12; graded ≈ 0.30–0.42; answer-following ≈ 0.
  - The write-up states whether the CI excludes each value. It does not choose between theories, because the kill test for this contrast failed at the planned bar (round 19 #3) and the refusal stands.
- **No kill test is run**, since nothing is called. Round 19 #3's kill test showed a wide R interval (half-width 0.46 at the VAN window), so a wide CI is expected.
