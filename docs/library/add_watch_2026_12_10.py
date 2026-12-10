"""One-off: paper watch 2026-12-10. Adds the papers kept from .local/paperwatch/2026-12-10/mind.md (hub repo),
plus the Tononi & Cirelli Neuron paper carried over from 2026-12-08. Numbers are quoted from what was opened."""
import json, pathlib
P = pathlib.Path(__file__).with_name("library.json")
d = json.loads(P.read_text()); by = {e["id"]: e for e in d["papers"]}
TODAY = "2026-12-10"

def entry(**k):
    base = {"kind": "Paper", "in_news": False, "verified": True, "added": TODAY, "touches": [],
            "url": "https://doi.org/" + k["doi"]}
    base.update(k); return base

new = [
 entry(id="zeng-2026-delssome-mean-field-ei", relevance="context", topic="Measuring consciousness",
  title="Optimizing biophysical large-scale brain circuit models with deep neural networks",
  authors="Zeng T, Tian F, Zhang S, Li X, Tan AP, ... Satterthwaite TD, Deco G, Holmes AJ, Yeo BTT, Alzheimer's Disease Neuroimaging Initiative",
  year=2026, venue="Nature Methods", doi="10.1038/s41592-026-03292-7", read_depth="full",
  question="Can a deep network replace numerical integration when fitting large-scale mean-field brain models, so that a cortical excitation/inhibition (E/I) ratio can be estimated per person at population scale?",
  tried="Predict directly whether a parameter set will produce realistic fMRI dynamics (FC and FCD costs) instead of simulating it (DELSSOME), and embed that predictor in CMA-ES.",
  method_data="Feedback-inhibition-control (FIC) mean-field model and two other circuit models. Trained on HCP-YA (1,029 participants split 680/180/169; 640,000 training samples). Transferred without retuning to PNC (885 participants aged 8-23). Normative E/I trajectories over 12,005 people from 14 datasets aged 4.5-98.4 years, fitted with GAMLSS. Code: github.com/ThomasYeoLab/CBIG (Zeng2026_DELSSOME).",
  key_results="1,500-8,000x faster at predicting model realism and 50-100x faster parameter estimation. On held-out HCP-YA samples it predicted the FC correlation cost with r = 0.97, the FC mean-difference cost with r = 0.86 and the FCD KS cost with r = 0.92. On PNC, the 29 age-group mean E/I estimates correlated 0.96 with standard integration, replicating the fall in E/I with age.",
  limits="No formal uncertainty quantification (the CMA-ES spread is not a posterior). Resting fMRI only, no consciousness-state contrasts. The E/I ratio is a model parameter whose validity rests on earlier pharmacological fMRI and PET work.",
  ideas_for_us="Context for our aperiodic-slope work: the EEG slope is often read as an E/I proxy, and this gives an independent, model-based E/I estimate from fMRI with open code. If we ever have paired fMRI and EEG across sedation, the two E/I readouts could be checked against each other before either is used as a consciousness marker.",
  touches=[],
  source_opened="full text (nature.com, open access)"),
 entry(id="tononi-cirelli-2026-ring-resonance-renormalization", relevance="context", topic="Sleep and dreams",
  title="Ring, resonance, and renormalization: A selectionist perspective on sleep function",
  authors="Tononi G, Cirelli C", year=2026, venue="Neuron", doi="10.1016/j.neuron.2026.10.027", read_depth="abstract", kind="Review",
  question="What does sleep's spontaneous, network-specific activity do for the brain?",
  tried="Sleep events (slow waves, spindles and ripples in NREM; sawtooth and PGO waves in REM) 'ring' the brain, probe which circuits 'resonate', and drive synaptic 'renormalization' that keeps resonant synapses and downselects the rest. Sleep selects rather than instructs.",
  method_data="Perspective drawing on evidence from cortico-cortical, thalamo-cortical, hippocampo-cortical, limbic and brainstem circuits, with ontogenetic and phylogenetic aspects.",
  key_results="No new data; offers predictions about network renormalization during sleep. (abstract only)",
  limits="(abstract only) A perspective, not a test. Extends the authors' synaptic homeostasis hypothesis; the predictions are not listed in the abstract.",
  ideas_for_us="Context. It concerns what sleep is for, not the level of consciousness our sleep EEG measures track.",
  touches=[],
  source_opened="abstract (Europe PMC record; Elsevier landing page)"),
]
added = [e["id"] for e in new if e["id"] not in by]
d["papers"].extend(e for e in new if e["id"] not in by)
d["updated"] = TODAY
P.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n"); print("added", len(added), added)
