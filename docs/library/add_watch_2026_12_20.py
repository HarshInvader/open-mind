"""One-off: paper watch 2026-12-20. Adds the papers kept from .local/paperwatch/2026-12-20/mind.md (hub repo),
and one news item (Moujaes, ... Carhart-Harris, Preller 2026). Only papers actually opened are added.
Numbers are quoted from what was opened."""
import json, pathlib
P = pathlib.Path(__file__).with_name("library.json")
NEWS = pathlib.Path(__file__).resolve().parents[2] / "site" / "news.json"
d = json.loads(P.read_text()); by = {e["id"]: e for e in d["papers"]}
TODAY = "2026-12-20"

def entry(**k):
    base = {"kind": "Paper", "in_news": False, "verified": True, "added": TODAY, "touches": [],
            "url": "https://doi.org/" + k["doi"]}
    base.update(k); return base

new = [
 entry(id="moujaes-2026-psychedelic-gbc-multisite", relevance="useful", topic="Drugs and anaesthesia", in_news=True,
  title="Reconciling discrepancies in psychedelic neuroimaging: A multi-site examination",
  authors="Moujaes F, Girn M, Roseman L, Spreng RN, Vollenweider FX, Nutt DJ, Anticevic A, Carhart-Harris RL, Preller KH",
  year=2026, venue="British Journal of Clinical Pharmacology", doi="10.1002/bcp.70970", date="2026-12-18", read_depth="abstract",
  question="Why have the two leading psychedelic imaging sites reported nearly opposite effects of LSD and psilocybin on global brain connectivity (GBC)?",
  tried="Reanalyse both sites' data under shared pipelines to see whether preprocessing explains the disagreement, and look at individual differences instead of only group means.",
  method_data="Four resting-state fMRI datasets: LSD and psilocybin from Imperial College London (n = 20 LSD, 15 psilocybin) and the University of Zurich (n = 24 LSD, 23 psilocybin). Multiple preprocessing and analysis pipelines; group- and subject-level voxel-wise GBC; PCA on pooled drug-specific data. (abstract only)",
  key_results="(abstract only) Preprocessing differences accounted for part of the divergence, but inconsistencies persisted. PCA showed substantial interindividual variability and shared spatial patterns across sites despite divergent group-level effects. Findings were more consistent for LSD than psilocybin; the psilocybin comparison is called preliminary because scan designs differed.",
  limits="(abstract only; the Wiley page returned 403 to our client and there is no PMC copy) Limited to voxel-wise GBC. Small samples per site. The authors include both sites' leading groups, so this is an internal reconciliation, not an outside replication. No effect sizes are given in the abstract.",
  ideas_for_us="A warning for IDEAS #5 and the entropic-brain line in PLAN.md: a group-mean psychedelic effect on a whole-brain measure can flip sign between good labs. Before we score any psilocybin complexity result (ds006110) as support, report subject-level effects and their spread, and check the result under at least two preprocessing pipelines. For A17 (theory disagreement map), psychedelics are a case where the data themselves disagree, not only the theories.",
  touches=["A17", "constraint_ledger", "IDEAS#5"],
  source_opened="abstract (Europe PMC record 43212850; bpspubs.onlinelibrary.wiley.com returned 403)"),
 entry(id="wittmann-2026-vmpfc-integrates-perceptual-features", relevance="useful", topic="Theories tested",
  title="Human prefrontal cortex integrates distinct features of perceptual experience",
  authors="Wittmann MK, Dickson C, Shea N, Lau H, Fleming SM",
  year=2026, venue="Journal of Neuroscience", doi="10.1523/jneurosci.2181-25.2026", date="2026-12-17", read_depth="abstract",
  question="Does prefrontal cortex represent perceptual content during passive viewing, with no decision to make?",
  tried="If PFC integrates features of experience, its signal should track distance in a joint color-motion space when both features change together.",
  method_data="fMRI repetition suppression during passive viewing, 41 participants (9 males, 32 females). Stimuli varied in color and motion. (abstract only)",
  key_results="(abstract only) Ventromedial PFC tracked distances in the two-feature color-motion space, but only when color and motion changed together, not when one changed alone. Bilateral perirhinal cortex showed the inverse pattern: color and motion repetition suppression only when one feature changed and the other stayed constant.",
  limits="(abstract only; jneurosci.org returned 403 to our client and there is no PMC copy) Passive viewing of visible stimuli: there is no aware-versus-unaware contrast, so it shows PFC represents combined perceptual features, not that PFC is needed for awareness. fMRI adaptation is an indirect measure. No effect sizes in the abstract.",
  ideas_for_us="Bears on the theory scorecard's posterior-versus-prefrontal items. 'Prefrontal involvement during passive viewing' is often scored as evidence for frontal theories and against report confounds; here it is conjunction-specific, which a no-report test must match. If we ever score this, the item is 'vmPFC tracks feature conjunctions without a task', not 'PFC is necessary for experience'. Candidate region split to test with the lattice/paralattice IDEAS entry (Boly et al. 2026).",
  touches=["theory_scorecard", "theory_tests"],
  source_opened="abstract (Europe PMC record 43206130; jneurosci.org returned 403)"),
 entry(id="nunez-2026-tacs-corticothalamic-nfm-doc", relevance="useful", topic="Measuring consciousness", kind="Preprint",
  title="Delayed changes in model-derived corticothalamic parameters after a 10-Hz tACS protocol in disorders of consciousness: an exploratory longitudinal neural field modelling study",
  authors="Nunez P, De Koninck BP, Congyu L, Duclos C, Gosseries O, Blain-Moraes S, Laureys S, De Beaumont L, Tewarie PKB",
  year=2026, venue="bioRxiv", doi="10.64898/2026.12.17.774779", date="2026-12-18", read_depth="full",
  question="Can a corticothalamic neural field model fitted to resting EEG track loop-level changes during and after five days of 10-Hz tACS in acute disorders of consciousness?",
  tried="tACS near the alpha resonance should strengthen corticothalamic coupling, visible as changed loop gains in a model fitted to each EEG session.",
  method_data="11 patients with acute DoC (active n = 6, sham n = 5, fixed-sequence allocation). High-density resting EEG before and after each of five daily 20-minute sessions, and at 24 hours and 7 days after. The Robinson corticothalamic model was fitted to the channel-averaged power spectrum (BrainTrak, MATLAB) giving six parameters plus an EMG term. Between-group comparisons by exact Mann-Whitney U with rank-biserial effect sizes; repeated-measures correlation with CRS-R. Code on GitHub (pablonuneznovo/tACS_Robinson).",
  key_results="No between-group difference during the five stimulation days. At one week: corticothalamic loop gain S_CT r_rb = 0.733 (95% CI 0.200 to 1.000, uncorrected p = 0.0519) and intrathalamic gain S_IT r_rb = -0.733 (CI -1.000 to -0.200, p = 0.0519). After adjusting for session, only the synaptic decay rate alpha tracked CRS-R total (partial r = 0.330, p = 0.010), and arousal was the only subscale (partial r = 0.321, p = 0.012); alpha did not differ between groups. A 1-25 Hz refit kept the directions with smaller effects (S_CT r_rb = 0.533, p = 0.1775).",
  limits="Exploratory, eleven patients, non-random fixed-sequence allocation, all p-values uncorrected and none of the one-week contrasts significant. The authors say the delayed contrast cannot be told apart from different spontaneous recovery in this sample. Parameters are fitted to the channel-averaged spectrum, so they summarise spectral shape; some parameters were not stable across repeated fits.",
  ideas_for_us="A spectral-model marker: the parameter that tracked CRS-R (alpha, a synaptic decay rate) is fitted from the power spectrum, so before it counts as a consciousness marker it must beat a spectrum-only baseline, exactly as our nested-spectrum rule asks of complexity measures (lz_slope, surrogate_gate). Unlike Milinkovic et al., the model is fitted per session without diagnosis labels, so it passes the label-blind check. Too small to enter the constraint ledger.",
  touches=["lz_slope", "surrogate_gate", "constraint_ledger"],
  source_opened="full text (bioRxiv PDF, CC BY 4.0)"),
]
added = [e["id"] for e in new if e["id"] not in by]
d["papers"].extend(e for e in new if e["id"] not in by)
d["updated"] = TODAY
P.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n"); print("library added", len(added), added)

