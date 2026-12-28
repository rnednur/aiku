# v0.63 — NR HARQ: RF, format, redundancy version and feedback opportunities

Definition 0.36.0 implements 10 additional hypotheses and 40 required evidence routes. HARQ: **120/224 (53.6%)**, 30/56 complete hypotheses and 91 distinct calculator IDs. Corpus: **1,391/3,671 (37.9%)**, 344/914 complete hypotheses, 972 distinct calculator IDs.

CSI age and rank, weak signal, interference bursts, beam context, size/format mixture, RV context, feedback opportunity, UCI relocation and PUCCH quality.

New synthetic cases: cqi-aging, rank-codeword-risk, weak-signal, interference-burst, beam-context, tbs-mix, rv-context, feedback-opportunity, uci-multiplexing, pucch-quality.

Each predicate consumes its exact catalog-pinned logical sources, matched scope, distinct pseudonymous observations and complete applicable normalized evidence. Impossible counts, unknown outcomes and incomplete trace lineage remain unknown. Explicit DL/UL applicability is checked; independently reconciled counterpart and history attestations are supplied by authorized adapters, not raw trace decoders. Calculated flags are engineering hypotheses, not causal proof. Criteria and bounded synthetic branches are illustrative—not vendor defaults, retry limits, or recommendations. Missing feedback is not a measured decoding failure, and repeated IDs are not inferred to be the same block without contextual reconciliation. No collection, intervention or execution is authorized.

[Machine-readable coverage](../examples/evidence-calculation-v063/coverage-summary.json) is regenerated from the exact cumulative definitions and required corpus inventory; it measures implementation rather than production validation.

```sh
python scripts/build_harq_calculation.py --release 63 --check
python scripts/build_harq_calculation.py --release 63 --expand cqi-aging --output /tmp/aiku-harq-63.json
aiku calculate-evidence --definition examples/evidence-calculation-v063/definition.json --snapshot /tmp/aiku-harq-63.json --overlay examples/evidence-calculation-v063/overlay.json --request examples/evidence-calculation-v063/request-dl.json --pack knowledge/packs/nr-harq-reliability --bindings examples/evidence-bindings/nr-harq-reliability-v024-catalog.yaml --capabilities examples/capabilities/telecom-v0.10.yaml
```
