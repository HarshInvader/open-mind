"""One-off: paper watch 2026-12-18. Adds the papers kept from .local/paperwatch/2026-12-18/mind.md (hub repo),
and two news items (Milinkovic et al.; Phan, Lim, Mazeika et al.). Only papers actually opened are added.
Numbers are quoted from what was opened."""
import json, pathlib
P = pathlib.Path(__file__).with_name("library.json")
NEWS = pathlib.Path(__file__).resolve().parents[2] / "site" / "news.json"
d = json.loads(P.read_text()); by = {e["id"]: e for e in d["papers"]}
TODAY = "2026-12-18"

def entry(**k):
    base = {"kind": "Paper", "in_news": False, "verified": True, "added": TODAY, "touches": [],
            "url": "https://doi.org/" + k["doi"]}
    base.update(k); return base

new = [
 entry(id="milinkovic-2026-digital-twins-psilocybin-doc", relevance="useful", topic="Measuring consciousness", kind="Preprint", in_news=True,
  title="Patient-specific digital brain twins support the therapeutic potential of psilocybin in disorders of consciousness",
  authors="Milinkovic B, Alnagger NL, Thibaut A, Gosseries O, Ramaekers JG, Laureys S, Annen J, Destexhe A",
  year=2026, venue="bioRxiv", doi="10.64898/2026.12.15.774331", date="2026-12-17", read_depth="full",
  question="Can patient-specific whole-brain models with a simulated psilocybin effect show which patients with disorders of consciousness might respond?",
  tried="Psilocybin, modelled as a 5-HT2A-weighted drop in potassium leak conductance, should raise simulated PCI where enough structure is preserved to carry it.",
  method_data="AdEx mean-field model on 90 regions (The Virtual Brain) with each person's diffusion-MRI connectome; 179 people from Liège (51 UWS, 75 MCS, 18 EMCS, 35 controls). Psilocybin scales potassium leak by simulated receptor occupancy (top value 0.766, from a published occupancy study) times a normative PET 5-HT2A map. A simulated 10-ms pulse to supplementary motor area, 100 trials per person per dose; PCI computed with Lempel-Ziv on simulated firing rates. Spike-triggered adaptation is set by diagnosis: 5, 15, 32 and 40 pA for controls, EMCS, MCS and UWS. Code: github.com/bmilinkovic/TVBToolkit; patient data on request.",
  key_results="50 of 51 UWS networks had baseline PCI below 0.31, whereas 45 of 75 MCS networks exceeded it. Baseline PCI correlated with CRS-R total (Spearman 0.745). At the top dose, mean PCI gain was 0.106 in MCS, 0.040 in UWS, 0.0145 in EMCS and 0.0034 in controls; 38 of 75 MCS (50.7%) and 3 of 51 UWS (5.9%) gained more than 0.10. More structural disconnection went with smaller gains (MCS rho -0.546; UWS -0.475). In MCS the real receptor map gave a gain of 0.1062 against 0.0967 for a reshuffled map. Of seven UWS patients with clinical notes suggesting covert consciousness, two were among the three strongest responders.",
  limits="Simulation only: no psilocybin data from any patient, and no prediction checked against an observed response. The abstract says the twins were not fitted to PCI, but adaptation was set by diagnosis group, and the authors write that between-group differences 'cannot be disentangled from cohort-assigned adaptation'; so the group ordering of PCI and its fit to the published cut-off follow from the diagnosis labels. PCI is computed from firing rates, not EEG. One drug mechanism, no thalamus, one centre, one stimulation site. The covert-consciousness match is 2 of 7, untested.",
  ideas_for_us="A worked example of the leak our rules guard against: a model parameter set from the label being predicted. Before any model-based marker enters our theory scorecard or the constraint ledger, require that the result survives with label-blind parameters (here: one adaptation value for all, or values fitted blind to diagnosis). The within-group result (structure predicts gain) is the part that survives this, and it is in-sample.",
  touches=["theory_scorecard", "constraint_ledger"],
  source_opened="full text (bioRxiv PDF, CC BY 4.0)"),
 entry(id="phan-2026-sentience-engineering", relevance="useful", topic="AI", kind="Preprint", in_news=True,
  title="Sentience Engineering: How to Stop Worrying About AI Consciousness",
  authors="Phan L, Lim JJ, Mazeika M, Zhang W, Zou K, Liu Z, Shan Z, Zhao W, Tan Y, Hendrycks D",
  year=2026, venue="arXiv 2612.25026", doi="10.48550/arXiv.2612.25026", date="2026-12-15", read_depth="full",
  question="Can the functional properties cited as grounds for AI consciousness and emotion be measured, and pushed toward zero in language models, without losing general capability?",
  tried="Build a suite of functional measures (workspace, introspection, experiential language, emotional range) and a fine-tuning method that anchors a ten-concept mental-state subspace to its neutral mean.",
  method_data="Twelve evaluations: five of emotional range and seven of consciousness properties (workspace recall, workspace capacity, directed modulation, experiential language, spontaneous consciousness exploration, concept-injection introspection, perturbation localization), each scored as a percentage of the unmodified model. Method: Adaptive Subspace Anchoring, a low-rank adapter trained on generic scenarios with a capability-retention loss. Five open-weight models (Qwen4-35B-A3B, Qwen3.8-27B, Nemotron-3.5-30B, Inkling-2-Mini, Inkling-Small). Capability from MMLU, GPQA Diamond, IFBench, MT-Bench and ETHICS. Code and data announced at sentience-engineering.ai.",
  key_results="Across three model families the method 'reduces held-out consciousness properties by more than half and narrows emotional range by roughly half'. Emotional range fell to 24.1% of base for Qwen4-35B-A3B and 61.3% for Inkling-2-Mini; capability retained was 97.7% to 99.0%. Reductions were uneven: on Qwen3.8-27B perturbation localization stayed at 91.7% of base. A system prompt and single-direction steering reduced far less (Qwen3.8-27B emotional range 87.9% and 91.0%, against 38.5% for the method).",
  limits="The measures are functional proxies chosen by the authors; none is validated as a measure of consciousness in any system, and the authors do not claim proof of non-consciousness. Results describe one post-training method; no seed spread was found; scores for the same setting differ slightly between tables. The full code link is a domain only.",
  ideas_for_us="Bears on AI3 (introspection or perturbation-sensing?): their two introspection tests moved differently under the same intervention, with perturbation localization nearly untouched on one model. That is the dissociation AI3 asks about, from someone else's data. For AI1 (transfer ledger), their twelve evaluations are a ready list of AI indicators to trace back to the human marker each borrows. Nothing here should be read as AI consciousness going up or down.",
  touches=["AI", "AI1", "AI3"],
  source_opened="full text (arxiv.org HTML)"),
 entry(id="portillo-soler-toscano-2026-iit-feedforward-twins", relevance="useful", topic="Theories tested", kind="Preprint",
  title="When does an integrated system have a feedforward twin? Noise, size and the location of integration in integrated information theory",
  authors="Portillo JR, Soler-Toscano F", year=2026, venue="arXiv 2612.26452", doi="10.48550/arXiv.2612.26452",
  date="2026-12-16", read_depth="full",
  question="In the 2026 version of IIT, where only noisy systems can be integrated, when does a noisy integrated system have a feedforward twin that follows it exactly, and how large must the twin be?",
  tried="Existence proofs and lower bounds for binary twins, checked with PyPhi, exact programs and the Lean 4 proof assistant.",
  method_data="Discrete-time binary systems with noise on some or all units (noisy swap, noisy XOR, rings of copying units, XOR networks). A twin is a feedforward system (units may keep their state through a self-loop) with a state map onto the original that reproduces every transition. PyPhi (iit4_2026 preset) on systems of two to four units; census of three-unit dynamics. Lean library, scripts and certificates on Zenodo (10.5281/zenodo.25288428).",
  key_results="A reversible recurrent system whose units are all noisy has no twin of its own size. A noisy XOR network whose noiseless dynamics repeats after a power-of-2 number of steps has a twin without any complex, with one extra unit per noisy unit, at every noise level. If the noiseless dynamics has a cycle whose length is not a power of 2, the minimum twin size grows as noise falls, so the price is large only for nearly deterministic systems. Of 872 symmetry classes of three-unit dynamics of order a power of 2, 336 keep an isomorphic twin when one unit is noisy. Whether a ring of three copying units has a twin at any noise level is open.",
  limits="Theory only, with no data. Reversible skeletons only for the existence results; XOR networks are not neuron models; PyPhi values only up to four units; the twin's memory and noise units are of a kind IIT's authors may not count as units. Many cases left open.",
  ideas_for_us="For the theory scorecard: under the current IIT, the unfolding argument survives for some noisy systems (twins exist with one extra unit per noisy unit) and fails for others (no same-size twin). So the IIT row should say which class a claimed prediction applies to. Their systems of two to four units with exact PyPhi values are ready planted cases for phi_proxy; compare with Mayeux 2026 (XOR cycles), already in the library.",
  touches=["theory_scorecard", "phi_proxy"],
  source_opened="full text (arxiv.org HTML)"),
 entry(id="barrett-2026-good-theory-takes-patience", relevance="context", topic="Theories tested", kind="Preprint",
  title="Good theory takes patience: what consciousness science can learn from physics",
  authors="Barrett A, Safron A, Flockton J, Reggente N, Frohlich J", year=2026, venue="PsyArXiv",
  doi="10.31234/osf.io/awys2_v2", date="2026-12-10", read_depth="abstract",
  question="Do the criteria used to call IIT pseudoscience hold up when applied to theories in physics?",
  tried="Apply four charges made against IIT (overreach, incompatibility with physics, misrepresentation and over-promotion, untestable in principle) to general relativity and string theory.",
  method_data="Argument paper. (abstract only)",
  key_results="(abstract only) The authors argue that only 'untestable in principle' is a real pseudoscience criterion, that the other three do not hold when applied to prominent physics theories, and that IIT might thrive better in physics than in psychology or cognitive science.",
  limits="(abstract only) Position paper in an active dispute; no new evidence. It does not show IIT is testable, only that the other charges are not demarcation criteria.",
  ideas_for_us="Context for the theory scorecard: it agrees with our rule that a theory is scored only on predictions sealed in advance, the one criterion it accepts. Pairs with the 2025 'IIT concerned' letter already in the library.",
  touches=["theory_scorecard"],
  source_opened="abstract (Europe PMC record PPR1394004; PsyArXiv page, CC BY 4.0)"),
 entry(id="fischer-2026-neural-decoding-doc", relevance="context", topic="Measuring consciousness",
  title="The Meaning of Meaning: The Implications of Neural Decoding for Disorders of Consciousness",
  authors="Fischer D, Diringer MN, Mudrik L, Roskies A, Tang J, Young MJ, Curing Coma Campaign Collaborators",
  year=2026, venue="Neurology", doi="10.1212/wnl.0000000000218876", date="2026-12-16", read_depth="abstract",
  question="Does successful semantic decoding from an unresponsive patient's brain activity reliably imply that the patient is conscious?",
  tried="A balanced review of arguments for and against neural decoding as a marker of consciousness, as an alternative to command-following paradigms.",
  method_data="Perspective article. (abstract only)",
  key_results="(abstract only) Command-following paradigms miss potentially conscious patients who cannot follow commands; decoding semantic content needs no command, but whether it implies consciousness is unsettled; the authors set out options for interpreting it.",
  limits="(abstract only) No data; the publisher page refused our client.",
  ideas_for_us="Context. Decoding stimulus content is not evidence of awareness unless it survives the unconscious-processing controls our perception studies use (the stimulus-bound and below-the-cut results). Worth citing if we ever score a DoC marker.",
  touches=[],
  source_opened="abstract (Europe PMC record 43197977; neurology.org returned 403)"),
]
added = [e["id"] for e in new if e["id"] not in by]
d["papers"].extend(e for e in new if e["id"] not in by)
d["updated"] = TODAY
P.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n"); print("library added", len(added), added)

