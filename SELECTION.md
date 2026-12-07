# Paper selection

Checked 2026-12-02. Rule for this package: shortlist at most 2 papers and take the first that passes the feasibility gate (CPU-only Apple laptop, free pip or npm code, public or regenerable data, primary experiment plus its clean rerun under about 30 minutes). The first candidate passed, so the second was screened from metadata only.

## Candidate 1: LOF: Identifying Density-Based Local Outliers

- Venue and year: Proc. ACM SIGMOD 2000 International Conference on Management of Data, pages 93 to 104. DOI 10.1145/342009.335388. DBLP key conf/sigmod/BreunigKNS00.
- Authors and affiliations, from page 1 of the PDF and the OpenAlex record: Markus M. Breunig, Hans-Peter Kriegel and Jörg Sander (Institute for Computer Science, University of Munich); Raymond T. Ng (Department of Computer Science, University of British Columbia). Ng is third of 4 authors, and the page 1 contact address for him matches his current UBC department.
- Open-access copy: OpenAlex marks the paper open access (bronze) at the ACM Digital Library, which returns HTTP 403 to scripts. The read used the University of Munich database group's PDF through the Internet Archive capture of 2020-02-09 (12 pages, sha256 d6e378582bf7a0f6f9e34e2b11b0b4e7bc9016b4f20e5bc041760f6bb57cb566).
- Code and license: the paper links no author code. The pip implementation is scikit-learn 1.9.1, `sklearn.neighbors.LocalOutlierFactor`, under the BSD 3-Clause License (COPYING file read at tag 1.9.1). A wheel for Python 3.14 on macOS arm64 is already in the shared cache.
- Data and license: the Sections 3, 6 and 7.1 experiments use synthetic 2-d data whose sizes and shapes the text states (DS1: 400 + 100 + 2 objects; Figure 8: clusters of 10, 35 and 500 objects; Figure 9: one Gaussian cluster of 200 objects, three clusters of 500 objects and a few outliers). The coordinates are not published, so the data has to be regenerated from these descriptions; there is no license constraint. The NHL96 player data (Section 7.2) and the 1998/99 Bundesliga player data (Section 7.3) are not distributed with the paper and are not used.
- Feasibility gate:
  - Authorship: pass (verified above).
  - Access: pass (open-access PDF read in full or skimmed, see READ_COVERAGE.json).
  - Artifact: pass (pip package, BSD 3-Clause; no compile step).
  - Data: pass with a fidelity caveat (regenerated synthetic data, so exact plotted values can differ; the structural claims are what can be checked).
  - Compute fit: pass by estimate, not measured. The largest synthetic set has about 1,700 2-d points and MinPts runs from 2 to 50, which is under a minute per pass on a laptop CPU for an exact k-nearest-neighbour search.
  - Scale: pass. The paper's own scale already fits the laptop, and the Section 6 thresholds (S1 objects are outliers for MinPts 10 to 35, S2 objects from MinPts 45) follow from the cluster sizes 10 and 35, not from dataset size.
  - Excluded parts: Section 7.4 is a wall-clock timing study (Pentium III, Java, X-tree index) and is not reproduced.
  - Gate result: pass.
- Substance scores (judgement, out of 100):
  - Scientific value 26 of 30: LOF is a widely used density-based outlier score (OpenAlex counts 8,228 citations on 2026-12-02).
  - Centrality 19 of 25: Ng is a co-author and his UBC profile names outlier detection as one of his data-mining focuses, but he is third author and the method grew out of the Munich group's density-based clustering work.
  - Headroom 14 of 20: the MinPts guidance ("at least 10", "10 to 20 appears to work well") and the maximum-over-a-range heuristic rest on a few synthetic examples and can be tested on more distributions and dimensions.
  - Scale invariance 14 of 15: the full paper-scale synthetic experiments run on a laptop.
  - Application and fit 9 of 10: classic data mining, pip code, CPU only.
  - Total: 82 of 100.

## Candidate 2: CLARANS: A Method for Clustering Objects for Spatial Data Mining

- Venue and year: IEEE Transactions on Knowledge and Data Engineering 14(5), 2002. DOI 10.1109/TKDE.2002.1033770.
- Authors and affiliations, from OpenAlex: R. T. Ng (University of British Columbia), Jiawei Han (Simon Fraser University). Ng is first of 2 authors.
- Open access: OpenAlex marks it closed (no open-access location).
- Code and license: pyclustering (github.com/annoviko/pyclustering) includes a CLARANS implementation; its LICENSE file on the default branch is BSD 3-Clause, copyright 2014 to 2020 Andrei Novikov.
- Data: not checked.
- Feasibility gate: not completed, because candidate 1 passed first. Known risks from the metadata: closed access, and the method's main comparison against PAM and CLARA is about runtime, which this package avoids.
- Substance scores (provisional, from metadata only): scientific value 24 of 30, centrality 24 of 25, headroom 10 of 20, scale invariance 10 of 15, application and fit 7 of 10; total 75 of 100.

## Chosen paper

Chosen paper: LOF: Identifying Density-Based Local Outliers (candidate 1, SIGMOD 2000).

Why it won: it was the first candidate to pass the gate. It runs with pip code under a permissive license, its data can be regenerated from the text, and its central claims are checkable on a CPU in minutes. The result to reproduce is the Section 6 study of how LOF depends on MinPts (Figure 7, Gaussian cluster; Figure 8, clusters of 10, 35 and 500 objects), with the Section 3 DS1 example and the Section 7.1 synthetic example as secondary checks.
