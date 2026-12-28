# v0.66 — NR HARQ: Cohort normalization, trace integrity and prediction residuals (HARQ complete)

Definition 0.39.0 implements 6 additional hypotheses and 24 required evidence routes. HARQ: **224/224 (100.0%)**, 56/56 complete hypotheses and 169 distinct calculator IDs. Corpus: **1,495/3,671 (40.7%)**, 370/914 complete hypotheses, 1050 distinct calculator IDs.

Chronic scoped clusters, QoS attribution, exact two-stratum reweighting, explicit first-attempt denominator, trace alignment and uncertainty-qualified prediction residuals.

New synthetic cases: chronic-cluster, qos-mix, mix-normalization, initial-rate-denominator, trace-process-alignment, predicted-rf-residual.

Each predicate consumes its exact catalog-pinned logical sources, matched scope, distinct pseudonymous observations and complete applicable normalized evidence. Impossible counts, unknown outcomes and incomplete trace lineage remain unknown. Explicit DL/UL applicability is checked; independently reconciled counterpart and history attestations are supplied by authorized adapters, not raw trace decoders. Calculated flags are engineering hypotheses, not causal proof. Criteria and bounded synthetic branches are illustrative—not vendor defaults, retry limits, or recommendations. Missing feedback is not a measured decoding failure, and repeated IDs are not inferred to be the same block without contextual reconciliation. No collection, intervention or execution is authorized.

[Machine-readable coverage](../examples/evidence-calculation-v066/coverage-summary.json) is regenerated from the exact cumulative definitions and required corpus inventory; it measures implementation rather than production validation.

```sh
python scripts/build_harq_calculation.py --release 66 --check
python scripts/build_harq_calculation.py --release 66 --expand chronic-cluster --output /tmp/aiku-harq-66.json
aiku calculate-evidence --definition examples/evidence-calculation-v066/definition.json --snapshot /tmp/aiku-harq-66.json --overlay examples/evidence-calculation-v066/overlay.json --request examples/evidence-calculation-v066/request-dl.json --pack knowledge/packs/nr-harq-reliability --bindings examples/evidence-bindings/nr-harq-reliability-v024-catalog.yaml --capabilities examples/capabilities/telecom-v0.10.yaml
```
