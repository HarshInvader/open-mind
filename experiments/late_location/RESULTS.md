# Is the Gabor's location still coded late only when it is seen? Result (round 21 #1)

Sealed 2026-12-07T20:19:06Z (commit e5cdc5c; hashes in `docs/prereg/HASHES.txt`, input manifest sha 3dde81be…). Run once at 20:19Z, `run.py run`, exit 0. Data: ds006171 (Melcón et al. 2024, no-cue task, CC0).

**Sealed verdict: INCONCLUSIVE.** Seen trials decode the Gabor's side better than unseen trials at matched contrast in **both** windows, by more early than late. Unseen trials keep a weaker side code that is still above chance at 300–600 ms.

## Result (30 eligible subjects; 5 excluded for < 100 kept Gabor trials, label-free)
One decoder (37 posterior channels, EOG regressed out within folds) was tested on contrast-matched seen and unseen pairs (mean matched Δ ln c 0.0002). Values are AUC.

| | seen | unseen | seen − unseen |
|---|---|---|---|
| early 100–250 ms | 0.668 [0.620, 0.716] | 0.541 [0.511, 0.574] | +0.127 [0.092, 0.161] |
| late 300–600 ms | 0.623 [0.592, 0.654] | **0.540 [0.517, 0.564], p .002** | +0.083 [0.049, 0.115] |

- **Interaction** (late difference minus early difference): −0.044 [−0.080, −0.004].
  - SEEN-ONLY needed a positive interaction; it is negative.
  - PERSISTS needed the late difference within ±0.05; it is +0.083.
  - So the call is INCONCLUSIVE, as specified.
- **Secondary checks:** within-class decoders and all 128 channels give the same call, with the same signs.

## Ocular check (reported)
- HEOG-only late side decoding: seen 0.612 [0.569, 0.656], unseen 0.493 [0.459, 0.523]; difference +0.119.
- **Participants' eyes move toward the Gabor's side on seen trials only.**
- The primary analysis regresses EOG out of every channel. But residual ocular signal could still feed the late seen − unseen difference, so that difference is not interpreted.
- The unseen late code is not explained by the eyes: HEOG is at chance on unseen trials.

## How to read it
- **Robust:** at matched contrast, posterior EEG still carries the location of an **unreported, unmasked** near-threshold Gabor 300–600 ms after onset (AUC 0.540). The eyes do not carry it, and the report screen cannot carry it, since answer positions are independent of side.
  - This replicates, in a different paradigm (no mask, low contrast), the masked-stimulus MEG findings of Salti 2015 and King 2016. Those are unread here; the citation comes from a search summary.
- **Not resolved:** whether the late code is *specifically* stronger when seen. The seen advantage is already larger at 100–250 ms. That fits rival d (seen trials carry a stronger early sensory response, which propagates) and an early awareness effect. Late gaze shifts on seen trials add a second confound.
- **We do not claim:**
  - a seen-only late code, or that awareness specifically sustains location information;
  - that unseen and seen codes are equal (they are not);
  - a separation of awareness from attention moving to a detected stimulus.
- **Kill test (before sealing):** EQUAL world 0.978 no-difference; SEEN-ONLY detection 1.00. The amplitude-linked null gave 5.5% false SEEN-ONLY calls (reported, `out/killtest_ampnull.json`).

## Files
- `out/result.json`
- `out/run_real.log`
- `out/killtest*.json`
- `out/ocular_gate.json`
- `DESIGN.md`

## Correction (2026-12-07, label-free finding from round 22 #1)
- **The mislabel:** the "HEOG-only" figures above (seen 0.612, unseen 0.493) were decoded from the HEOG **and** VEOG waveforms together; the code is `ocular_gate.py` and `run.py`, which stack both.
- **What round 22 #1's label-free check found:** on trials with no detected look, HEOG alone does not decode the Gabor's side (0.501), but HEOG + VEOG does (0.546). So part of this "ocular" signal is not a horizontal eye movement. Its source is unknown; it could be lateralised frontal EEG picked up at the VEOG pair (an unverified guess).
- **Restated:** the line "Participants' eyes move toward the Gabor's side on seen trials only" should read: "**The EOG channels carry the Gabor's side on seen trials only; how much of this is eye movement is not known.**"
- **Unchanged:**
  - The sealed verdict (INCONCLUSIVE).
  - The primary analysis, which regresses both EOG pairs out.
  - The point that the unseen late code is not carried by the EOG channels.

## Timing note (2026-12-08, from the round 23 #3 pre-seal review)
The 64 Hz resampling in `tg_jitter_audit/prep_tg.py` leaves data about 6.8 ms later than their time labels. Window names here are nominal: true sample centres are about 7 ms later. No call changes.

## Family-wise context (2026-12-08)
- This is one of 10 sealed confirmatory calls run in rounds 20-24 (ledger: `docs/test_ledger.csv`, script `experiments/rules/familywise.py`).
- Re-applying the sealed rule unchanged at a Bonferroni level across that family (alpha 0.0050 per study; intervals widened to match) gives **INCONCLUSIVE** — the same call.
- Detail: unseen late code p 0.0018 (secondary 'robust' claim) survives alpha 0.0050.
