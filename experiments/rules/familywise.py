"""Multiple-testing ledger for rounds 20-25: one row per sealed test, plus rows for dropped and descriptive items.

    python3 -I familywise.py      # -> docs/test_ledger.csv (rounds 20-25 rows) and rules/out/familywise.json

Family: every sealed confirmatory primary call run in rounds 20-25 (one call per study; a study's own internal Holm
stays as sealed). Family-wise context = Bonferroni over the family: each study gets alpha 0.05/m. Each sealed call
rule is re-applied unchanged, with its intervals widened to the family-wise level:
  - 95% intervals -> 1 - 0.05/m two-sided; 90% equivalence intervals -> 1 - 0.10/m;
  - t-interval studies use the same df as sealed (n_eff - 1 or n - 1);
  - bootstrap studies (xfer, late_location, miss_slowing) use a normal approximation, se = (hi - lo) / 3.92;
  - p thresholds 0.05 -> 0.05/m (xfer's Holm: 0.025 -> 0.025/m, 0.05 -> 0.05/m).
This is context, not a re-call: the sealed verdict stands as sealed and is reported first. Dropped items never saw
labelled data and do not count in m. Descriptive items make no call and do not count.
"""
import csv, json
from pathlib import Path

from scipy.stats import norm, t as tdist

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
E = ROOT / "experiments"
R = lambda d: json.load(open(E / d / "out" / "result.json"))

SEALED = ["xfer_cohen_ds006171", "late_location", "miss_slowing", "false_alarm_late", "slow_state_audit",
          "first_response", "below_cut_identity", "session_drift_audit", "after_loud", "after_loud_fa",
          "false_report_drift", "aan4_state_audit",
          "click_drift_localise", "false_report_drift_lrclick"]
M = len(SEALED)
A = 0.05 / M


def widen_t(st, conf_tail, df):
    h = float(tdist.ppf(1 - conf_tail, df)) * st["se"]
    return dict(st, lo=st["mean"] - h, hi=st["mean"] + h)


def widen_boot(st, key, conf_tail):
    lo, hi = st[key]
    se = (hi - lo) / (2 * norm.ppf(0.975 if key == "ci95" else 0.95))
    h = float(norm.ppf(1 - conf_tail)) * se
    return [st["mean"] - h, st["mean"] + h]


