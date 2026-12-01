# SELECTION

Speed-first rule (Harsh, 1 Dec): at most 2 candidates, take the first that passes the gate. Gate: authorship, open access, artifact, data, compute fit on a CPU-only Apple laptop with free tools, scale at which the effect still shows.

## Candidate 1: Modeling Metastability

- Venue and year: HotNets 2025, DOI https://doi.org/10.1145/3772356.3772426 (the paper on the initial candidate list).
- Authors (OpenAlex): Ali Farahbakhsh (Cornell), Andreas Haeberlen (UPenn), Qianqian Lu (UPenn), Lorenzo Alvisi (Cornell), Robbert van Renesse (Cornell, 5th of 6), Shir Cohen (Cornell).
- Open access: no. OpenAlex reports `is_oa: false`, `oa_status: closed`, no repository full text. Not on arXiv under that title (export.arxiv.org title search returned no entry). The ACM DL blocks scripts.
- Code and license: none found. Data: none needed.
- Gate result: FAIL on access. Not scored.

## Candidate 2: Characterizing Metastable Faults and Failures

- Venue and year: arXiv 2606.00942v2 (cs.OS), 2 Jun 2026; the PDF header shows an ACM template placeholder ("Conference'17"), so no venue is confirmed.
- Authors (PDF title block): Ali Farahbakhsh (Cornell), Qingjie Lu (UPenn), Lorenzo Alvisi (Cornell), Andreas Haeberlen (UPenn), Robbert Van Renesse (Cornell, last author). Verified from the arXiv PDF and the source bundle.
- Open-access URL: https://arxiv.org/abs/2606.00942v2, license CC BY 4.0 (arXiv abstract page).
- Code: the Nyx DSL and toolkit are described but not released; the paper's footnote reads "Link removed for anonymity." No LICENSE file exists to read. Plan: reimplement the retry-storm model from the paper's Figure 1 listing in plain Python (stdlib, optional numpy), no third-party code copied.
- Data: none. The workload is synthetic (open-loop client at rate r, server capacity s, retry timeout T).
- Feasibility gate:
  - Authorship: pass (last author, Cornell).
  - Access: pass (CC BY 4.0).
  - Artifact: partial. No released code, so the pip-or-npm preference is not met; the model is a lock-step simulation fully specified in about 25 lines of pseudocode, so a reimplementation is small.
  - Data: pass (synthetic).
  - Compute fit: pass. 100 lock-step steps of a two-agent model run in well under a second; the vector field (100 to 1,000 randomized runs) should take seconds to minutes on CPU. Not yet run.
  - Scale: pass. The paper's own scale (s = 35 or 40, r = 30 or 35, T = 4, 100 steps) is already laptop scale.
  - No compile-from-source toolchain and no wall-clock timing study.
- Substance scores:
  - Scientific value 22/30: a causal account of metastable failures with a concrete remedy claim (exponential backoff or separate queues remove the retry storm).
  - Centrality 23/25: last-author paper on the metastability line his home page lists as current research.
  - Headroom 14/20: the paper gives one figure of time series and qualitative vector fields; the safe/unsafe shock boundary, the remedies and sensitivity to T are not quantified, which leaves room for a measured extension.
  - Scale invariance 14/15: the effect shows at the paper's own toy scale.
  - Application and fit 7/10: systems reliability, matches Harsh's backend work.
  - Total 80/100.
- Risk: the Figure 2 caption says s = 35, r = 30, T = 4, but the figure files are named `r35_s40_t4` and the plotted no-shock goodput sits at 35 with the safe-shock peak at 40, which fits r = 35, s = 40. Shock size and duration are not stated in the text. A baseline must state which setting it uses and treat the shape (bounded vs unbounded backlog) as the target, not exact values.

## Chosen paper

Winner: Candidate 2, "Characterizing Metastable Faults and Failures" (arXiv 2606.00942v2). It is the first of the two that passes access, data, compute and scale; the artifact criterion is met by reimplementation because the authors' toolkit is not public. Reproduction target: the retry storm of Section 2.2 and Figure 2 (no shock, safe shock, unsafe shock), with the Section 6 remedy claim (exponential backoff) as the natural extension.