items = [
 {
 "id": "phan-sentience-engineering",
 "section": "latest",
 "date": "2026-12-15",
 "kind": "Preprint",
 "head": "Fine-tuning roughly halved language models' scores on proposed consciousness and emotion tests while keeping their skills (Phan, Lim, Mazeika et al.)",
 "who": "Phan L, Lim JJ, Mazeika M, ... Hendrycks D",
 "venue": "arXiv 2612.25026",
 "url": "https://doi.org/10.48550/arXiv.2612.25026",
 "verified": True,
 "gist": "A twelve-test suite for 'functional sentience' in language models, and a training method that pushes those scores down by about half with almost no loss in capability; the tests themselves are unvalidated.",
 "plain": "People who think AI might be conscious usually point to particular things a model does: holding information in a shared workspace, noticing changes to its own internal state, talking about experience, showing a range of emotions. This team turned those into twelve tests. They then trained five open models so that their internal states for emotions and attention stay near neutral. Scores on the tests fell by about half, while the models kept almost all their ordinary skills. The authors say this does not prove the models are not conscious. No one has shown that any of these tests measures consciousness in the first place.",
 "tech": "Twelve evaluations (five emotional range; seven consciousness: workspace recall, capacity, directed modulation, experiential language, spontaneous exploration, concept-injection introspection, perturbation localization), each as % of base. Adaptive Subspace Anchoring: a low-rank adapter that pulls a ten-concept (six emotions, four attention states) activation subspace toward its neutral mean, with a capability-retention loss, trained on generic scenarios. Five open-weight models. Emotional range fell to 24.1% of base (Qwen4-35B-A3B) to 61.3% (Inkling-2-Mini); capability retained 97.7-99.0%. Effects uneven: perturbation localization stayed at 91.7% on Qwen3.8-27B. A system prompt and single-direction steering did far less (87.9% and 91.0% emotional range on Qwen3.8-27B, against 38.5%). No seed spread found. Read in full (arXiv HTML).",
 "borrow": "It bears on our AI3 question (is a model's 'I notice an injected thought' just sensing a disturbance?): under one intervention their concept-injection score fell while perturbation localization on Qwen3.8-27B barely moved, a dissociation AI3 would want to test with its trivial-signal baseline. For AI1, the twelve tests are a ready list to trace back to the human marker each borrows and that marker's validation status.",
 "status": "planned",
 "topic": "AI",
 "library_ids": ["phan-2026-sentience-engineering"],
 },
 {
 "id": "milinkovic-digital-twins-psilocybin-doc",
 "section": "latest",
 "date": "2026-12-17",
 "kind": "Preprint",
 "head": "Simulated brains of 179 people suggest psilocybin would raise brain complexity most in minimally conscious patients, but the model's groups were set by diagnosis (Milinkovic et al.)",
 "who": "Milinkovic B, Alnagger NL, Thibaut A, Gosseries O, Ramaekers JG, Laureys S, Annen J, Destexhe A",
 "venue": "bioRxiv",
 "url": "https://doi.org/10.64898/2026.12.15.774331",
 "verified": True,
 "gist": "Whole-brain models built from each patient's wiring, given a simulated psilocybin effect and a simulated magnetic pulse, gained complexity most in minimally conscious patients and least where wiring was most damaged.",
 "plain": "Some patients who seem unaware after brain injury may be more aware than they look, and psychedelics have been proposed as a way to help. This team built a computer model of each of 179 people's brains from their own wiring scans, gave the model a simulated dose of psilocybin, and measured how complex its response to a simulated magnetic pulse became. About half the minimally conscious models responded strongly, but few of the vegetative-state models did, and more damage meant less response. No patient took the drug. The model also had a setting chosen by each patient's diagnosis, which builds part of the group differences in from the start.",
 "tech": "AdEx mean-field model on 90 regions (The Virtual Brain), individual diffusion-MRI connectomes, 179 people (51 UWS, 75 MCS, 18 EMCS, 35 controls). Psilocybin = potassium-leak reduction scaled by occupancy (up to 0.766) and a normative 5-HT2A PET map. Simulated 10-ms pulse, PCI by Lempel-Ziv on firing rates. Baseline: 50 of 51 UWS below 0.31, 45 of 75 MCS above it; rho 0.745 with CRS-R. Top-dose gain: MCS 0.106, UWS 0.040, EMCS 0.0145, controls 0.0034; 38/75 MCS and 3/51 UWS gained over 0.10. Disconnection vs gain: rho -0.546 (MCS), -0.475 (UWS). Two of seven UWS patients with covert-consciousness notes were among the three top UWS responders. Caveat: adaptation was fixed by diagnosis (5, 15, 32, 40 pA), and the authors say between-group differences 'cannot be disentangled from cohort-assigned adaptation', so 'not fitted to PCI' does not make the group match independent. Read in full (bioRxiv, CC BY).",
 "borrow": "A clear case for a rule we already apply: a model parameter set from the label it is meant to predict leaks the answer. Before any model-based marker enters our theory scorecard or the constraint ledger, we ask whether it survives with label-blind parameters. Here only the within-group result (more damage, smaller gain) passes that check, and it is in-sample.",
 "status": "context",
 "topic": "Measuring consciousness",
 "library_ids": ["milinkovic-2026-digital-twins-psilocybin-doc"],
 },
]
news = json.loads(NEWS.read_text())
have = {i["id"] for i in news["items"]}
for it in sorted(items, key=lambda x: x["date"]):  # newest ends on top
    if it["id"] not in have:
        news["items"].insert(0, it); print("news added", it["id"])
NEWS.write_text(json.dumps(news, indent=2, ensure_ascii=False) + "\n")
