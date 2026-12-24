"""One-off: paper watch 2026-12-24. Adds the papers kept from .local/paperwatch/2026-12-24/mind.md (hub repo):
Orhan, ... Naccache, Dehaene 2026 (J-space and the brain's workspace network; also a news item), Faccio 2026
(a witness of nonclassical integrated information) and Immertreu et al. 2026 (a minimal world model in
model-free agents). Only papers actually opened are added. Numbers are quoted from what was opened."""
import json, pathlib
P = pathlib.Path(__file__).with_name("library.json")
NEWS = pathlib.Path(__file__).resolve().parents[2] / "site" / "news.json"
d = json.loads(P.read_text()); by = {e["id"]: e for e in d["papers"]}
TODAY = "2026-12-24"

def entry(**k):
    base = {"kind": "Paper", "in_news": False, "verified": True, "added": TODAY, "touches": [],
            "url": "https://doi.org/" + k["doi"]}
    base.update(k); return base

new = [
 entry(id="orhan-2026-j-space-brain-gnw", relevance="core", topic="AI", kind="Preprint", in_news=True,
  title="Assessing consciousness during text processing: Neural correlates of the J-space in large language models",
  authors="Orhan P, Bonnasse-Gahot L, Jeantin L, Thual A, Thirion B, Cohen L, Naccache L, Dehaene S",
  year=2026, venue="arXiv 2612.38943", doi="10.48550/arXiv.2612.38943", date="2026-12-23", read_depth="full",
  question="Does the J-space of a language model (the subframe of reportable content found by the Jacobian lens) predict activity in the brain network that global workspace theory ties to conscious access, beyond ordinary language features?",
  tried="If the J-space is an analogue of the global neuronal workspace, its contents should predict fronto-parietal and precuneus activity during story comprehension over and above sensory, lexical, syntactic and semantic features, and more so in more capable models.",
  method_data="J-space of Qwen3.6-27B (25 Jacobian-lens vectors, middle layers) extracted on the story transcripts. Searchlight representational similarity analysis with one free parameter per feature set, cross-validated across runs over four folds. Data: Cephalonauts One (3 people, about 30 hours of a French podcast each in fMRI) and Deniz et al. 2019 (9 people who heard and read the same 11 English stories). Controls: auditory, visual, phonological, lexical, syntactic and semantic features, and a mismatch control using another run's LLM features (23 cyclic shifts). Comparison of the J-spaces of 24 LLMs from eight families, 2021-2026.",
  key_results="Beyond the control features, LLM features predicted an additional 14% of the noise ceiling. J-space and the rest of the model shared 9.3%; the J-space added 2.9% on average (max 6.0% in the precuneus), above the mismatch control (p 0.042). Uniquely J-space-predicted regions: angular gyrus, superior frontal gyrus, precuneus and parahippocampal cortex (4.1-6.0% of noise ceiling), with smaller unique parts in thalamus, hippocampus and cerebellum (0.6-2.0%). Listening and reading maps of the unique J-space gain correlated at r 0.94. Each model's own J-space unique contribution stayed at 1.8-5.4% of noise ceiling and did not follow benchmarks (Spearman rho -0.24 with MMLU, -0.28 with the J-lens score, 23 models); the part of each model's J-space not explained by Qwen3.6-27B's residual tracked expert knowledge (rho 0.93).",
  limits="Preprint. Purely correlational, as the authors say. No conscious-versus-unconscious contrast: the stories were attended throughout, so the result shows J-space content maps onto associative, default-mode-like cortex during comprehension, not that it marks conscious access. The unique J-space gain is small (2.9% of noise ceiling) and the mismatch test is p 0.042 with 23 shifts. The control for 'J-space' is the rest of the same model, not a random subframe of matched size. The model comparison result the abstract leads with holds only for the part measured against one reference model.",
  ideas_for_us="A trivial-signal baseline in the spirit of AI4: does a random sparse subframe of the same size from the same middle layers, or the top principal components there, predict the same regions as well as the J-space? If yes, the result reflects depth in the network, not reportability. The Deniz et al. 2019 listening/reading set is the obvious target (its access terms and the J-lens code's availability are still to check; Cephalonauts One access is unchecked). For AI1, it is the first brain-side evidence for the Gurnee workspace analogy, but it borrows the GNW network from comprehension, not from an awareness contrast, so it does not raise the human validation status of the marker. See IDEAS (2026-12-24).",
  touches=["AI1", "AI4", "gurnee-2026-jacobian-lens-workspace"],
  source_opened="full text (arXiv PDF)"),
 entry(id="faccio-2026-nonclassical-integration-witness", relevance="useful", topic="Measuring consciousness", kind="Preprint",
  title="A witness of nonclassical information integration in artificial and living systems",
  authors="Faccio D", year=2026, venue="arXiv 2612.37608 (quant-ph)", doi="10.48550/arXiv.2612.37608", date="2026-12-22", read_depth="full",
  question="Can a system integrate information in a way that no classical system with the same local resources could, and can this be shown without reconstructing the full dynamics?",
  tried="An experimentally measurable integrated-information quantity, inspired by IIT 2.0, with a classical upper bound that does not depend on network size or wiring; a measured value above the bound would rule out every classical model with that local dimension.",
  method_data="Derivation of the bound (two bits for one bit per site), using the minimum over bipartitions. Test on four superconducting qubits on IBM Kingston (22 Dec 2026), comparing a ring with two disjoint pairs; 131,072 confirmation trials, simultaneous 95% bounds. Application to published dynamic-clamp recordings of two mutually inhibitory crab neurons (release versus escape regimes), binned at 50 ms.",
  key_results="Isolating any single site gave more than two bits in both four-qubit networks; with two sites on each side of the cut, the disjoint pairs had an upper limit of 1.050 bits while the ring exceeded the two-bit classical bound across every bipartition. Both networks carried quantum information along every route, so quantum parts alone did not give nonclassical integration. In the crab neurons the measure separated the release and escape mechanisms, which produce similar activity patterns.",
  limits="Single-author preprint; the author states the supplement was prepared largely with an AI system. The quantity is IIT-inspired (IIT 2.0 style), not IIT 4.0's Phi, and says nothing about consciousness itself. The neural part uses one pair of neurons and a one-bit coding choice; the author notes that allowing more states changes the bound.",
  ideas_for_us="No new study. For phi_proxy, it is another example of a measurable integration quantity with a known ceiling: a planted-answer case where the true answer is fixed by a bound, not by a model. It also shows the need to state the local dimension before reading any integration number.",
  touches=["phi_proxy"],
  source_opened="full text (arXiv HTML, CC BY 4.0)"),
 entry(id="immertreu-2026-minimal-world-model-agents", relevance="context", topic="AI", kind="Preprint",
  title="Emergence of a minimal world model in model-free agents -- shaped by the body it helps regulate",
  authors="Immertreu M, Schilling A, Kinfe T, Krauss P", year=2026, venue="arXiv 2612.37772", doi="10.48550/arXiv.2612.37772",
  date="2026-12-22", read_depth="full",
  question="Do model-free reinforcement-learning agents trained under a homeostatic reward develop internal states that combine body condition with a memory of the world, and do those states cause behaviour?",
  tried="Probe and edit the recurrent state of survival agents to see whether it encodes body state, position, recent path and out-of-view resources, and whether need shapes what is remembered.",
  method_data="64-unit LSTM agents trained with PPO in Neural MMO (multi-agent survival grid world) under a homeostatic reward; linear probes with positive controls and floors; edits to the recurrent state (removing or rotating the encoded path, weakening a remembered water source, patching perceived thirst); five seeds for main results.",
  key_results="The state encoded bodily condition, position, recent path and out-of-view resources. The code for the recent path peaked after 100-300 updates and lost 24-68% of its peak by update 2,000. Removing the encoded path disrupted forward movement, and rotating it redirected movement. Patching thirst 12 steps before a return trip made agents reach their main water sooner: 52-85% had reached it 4 steps after the unpatched turn, against 9-17% unpatched.",
  limits="Preprint; small agents in a grid world, by design. Probes are mostly linear. No claim about awareness.",
  ideas_for_us="Context for the AI2 self-model line (closed): a worked example of causal edits on an agent's recurrent state with probe floors and positive controls, the standard a learned self-model claim would need.",
  touches=["AI2"],
  source_opened="full text (arXiv HTML)"),
]
added = [e["id"] for e in new if e["id"] not in by]
d["papers"].extend(e for e in new if e["id"] not in by)
d["updated"] = TODAY
P.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n"); print("library added", len(added), added)

