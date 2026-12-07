# Prior art: TG square vs latency jitter (round 20 #3)

Four web searches, 2026-12-08. **Everything below is a summary of search-result snippets. No paper was opened. All of it is unverified.**

## Verdict
- **The general point is already made, on real data.** Vidaurre et al. 2019 state that sustained temporal generalisation can be an artefact of trial-to-trial timing variability, and show it in their own MEG data.
- **Latency correction before TG has been done at least once**, on a different question (RIDE, face repetition priming, 2024).
- **Not found:** a test of the late seen-vs-unseen square that aligns single trials and reads the result against planted sustained and jittered references on the same noise. Hutchinson et al. 2026 still reject jitter in words only (from our library reading).
- So this audit is not new as an idea. It would be new only as a calibrated test of the awareness square, in a report paradigm. Four searches are a thin basis; a forward-citation search of Vidaurre 2019 and of Hutchinson 2026 has still not been done.

## Sources

| Source | What the snippets say | Bearing on this audit |
|---|---|---|
| Vidaurre, Myers, Stokes, Nobre & Woolrich 2019, *Cereb Cortex* 29:863–874, doi 10.1093/cercor/bhy290 (bioRxiv 260943). "Temporally unconstrained decoding reveals consistent but time-varying stages of stimulus processing." | Standard decoding assumes the same timing on every trial. Their HMM decoder (TUDA) lets decoder timing vary by trial. Sustained generalisation "can potentially be caused in an artefactual manner" by timing variability between trials; in their data one pattern with variable onset gave cross-temporal generalisation. State timing related to behaviour. | The claim we audit is already stated, with real MEG data. Different task (perceptual decision), no seen/unseen contrast, no planted references. |
| Vidaurre, Cichy & Woolrich 2021, *Cereb Cortex*, doi 10.1093/cercor/bhab189. "Dissociable components of information encoding in human perception." | Reuses TUDA to allow for differences in when evoked responses occur. | Same method family; not an audit of a square. |
| Vidaurre et al. 2023, *eLife* 87729. "A generative model of electrophysiological brain responses to stimulation." | Phase resetting and additive components give similar TG matrices; alternatives to standard TG may separate sources of variation. | A generative-model view of what a TG matrix can and cannot separate. Not opened. |
| Hutchinson, Dehaene, Slagter & Pitts 2026, bioRxiv 10.64898/2026.01.30.702733. "A late meta-stable code of conscious access in the absence of report." | The preprint exists. Four no-report inattentional-blindness EEG datasets re-analysed; TG of seen stimuli across shapes, faces and words, with or without a P3b; "a 'square' pattern ... indicates that a single neural code is sustained and stabilised over time". | The claim under audit, as quoted. Journal status not confirmed by these searches. |
| bioRxiv 10.64898/2026.04.20.719596 (April 2026). "Posterior but not frontal neural signatures of subjective visibility in report-independent EEG decoding." | Cites Hutchinson. Across report and no-report tasks it finds weaker and shorter generalisation, with an early posterior signal at 130–170 ms. | A competing empirical result. Not a jitter test. |
| *Cognitive Neurodynamics* 2024, doi 10.1007/s11571-024-10181-2. "Assessing the influence of latency variability on EEG classifiers: a case study of face repetition priming." | RIDE removes within-condition latency jitter before decoding and TG. The corrected TG closely matched the original; the pattern was diagonal, not a square. | The closest real-data precedent for "align, then TG". Different contrast, no square to audit, no planted references. |
| King & Dehaene 2014, *TICS*. "Characterizing the dynamics of mental representations: the temporal generalization method." | A sustained process gives a square; onset jitter "smoothes the generalization matrix". | Treats jitter as blur, not as a source of a false square. |
| bioRxiv 10.64898/2026.01.23.700794 (January 2026). "Temporal dynamics of EEG decoding for continuously changing visual stimuli." | Reads a broad, diffuse TG pattern for gradual onsets as temporal jitter across transitions. | Jitter used as an explanation after the fact; no test. |
| Alignment methods: Woody 1967; RIDE (Ouyang et al. 2011, 2016); arXiv 2511.23162; Quattrociocchi et al. 2026 (P300 realignment); Williams & Linderman (arXiv 2103.05075, time warping). | Woody and RIDE recover simulated latencies well at usable signal-to-noise; cross-correlation methods are criticised for integer, constant shifts. | Tools only. None is applied to a TG square. |

## Not searched
- Forward citations of Vidaurre 2019 and of Hutchinson 2026.
- "TUDA" applied to seen/unseen or P3b data.
- Whether Hutchinson 2026 is in press, and whether a revised version adds a jitter analysis.
