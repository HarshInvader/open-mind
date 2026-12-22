"""One-off: paper watch 2026-12-22. Adds the paper kept from .local/paperwatch/2026-12-22/mind.md (hub repo),
its news item (Wu, ... Tononi, Perogamvros 2026), and moves the existing Monti et al. entry to its published
version in Brain. Only papers actually opened are added. Numbers are quoted from what was opened."""
import json, pathlib
P = pathlib.Path(__file__).with_name("library.json")
NEWS = pathlib.Path(__file__).resolve().parents[2] / "site" / "news.json"
d = json.loads(P.read_text()); by = {e["id"]: e for e in d["papers"]}
TODAY = "2026-12-22"

def entry(**k):
    base = {"kind": "Paper", "in_news": False, "verified": True, "added": TODAY, "touches": [],
            "url": "https://doi.org/" + k["doi"]}
    base.update(k); return base

new = [
 entry(id="wu-2026-feeling-awake-nrem", relevance="useful", topic="Sleep and dreams", kind="Preprint", in_news=True,
  title="Am I a man dreaming I am a butterfly? Phenomenological and EEG correlates of feeling awake during NREM sleep",
  authors="Wu F, Rochas V, Mammeri K, Cini E, Bayer L, Tononi G, Perogamvros L",
  year=2026, venue="Research Square", doi="10.21203/rs.3.rs-12116248/v1", date="2026-12-20", read_depth="full",
  question="When people woken from N2 sleep say they were awake, what was their experience like, and how did their EEG differ from times they say they were asleep?",
  tried="Perceptual and thought-like content push the sleep-wake judgement in opposite directions: vivid perception feels like sleep, thinking feels like being awake. A metacognitive-inference account.",
  method_data="Serial awakenings at the University of Wisconsin-Madison with PSG and 256-channel EEG. 88 healthy adults, 403 N2 awakenings with recalled experience (51 'feeling awake', 352 'feeling asleep'). Ratings of perceptual and thought intensity (0-5) and valence. Binomial GLMMs with a subject random intercept. Exploratory source-level power (sLORETA on fsaverage, multitaper 1-50 Hz, relative power, last 30 s) in the 12 participants with at least one trial of each kind (16 vs 28 trials), TFCE cluster test with 500 permutations.",
  key_results="In the joint model, higher perceptual intensity lowered the odds of feeling awake (OR 0.68, 95% CI 0.55-0.86, p 0.001) and higher thought intensity raised them (OR 1.48, 1.16-1.90, p 0.002); the two coefficients differ (Wald z 4.24). Thought and perception ratings were not correlated within people (r 0.058). Feeling-awake trials were 12.7% of N2 reports with recall, against 2.5% (5 of 197) in REM. Valence (OR 0.81, p 0.30) and time of night (p 0.65) did not matter. Feeling-awake trials had more relative 18.5-48.5 Hz power across broad cortex, maximal in bilateral frontal and left temporo-parietal regions (min p 0.026), with no significant occipital difference.",
  limits="Preprint, not peer reviewed. One lab. The EEG contrast is exploratory and rests on 12 people and 44 trials. Ratings are retrospective and coarse (0-5). Relative power was normalised per condition, and the authors report no arousals on visual inspection but no muscle-artefact control beyond ICA, which matters for frontal and temporal gamma. Correlational: it cannot say whether thinking causes the awake judgement.",
  ideas_for_us="A named confound for the dream-marker ideas (IDEAS #2-#4) and for #42: high-frequency power that seems to mark 'experience' may partly mark thought-like content or the sense of being awake. Our frozen spectral baseline (20-50 Hz power) already absorbs this band; if a later DREAM study uses the awake/asleep answer, a posterior-gamma marker of experience should be checked within 'feeling asleep' trials only. The Wisconsin set may overlap the DREAM Tononi set, so it is not independent of our exposed tier. See IDEAS (2026-12-22).",
  touches=["#42", "IDEAS #2", "IDEAS #4"],
  source_opened="full text (researchsquare.com HTML, CC BY 4.0)"),
]
added = [e["id"] for e in new if e["id"] not in by]
d["papers"].extend(e for e in new if e["id"] not in by)