def fw_calls():
    out = {}
    # xfer: Holm over two windows, alpha scaled by 1/M; CI lower bound > 0.5 at the family level
    r = R("xfer_cohen_ds006171")
    pr = {w: r["windows"][w]["primary"] for w in ("early", "late")}
    order = sorted(pr, key=lambda w: pr[w]["p"])
    ci = {w: widen_boot(pr[w], "ci95", A / 2) for w in pr}
    ok0 = pr[order[0]]["p"] < A / 2 and ci[order[0]][0] > 0.5
    ok1 = ok0 and pr[order[1]]["p"] < A and ci[order[1]][0] > 0.5
    ok = {order[0]: ok0, order[1]: ok1}
    v = "EARLY TRANSFER" if ok["early"] and ok["late"] else "EARLY ONLY" if ok["early"] else "LATE ONLY" if ok["late"] else "INCONCLUSIVE/NO TRANSFER"
    out["xfer_cohen_ds006171"] = dict(sealed=r["verdict"], familywise=v,
                                      detail=f"early p {pr['early']['p']:.4f}, late p {pr['late']['p']:.4f}; thresholds {A/2:.4f}/{A:.4f}")
    # late_location: SEEN-ONLY needs interaction and d_late sig; PERSISTS needs d_late 90% CI within +-0.05 and unseen_late sig
    r = R("late_location"); p = r["primary"]
    sig = lambda s: s["p"] < A and widen_boot(s, "ci95", A / 2)[0] > 0
    c90 = widen_boot(p["d_late"], "ci90", A)
    v = "SEEN-ONLY" if sig(p["interaction"]) and sig(p["d_late"]) else "PERSISTS" if (-0.05 < c90[0] and c90[1] < 0.05 and sig(p["unseen_late"])) else "INCONCLUSIVE"
    out["late_location"] = dict(sealed=r["verdict"], familywise=v,
                                detail=f"unseen late code p {p['unseen_late']['p']:.4f} (secondary 'robust' claim) {'survives' if sig(p['unseen_late']) else 'does NOT survive'} alpha {A:.4f}")
    # miss_slowing (Cohen, primary M)
    r = R("miss_slowing"); s = r["datasets"]["cohen"]["primary_M"]
    c95 = widen_boot(s, "ci95", A / 2); c90 = widen_boot(s, "ci90", A)
    v = ("SLOWING" if s["p"] < A and c95[0] > 0 else "FASTER" if s["p_neg"] < A and c95[1] < 0
         else "BOUND" if -0.015 < c90[0] and c90[1] < 0.015 else "INCONCLUSIVE")
    out["miss_slowing"] = dict(sealed=r["verdict"], familywise=v, detail=f"one-sided p_neg {s['p_neg']:.4f} vs {A:.4f}")
    # t-interval studies: re-apply each sealed call() unchanged on widened intervals
    import importlib.util

    def mod(d):
        spec = importlib.util.spec_from_file_location(f"m_{d}", E / d / "run.py")
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

    df = lambda st: (st.get("n_eff", st["n"])) - 1
    for d, key in (("false_alarm_late", "D_late"), ("slow_state_audit", "D_w"), ("below_cut_identity", "D_late"),
                   ("after_loud", "D_late"), ("after_loud_fa", "D")):
        r = R(d); st = widen_t(r[key], A / 2, df(r[key]))
        out[d] = dict(sealed=r["verdict"], familywise=mod(d).call(st), detail=f"{key} fw interval [{st['lo']:.3f}, {st['hi']:.3f}]")
    r = R("false_report_drift"); c = dict(r["C"], se=r["C"]["sd"] / r["C"]["n"] ** 0.5)
    st = widen_t(c, A / 2, c["n"] - 1)
    out["false_report_drift"] = dict(sealed=r["verdict"], familywise=(  # the sealed decide() rule, on the widened interval
                                     "INCONCLUSIVE" if (st["lo"] > 0) == (st["hi"] < 0.0106) else "FALSE-REPORTS-FOLLOW" if st["lo"] > 0 else "BELOW-CRITERION-SIZE"),
                                     detail=f"C fw interval [{st['lo']:.4f}, {st['hi']:.4f}] vs bound 0.0106")
    r = R("aan4_state_audit"); D, Gs = (widen_t(r[k], A / 2, r[k]["n"] - 1) for k in ("D_all", "G"))
    v = ("NO-CONTRAST" if not D["hi"] < -0.75 else "STATE-PART+BELOW-0.30" if Gs["lo"] > 0 and Gs["hi"] < 0.30
         else "STATE-PART" if Gs["lo"] > 0 else "NO-STATE-PART-ABOVE-0.30" if Gs["hi"] < 0.30 else "INCONCLUSIVE")
    out["aan4_state_audit"] = dict(sealed=r["verdict"], familywise=v, detail=f"G fw interval [{Gs['lo']:.3f}, {Gs['hi']:.3f}] uV; D_all fw upper {D['hi']:.2f}")
    for d, key, B, up, lo_lab in (("click_drift_localise", "rho_plus", 0.0449, "ACCURACY-FOLLOWS", "BELOW-SENSITIVITY-SIZE"),
                                  ("false_report_drift_lrclick", "C", 0.0132, "FALSE-REPORTS-FOLLOW", "BELOW-CRITERION-SIZE")):
        r = R(d); c = dict(r[key], se=r[key]["sd"] / r[key]["n"] ** 0.5); st = widen_t(c, A / 2, c["n"] - 1)
        a_, b_ = st["lo"] > 0, st["hi"] < B
        v = f"{up}-{lo_lab}" if a_ and b_ else up if a_ else lo_lab if b_ else "INCONCLUSIVE"
        out[d] = dict(sealed=r["verdict"], familywise=v, detail=f"{key} fw interval [{st['lo']:.4f}, {st['hi']:.4f}] vs bound {B}")
    r = R("first_response"); s1, s2 = (widen_t(r[k], A / 2, df(r[k])) for k in ("D1", "D2"))
    out["first_response"] = dict(sealed=r["verdict"], familywise=mod("first_response").call(s1, s2),
                                 detail=f"D1 fw interval [{s1['lo']:.3f}, {s1['hi']:.3f}]")
    r = R("session_drift_audit"); S = {k: widen_t(r[k], A / 2, df(r[k])) for k in ("D_w", "D_all")}
    out["session_drift_audit"] = dict(sealed=r["verdict"], familywise=mod("session_drift_audit").call(S),
                                      detail=f"D_all fw lower bound {S['D_all']['lo']:.3f} (needs > 0.73)")
    return out


