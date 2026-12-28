# v0.62 — NR HARQ: UL transmission, retransmission and MCS adaptation

Definition 0.35.0 implements 10 additional hypotheses and 40 required evidence routes. HARQ: **80/224 (35.7%)**, 20/56 complete hypotheses and 61 distinct calculator IDs. Corpus: **1,351/3,671 (36.8%)**, 334/914 complete hypotheses, 942 distinct calculator IDs.

Expected versus confirmed PUSCH, power-constraint and interference comparisons, conditional UL recovery, process reuse, configured repetitions, repeat resource use, residual delivery and aggressive/conservative MCS.

New synthetic cases: ul-no-transmission, ul-power-clipping, ul-interference, ul-rv-recovery, ul-process-reuse, ul-grant-repeat, ul-repeat-overhead, ul-residual-failure, mcs-aggressive, mcs-conservative.

Each predicate consumes its exact catalog-pinned logical sources, matched scope, distinct pseudonymous observations and complete applicable normalized evidence. Impossible counts, unknown outcomes and incomplete trace lineage remain unknown. Explicit DL/UL applicability is checked; independently reconciled counterpart and history attestations are supplied by authorized adapters, not raw trace decoders. Calculated flags are engineering hypotheses, not causal proof. Criteria and bounded synthetic branches are illustrative—not vendor defaults, retry limits, or recommendations. Missing feedback is not a measured decoding failure, and repeated IDs are not inferred to be the same block without contextual reconciliation. No collection, intervention or execution is authorized.

[Machine-readable coverage](../examples/evidence-calculation-v062/coverage-summary.json) is regenerated from the exact cumulative definitions and required corpus inventory; it measures implementation rather than production validation.

```sh
python scripts/build_harq_calculation.py --release 62 --check
python scripts/build_harq_calculation.py --release 62 --expand ul-no-transmission --output /tmp/aiku-harq-62.json
aiku calculate-evidence --definition examples/evidence-calculation-v062/definition.json --snapshot /tmp/aiku-harq-62.json --overlay examples/evidence-calculation-v062/overlay.json --request examples/evidence-calculation-v062/request-ul.json --pack knowledge/packs/nr-harq-reliability --bindings examples/evidence-bindings/nr-harq-reliability-v024-catalog.yaml --capabilities examples/capabilities/telecom-v0.10.yaml
```
