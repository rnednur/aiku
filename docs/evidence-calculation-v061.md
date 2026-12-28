# v0.61 — NR HARQ: DL block delivery, feedback and initial UL CRC

Definition 0.34.0 implements 10 additional hypotheses and 40 required evidence routes. HARQ: **40/224 (17.9%)**, 10/56 complete hypotheses and 31 distinct calculator IDs. Corpus: **1,311/3,671 (35.7%)**, 324/914 complete hypotheses, 912 distinct calculator IDs.

Initial and residual DL CRC outcomes, missing or wrongly mapped feedback, DCI acquisition, codeword asymmetry, conditional soft-combining recovery, process identity and repeat resource use; initial UL CRC.

New synthetic cases: dl-initial-failure, dl-residual-failure, dl-feedback-loss, dl-feedback-map, dl-dci-miss, dl-codeword-asymmetry, dl-soft-combining, dl-process-reuse, dl-repeat-overhead, ul-initial-crc.

Each predicate consumes its exact catalog-pinned logical sources, matched scope, distinct pseudonymous observations and complete applicable normalized evidence. Impossible counts, unknown outcomes and incomplete trace lineage remain unknown. Explicit DL/UL applicability is checked; independently reconciled counterpart and history attestations are supplied by authorized adapters, not raw trace decoders. Calculated flags are engineering hypotheses, not causal proof. Criteria and bounded synthetic branches are illustrative—not vendor defaults, retry limits, or recommendations. Missing feedback is not a measured decoding failure, and repeated IDs are not inferred to be the same block without contextual reconciliation. No collection, intervention or execution is authorized.

[Machine-readable coverage](../examples/evidence-calculation-v061/coverage-summary.json) is regenerated from the exact cumulative definitions and required corpus inventory; it measures implementation rather than production validation.

```sh
python scripts/build_harq_calculation.py --release 61 --check
python scripts/build_harq_calculation.py --release 61 --expand dl-initial-failure --output /tmp/aiku-harq-61.json
aiku calculate-evidence --definition examples/evidence-calculation-v061/definition.json --snapshot /tmp/aiku-harq-61.json --overlay examples/evidence-calculation-v061/overlay.json --request examples/evidence-calculation-v061/request-dl.json --pack knowledge/packs/nr-harq-reliability --bindings examples/evidence-bindings/nr-harq-reliability-v024-catalog.yaml --capabilities examples/capabilities/telecom-v0.10.yaml
```