# Monti et al.: the PsyArXiv preprint already in the library is now published in Brain (Crossref record opened;
# the OUP landing page returned 403, so this stays abstract-only).
m = by.get("monti-2026-cc-not-cmd")
if m and m["doi"] != "10.1093/brain/awag451":
    m.update(venue="Brain (published 21 Dec 2026; preprint PsyArXiv 10.31234/osf.io/kzt7j_v2)",
             doi="10.1093/brain/awag451", url="https://doi.org/10.1093/brain/awag451", kind="Paper",
             date="2026-12-21", updated=TODAY,
             source_opened="Crossref record and abstract (academic.oup.com returned 403); accepted manuscript licensed CC BY-NC 4.0")
    print("updated monti-2026-cc-not-cmd to Brain version")

d["updated"] = TODAY
P.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n"); print("library added", len(added), added)

item = {
 "id": "thinking-feels-like-being-awake",
 "section": "latest",
 "date": "2026-12-20",
 "kind": "Preprint",
 "head": "Woken from light sleep, people who were thinking say they were awake, and people who were seeing a dream say they were asleep (Wu, ... Tononi, Perogamvros)",
 "who": "Wu F, Rochas V, Mammeri K, Cini E, Bayer L, Tononi G, Perogamvros L",
 "venue": "Research Square",
 "url": "https://doi.org/10.21203/rs.3.rs-12116248/v1",
 "verified": True,
 "gist": "Across 403 awakenings, thought-like experience raised the odds of 'I was awake' and vivid perception lowered them; the awake reports came with more fast brain activity at the front.",
 "plain": "Some people insist they were awake when the sleep recording says they were asleep. This study woke 88 people from light sleep, many times a night, and asked what was going through their mind and whether they had been awake. When the experience was mostly thinking, people were more likely to say they had been awake. When it was mostly seeing and hearing, like a film, they said they had been asleep. In a small group, the 'awake' reports came with more fast brain waves over the front and side of the head. So feeling awake during sleep may say less about being awake and more about the kind of dream. The brain part is small and exploratory, and it is a preprint from one lab.",
 "tech": "Serial awakenings from N2, 256-channel EEG, 88 adults, 403 reports with recall (51 feeling awake). Joint binomial GLMM with subject intercept: perceptual intensity OR 0.68 (95% CI 0.55-0.86), thought intensity OR 1.48 (1.16-1.90); coefficients differ (Wald z 4.24). Feeling-awake reports were 12.7% of N2 reports, 2.5% of REM reports. Exploratory sLORETA source power in 12 participants (16 vs 28 trials): more relative 18.5-48.5 Hz power, maximal bilateral frontal and left temporo-parietal (TFCE, min p 0.026), nothing significant occipitally. Limits: one lab, a 12-person EEG contrast, coarse retrospective ratings, and frontal-temporal gamma that could carry muscle activity. Read in full (Research Square, CC BY).",
 "borrow": "It names a confound for our dream-marker ideas (IDEAS #2-#4) and DREAM #42: fast activity that seems to mark 'having an experience' may partly mark thinking, or the sense of being awake. Our frozen spectral baseline already includes 20-50 Hz power, so #42's design is unchanged. If a later DREAM study scores a posterior-gamma marker, it should also be run within 'feeling asleep' reports only. This would be a check inside a future prereg, not a new sealed test.",
 "status": "context",
 "topic": "Sleep and dreams",
 "library_ids": ["wu-2026-feeling-awake-nrem"],
}
news = json.loads(NEWS.read_text())
if not any(i["id"] == item["id"] for i in news["items"]):
    news["items"].insert(0, item)
    NEWS.write_text(json.dumps(news, indent=2, ensure_ascii=False) + "\n"); print("news added", item["id"])