# id, round, study, claim, statistic, ci, n, mode
ROWS = [
    ("R20-1", "20 #1", "xfer_cohen_ds006171", "Cohen-trained seen/unseen decoder transfers zero-shot to ds006171 contrast-matched Gabors (early 150-300 / late 300-600 ms)", "AUC early 0.527 (p .014), late 0.607 (p 1e-4)", "early [0.505, 0.551]; late [0.583, 0.631]", 31, "confirmatory"),
    ("R21-1", "21 #1", "late_location", "late Gabor location code stronger when seen (interaction late - early seen-unseen)", "interaction -0.044", "[-0.080, -0.004]", 30, "confirmatory"),
    ("R21-2", "21 #2", "(no folder)", "previous trial changes the late positivity", "", "", "", "dropped_before_sealing"),
    ("R21-3", "21 #3", "late_r_describe", "R = (miss-CR)/(hit-CR) at Pz 320-600 ms, description only (coordinator ruling)", "R -0.12", "[-0.57, 0.17]", 27, "descriptive"),
    ("R21-4", "21 #4", "miss_slowing", "a miss is slower than a correct rejection (Cohen, M)", "M -0.90% (one-sided p_neg .0057)", "[-1.55%, -0.24%]", 39, "confirmatory"),
    ("R21-5", "21 #5", "(no folder)", "later auditory response for weaker heard sounds", "", "", "", "dropped_before_sealing"),
    ("R22-1", "22 #1", "eye_location", "late location code is gaze-borne", "", "", "", "dropped_before_sealing"),
    ("R22-2", "22 #2", "unseen_stage", "which stage an unreported Gabor reaches", "", "", "", "dropped_before_sealing"),
    ("R22-3", "22 #3", "(dropped with 22 #1)", "", "", "", "", "dropped_before_sealing"),
    ("R22-4", "22 #4", "next_trial_priming", "next-trial same-place priming (behaviour)", "", "", "", "dropped_before_sealing"),
    ("R23-1", "23 #1", "false_alarm_late", "late response on false alarms is report-bound vs stimulus-bound", "D_late +0.046", "[-0.055, 0.148]", 17, "confirmatory"),
    ("R23-2", "23 #2", "slow_state_audit", "round 21 #1's early seen advantage is trial-specific, not staircase slow state", "D_w +0.119", "[0.084, 0.155]", 29, "confirmatory"),
    ("R23-3", "23 #3", "first_response", "seen-unseen difference present in the first cortical window (~119-166 ms true)", "D1 +0.090", "[0.054, 0.126]", 29, "confirmatory"),
    ("R23-4", "23 #4", "early_heard", "early auditory response for heard vs unheard", "", "", "", "dropped_before_sealing"),
    ("R24-1", "24 #1", "below_cut_identity", "below-cut identity information is below full size", "D_late +0.044", "[-0.039, 0.127]", 18, "confirmatory"),
    ("R24-2", "24 #2", "session_drift_audit", "session drift audit of the heard/unheard late difference", "D_all 0.870; gap +0.002", "D_all [0.702, 1.038]", 18, "confirmatory"),
    ("R24-3", "24 #3", "after_loud", "late response after a loud vs quiet preceding sound", "D_late +0.013", "[-0.064, 0.090]", 18, "confirmatory"),
    ("R24-4", "24 #4", "after_loud_fa", "false-alarm rate after a loud preceding sound", "D +0.022", "[-0.013, 0.056]", 18, "confirmatory"),
    ("R25-1", "25 #1", "aan4_miss_rt", "a missed tone changes the 'not heard' press time vs no-tone trials (AAN4, behaviour)", "", "", "", "dropped_before_sealing"),
    ("R25-2", "25 #2", "false_report_drift", "false reports on no-tone trials move with the block heard rate at a fixed tone (AAN4, behaviour)", "C +0.0032", "[-0.0027, 0.0092]", 52, "confirmatory"),
    ("R25-3", "25 #3", "aan4_state_audit", "part of the auditory awareness negativity (AAN4, 160-260 ms) sits between 1-minute strata (slow state)", "G +0.061 uV; D_all -1.55 uV", "G [-0.084, 0.205]", 52, "confirmatory"),
    ("R25-4", "25 #4", "lrclick_unheard_side", "an unheard click still carries its side in the EEG (LRclick)", "", "", "", "dropped_before_sealing"),
    ("R26-1", "26 #1", "click_drift_localise", "when a fixed click/tone is heard more in a set of 20, later identification accuracy follows (LRclick + AAN3, behaviour)", "rho+ 0.032", "[0.023, 0.041]", 54, "confirmatory"),
    ("R26-2", "26 #2", "false_report_drift_lrclick", "false reports on no-sound trials follow the set heard rate (test of round 25 #2 on LRclick + AAN3)", "C 0.0087", "[0.0048, 0.0127]", 54, "confirmatory"),
    ("R26-3", "26 #3", "probe_follows_state", "early probe response follows the local heard rate (AAN4 + Sergent EEG)", "", "", "", "dropped_before_sealing"),
    ("R26-4", "26 #4", "(not built)", "a missed click differs from silence at 350-550 ms (LRclick)", "", "", "", "dropped_before_sealing"),
]
HEAD = "id,claim,area,file,statistic,p_value,p_source,ci,n,distinct_subjects,split,mode,family,family_size,replicated_independently,readme_claim,ground_truth,q_global,q_area,q_hier,q_all,note".split(",")


