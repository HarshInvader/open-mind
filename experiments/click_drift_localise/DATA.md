# Data: LRclick and AAN3 behaviour logs (Wiens lab, Stockholm University figshare)

Both records are CC BY 4.0. Everything is untrusted: the logs are read from the zips in memory as text by `run.py` under `python -I`; nothing is unpacked, executed or imported. No bundled script is run (the AAN3 scripts zip also holds `.pyc` files: never loaded).

## LRclick (already on disk since round 25)
- Record: figshare article 13067018, DOI 10.17045/sthlmuni.13067018.v1. Eklund R., Gerdfeldter B., Wiens S. (2021), Neuropsychologia 158:107910. Provenance of the whole record: `experiments/lrclick_unheard_side/DATA.md`.
- File read here: `datasets/local/r25_lrclick/AAN_LRclick_behavior_log.zip`, 125,592 bytes, md5 039b65662fe8a1fb6ed68b2a9116462c (= figshare), sha256 d12f496cb8138d55ef36811aa6c31d826734e20d61f1fe41331632d4f233bb56. Round 25 hashed it and never opened it.
- Members read: the 28 main logs `fpNN/AAN_LRclick_fpNN_Exp.txt` (columns fp, trial, cond, level, obj_key, sub_key, correct, aware; cond 0 left, 1 right, 2 no click). The calibration (`cal`) and validation (`Val`) logs are not opened.
- Task script (read as text, round 25 copy): `datasets/local/r25_lrclick/task_scripts/AAN_LRclick.py`. `make_trials`: sets of 20 = 9 left + 9 right + 2 catch, random order per set; `obj_resp` (arrow key) is collected before `sub_resp` (1–3); aware = rating ≥ 2.
- Exclusions: subjects 5 and 10, as in the authors' `analysis.py` (line 432) and paper (N = 26).
- Paper text: the PsyArXiv preprint (osf.io/bqjv6) was read for the behaviour section only, 2026-12-08: totals only, nothing over time.

## AAN3 (downloaded for this round, 2026-12-08)
- Record: figshare article 9724280, DOI 10.17045/sthlmuni.9724280.v1, one version, published 2020-05-28, read through `https://api.figshare.com/v2/articles/9724280`. "Open data: Is Auditory Awareness Negativity Confounded by Performance?" Eklund R., Gerdfeldter B., Wiens S. (2020), Consciousness and Cognition, doi 10.1016/j.concog.2020.102954 (the paper page returned 403; only the abstract was read: N = 28).
- Fetched with curl, generic User-Agent, no cookies, into the new empty folder `datasets/local/r26_aan3_logs/` (gitignored). md5 = figshare's for all three.

| File | Bytes | md5 | sha256 |
|---|---|---|---|
| AAN3_rawdata_log.zip | 140551 | 3fc348e1a70952982251575f30d24046 | 47cf1cfdb87809759f96e2ca7cd2f2a2a98ae69d785431d05d1f400e49bf3263 |
| AAN3_experiment_scripts.zip | 19052 | a069f3193fc9848338954523c64f48d4 | 7109f3ee2efe216eb1ac7935d633658bfb3b0adb60c1aa2bada801e6b28c0c1c |
| AAN3_README_figshare.txt | 6166 | 29cef92f0246f6df1b56fa7a369355f4 | ac3667fff09c13561970995b4b1030c03b21234253bcb9a3617875dc250a088d |

- Not downloaded: the EEG zip (7.5 GB; deferred by ruling 1), the EEG and analysis scripts, the results zip.
- Members read: the 28 main logs `fpNN/AAN3_fpNN.txt` (columns fp, trial, block, cond, level, subj_resp, obj_resp, aware, correct, trigger; cond 1 = 900 Hz, 2 = 1400 Hz, 3 = no tone). The calibration (`cal`) and validation (`val`) logs are not opened.
- Task script: `AAN3.py` in the scripts zip, read as text from the zip. `experiment()`: 40 × a random order of [1]×9 + [2]×9 + [3]×2; fixed levels sL, sH; `obj_def()` (up / down arrow) is called before `sub_def()` (1–3); aware = rating ≥ 2.
- Exclusions: none (28 of 28 pass the structure check, `out/pool_check.log`).

## What stays blind
- Study #1: which trial each `correct` belongs to. Study #2: which no-sound trial each false report belongs to. Label-free modes read totals of both and the ratings on stimulus trials.
- Input hashes: `inputs_manifest.txt` (the two log zips and `experiments/rules/evidence.py`).