item = {
 "id": "j-space-predicts-workspace-network",
 "section": "latest",
 "date": "2026-12-23",
 "kind": "Preprint",
 "head": "The part of a language model that holds what it could report best predicts the brain's parietal and frontal hubs during stories, but only by a small margin (Orhan, ... Naccache, Dehaene)",
 "who": "Orhan P, Bonnasse-Gahot L, Jeantin L, Thual A, Thirion B, Cohen L, Naccache L, Dehaene S",
 "venue": "arXiv",
 "url": "https://doi.org/10.48550/arXiv.2612.38943",
 "verified": True,
 "gist": "A model's 'reportable' subspace predicted angular gyrus, precuneus and frontal activity beyond language features in 12 people hearing or reading stories, adding about 3% of the explainable signal.",
 "plain": "Earlier this year, researchers found a small part of language models that holds what the model could say if asked. It behaves a bit like the brain's 'global workspace', the network some scientists think makes information conscious. This team, led by Stanislas Dehaene and Lionel Naccache, asked whether that part of a model matches the brain. They ran a model over the same stories that people heard or read in a brain scanner. The model's reportable part predicted activity in a network at the back and top of the brain and in the front, beyond what sound, words and grammar predicted. The extra was small, and the people were not tested on what they were or were not aware of. So the study shows a link between the model's reportable part and the brain's high-level hubs, not that either is conscious.",
 "tech": "Qwen3.6-27B J-space (25 Jacobian-lens vectors) versus fMRI in Cephalonauts One (3 people, about 30 h each) and Deniz et al. 2019 (9 people, listening and reading). Searchlight RSA, one parameter per feature set, cross-validated across runs. LLM features added 14% of noise ceiling beyond controls; J-space and residual shared 9.3%; J-space added 2.9% (max 6.0%, precuneus), above a 23-shift mismatch control (p 0.042). Unique J-space regions: angular gyrus, superior frontal gyrus, precuneus, parahippocampal cortex. Listening and reading maps correlated at r 0.94. Across 24 LLMs, each model's own unique J-space part (1.8-5.4%) did not track MMLU (rho -0.24); only the part beyond Qwen3.6-27B's residual did (rho 0.93). Limits: correlational, no aware-versus-unaware contrast, and no random-subframe control. Read in full (arXiv).",
 "borrow": "It bears on our AI sub-project. For AI1 (the transfer ledger), it is brain-side support for the Gurnee workspace analogy, but the brain network comes from story comprehension, not from an awareness contrast. So it does not change the human validation status we score. For AI4 (workspace audit), it suggests a check we can run: does a random subspace of the same size from the same middle layers predict the same regions as well? If it does, the result reflects network depth, not reportability. That check is a candidate for a sealed test, if the J-lens code and the fMRI data turn out to be available.",
 "status": "context",
 "topic": "AI",
 "library_ids": ["orhan-2026-j-space-brain-gnw", "gurnee-2026-jacobian-lens-workspace"],
}
news = json.loads(NEWS.read_text())
if not any(i["id"] == item["id"] for i in news["items"]):
    news["items"].insert(0, item)
    NEWS.write_text(json.dumps(news, indent=2, ensure_ascii=False) + "\n"); print("news added", item["id"])