def main():
    fw = fw_calls()
    rows = []
    for rid, rnd, study, claim, stat, ci, n, mode in ROWS:
        f = fw.get(study)
        note = (f"sealed {f['sealed']}; family-wise (Bonferroni, m={M}, alpha {A:.4f}) {f['familywise']}"
                f"{' (unchanged)' if f['familywise'] == f['sealed'] else ' (CHANGES)'}; {f['detail']}") if f else \
               ("not run: no labelled data seen; not counted in m" if mode.startswith("dropped") else "no call; not counted in m")
        rows.append(dict(id=rid, claim=f"round {rnd}: {claim}", area="mind_r20_25",
                         file=f"experiments/{study}/out/result.json" if f or mode == "descriptive" else f"experiments/{study}",
                         statistic=stat, ci=ci, n=n, distinct_subjects=n, split="subject", mode=mode,
                         family="mind-r20-25-sealed-primaries" if f else "", family_size=M if f else "",
                         replicated_independently="no", note=note))
    path = ROOT / "docs" / "test_ledger.csv"
    keep = [r for r in csv.DictReader(open(path)) if r["area"] != "mind_r20_25"]
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, HEAD); w.writeheader(); w.writerows(keep + rows)
    (HERE / "out").mkdir(exist_ok=True)
    json.dump(dict(m=M, alpha_per_study=A, calls=fw), open(HERE / "out" / "familywise.json", "w"), indent=1)
    for k, v in fw.items():
        print(f"{k:22s} sealed {v['sealed']:16s} fw {v['familywise']:24s} {v['detail']}")


if __name__ == "__main__":
    main()
