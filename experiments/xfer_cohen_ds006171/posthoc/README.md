# Post-hoc harness scripts (round 20 #1)

These are exploratory and not preregistered. They were run from a scratch directory against this folder's `out/` files. `run_shuffle.py` runs the sealed `run.py` pipeline with shuffled Gabor seen/unseen labels (3 seeds) and redirects the module's file writes, so the sealed `out/result.json` is never touched. `posthoc_r20.py` produces `out/posthoc_appendix.json`.
