"""One-off: paper watch 2026-12-26. Adds the one paper kept from .local/paperwatch/2026-12-26/mind.md (hub repo):
Grove, Hewitt, Seth, Macpherson, Crook & Schwartzman 2026 (PLoS One; computer-vision map of 9,700 Dreamachine
drawings of flicker-induced hallucinations). Read in full (PLOS JATS XML, CC BY). Numbers are quoted from it."""
import json, pathlib
P = pathlib.Path(__file__).with_name("library.json")
d = json.loads(P.read_text()); by = {e["id"]: e for e in d["papers"]}
TODAY = "2026-12-26"

new = [{
 "kind": "Paper", "in_news": False, "verified": True, "added": TODAY, "touches": [],
 "id": "grove-2026-dreamachine-hallucination-geometry", "relevance": "context", "topic": "Measuring consciousness",
 "title": "A large-scale computer-vision mapping of the geometric structures of stroboscopically-induced visual hallucinations",
 "authors": "Grove EJ, Hewitt T, Seth AK, Macpherson F, Crook J, Schwartzman DJ",
 "year": 2026, "venue": "PLoS ONE", "doi": "10.1371/journal.pone.0343853",
 "url": "https://doi.org/10.1371/journal.pone.0343853", "date": "2026-12-23", "read_depth": "full",
 "question": "What geometric forms do people actually see under closed-eye flicker, and do Klüver's four form constants (lattice, cobweb, tunnel, spiral) cover them?",
 "tried": "Let an unsupervised image pipeline group a very large set of drawings of flicker hallucinations without using any prior scheme, then compare the groups with Klüver's form constants and the retinocortical neural-field models built on them.",
 "method_data": "9,700 drawings made by attendees after Dreamachine sessions (a 2022 public installation with stroboscopic light and music, in London, Edinburgh, Belfast and Cardiff). Embeddings from a pretrained DINOv2 vision transformer, PCA then UMAP (n_neighbors 100), HDBSCAN (min_cluster_size 100, min_samples 22, chosen by DBCV, cluster count and share unclustered), then inductive thematic coding of clusters into Klüverian, non-Klüverian and non-geometric. Drawings are public at dreamachine.world/drawings (used under licence from Collective Act); code at github.com/ejgrove/dreamachine_clustering.",
 "key_results": "15 clusters. Simple geometric content (Klüverian plus non-Klüverian) made up 50.8% of all drawings and 85.9% of the clustered subset. Six Klüverian clusters held 3,966 drawings (40.9%), and all four form constants appeared; the largest cluster was radial lines and rotationally symmetric patterns (1,377, 14.2%). Recurring non-Klüverian forms included concentric squares, crosses and hyperbolic patterns. Three non-geometric clusters held 8.3%. Cluster make-up was broadly similar across sites (Cramér's V 0.070).",
 "limits": "Drawings are not labelled by session type: 16.4% of attendees had a no-flicker session (Deep Listening) instead, so some drawings are not of flicker hallucinations. No link between a drawing and the flicker frequency or brightness, so no parameter-to-experience inference; the authors call it exploratory. Drawings are retrospective and depend on drawing skill; social influence between attendees is not ruled out. Cluster labels come from qualitative coding of an unsupervised solution picked among several.",
 "ideas_for_us": "No current study uses it. It is one of the few large open phenomenology datasets: if we ever test a theory's prediction about the structure of experience (neural-field models predict which geometries flicker can produce), this archive and pipeline are where to start. Any reuse would first need a check that clusters track content, not drawing style or pastel colour, for example by clustering on grey-scale edge maps and comparing.",
 "source_opened": "full text (PLOS JATS XML, CC BY 4.0)",
}]
added = []
for e in new:
    if e["id"] not in by:
        d["papers"].append(e); added.append(e["id"])
d["updated"] = TODAY
P.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n"); print("library added", len(added), added)
