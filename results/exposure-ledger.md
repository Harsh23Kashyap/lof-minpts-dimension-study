# Exposure ledger

Every dataset looked at before the seal, so the evaluation cohort stays unseen. All data is synthetic and generated from a seed; seeds are drawn as `numpy.random.default_rng([seed, stream, ...])`.

| Date | What was looked at | Seeds | Why | Evaluation seeds touched |
|---|---|---|---|---|
| 2026-12-02 | Figure 8 clusters (S1 10, S2 35, S3 500), LOF at MinPts 10 to 50 | 0, 1, 2 | Baseline fidelity, development slice | none |
| 2026-12-02 | 2-d Gaussian, 500 points, LOF at MinPts 2 to 50 | 0, 1, 2 | Baseline fidelity (Figure 7), development slice | none |
| 2026-12-02 | Uniform points on the unit torus, 2,000 points, d = 2 and d = 8, LOF at MinPts 2, 5 and 10 | 0, 1, 2 | Discriminating-power check, development slice | none |
| 2026-12-02 | Test fixtures: 60 uniform points per sample, torus and cube, d = 2, 4 and 8 | 0, 1, 2 | Unit test of the summary code path | none |
| 2026-12-02, after the seal | Sealed extension run: uniform points, 2,000 per sample, torus and cube, d = 2, 4 and 8, LOF at 12 MinPts values from 2 to 30 (results/extension/) | 1000 to 1008 | Evaluation cohort, first use | 9 of 9 |

Evaluation cohort rule (fixed in PROTOCOL.md): seeds from 1000 upward. No seed at or above 1000 has been generated before the seal.