item = {
 "id": "psychedelic-connectivity-sites-disagree",
 "section": "latest",
 "date": "2026-12-18",
 "kind": "Paper",
 "head": "Two leading labs found opposite psychedelic effects on brain connectivity; a joint reanalysis points to pipelines and big person-to-person differences (Moujaes, ... Carhart-Harris, Preller)",
 "who": "Moujaes F, Girn M, Roseman L, Spreng RN, Vollenweider FX, Nutt DJ, Anticevic A, Carhart-Harris RL, Preller KH",
 "venue": "British Journal of Clinical Pharmacology",
 "url": "https://doi.org/10.1002/bcp.70970",
 "verified": True,
 "gist": "London and Zurich reported nearly opposite effects of LSD and psilocybin on 'global brain connectivity'; shared pipelines closed only part of the gap, and individual differences explain much of the rest.",
 "plain": "Brain scans of people on LSD or psilocybin are often used to explain what psychedelics do to experience. But two of the best labs in the field, in London and Zurich, found nearly opposite effects on one popular measure of how connected the brain is. Both labs teamed up and reran all four of their datasets the same way. Matching the processing explained part of the clash, but not all of it. People differed a lot from one another, and those differences looked alike at both sites even when the group averages disagreed. LSD results were more consistent than psilocybin results. The lesson is that a group average on a whole-brain measure can mislead when people respond so differently.",
 "tech": "Voxel-wise global brain connectivity (GBC) from resting-state fMRI; LSD and psilocybin datasets from Imperial College London (n = 20 LSD, 15 psilocybin) and the University of Zurich (n = 24 LSD, 23 psilocybin), reanalysed under multiple preprocessing and analysis pipelines at group and subject level, plus PCA on pooled drug-specific data. Preprocessing explained part of the divergence; inconsistencies persisted; PCA showed large interindividual variability with spatial patterns shared across sites. LSD more consistent than psilocybin, the latter preliminary because scan designs differed. Limited to GBC; the authors are the two sites' own groups, so this is reconciliation rather than independent replication. No effect sizes in the abstract (abstract only; the publisher page refused our client).",
 "borrow": "It bears on IDEAS #5, our plan to use the psilocybin EEG set ds006110 as the 'more experience, same arousal' arm, and on the entropic-brain prediction in PLAN.md (complexity rises under psychedelics beyond what the spectrum explains). Before any psilocybin result counts, we will report subject-level effects and their spread and repeat it under a second preprocessing pipeline. It also adds psychedelics to A17 as a case where the data, not just the theories, disagree. No new sealed test.",
 "status": "planned",
 "topic": "Drugs and anaesthesia",
 "library_ids": ["moujaes-2026-psychedelic-gbc-multisite"],
}
news = json.loads(NEWS.read_text())
if not any(i["id"] == item["id"] for i in news["items"]):
    news["items"].insert(0, item)
    NEWS.write_text(json.dumps(news, indent=2, ensure_ascii=False) + "\n"); print("news added", item["id"])
