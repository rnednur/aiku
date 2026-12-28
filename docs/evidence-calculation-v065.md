# v0.65 — NR HARQ: RLC, PDCP, radio-link and mobility recovery

Definition 0.38.0 implements 10 additional hypotheses and 40 required evidence routes. HARQ: **200/224 (89.3%)**, 50/56 complete hypotheses and 151 distinct calculator IDs. Corpus: **1,471/3,671 (40.1%)**, 364/914 complete hypotheses, 1032 distinct calculator IDs.

Mode-specific RLC max retransmission and UM loss, unique and repeated byte accounting, PDCP reordering and duplicate elimination, contextual T310 expiry and in-sync recovery, BFR and mobility association, and matched device cohorts. Timer and sequence inputs are prequalified for applicability, with bounded scenarios rather than universal protocol timers or raw sequence-wrap reconstruction.

New synthetic cases: rlc-max-retx, rlc-um-loss, rlc-repeat-overhead, pdcp-reorder, pdcp-duplication, rlf-t310, rlm-recovered, beam-failure-recovery, mobility-harq, device-cohort.

Each predicate consumes its exact catalog-pinned logical sources, matched scope, distinct pseudonymous observations and complete applicable normalized evidence. Impossible counts, unknown outcomes and incomplete trace lineage remain unknown. Explicit DL/UL applicability is checked; independently reconciled counterpart and history attestations are supplied by authorized adapters, not raw trace decoders. Calculated flags are engineering hypotheses, not causal proof. Criteria and bounded synthetic branches are illustrative—not vendor defaults, retry limits, or recommendations. Missing feedback is not a measured decoding failure, and repeated IDs are not inferred to be the same block without contextual reconciliation. No collection, intervention or execution is authorized.

[Machine-readable coverage](../examples/evidence-calculation-v065/coverage-summary.json) is regenerated from the exact cumulative definitions and required corpus inventory; it measures implementation rather than production validation.

```sh
python scripts/build_harq_calculation.py --release 65 --check
python scripts/build_harq_calculation.py --release 65 --expand rlc-max-retx --output /tmp/aiku-harq-65.json
aiku calculate-evidence --definition examples/evidence-calculation-v065/definition.json --snapshot /tmp/aiku-harq-65.json --overlay examples/evidence-calculation-v065/overlay.json --request examples/evidence-calculation-v065/request-dl.json --pack knowledge/packs/nr-harq-reliability --bindings examples/evidence-bindings/nr-harq-reliability-v024-catalog.yaml --capabilities examples/capabilities/telecom-v0.10.yaml
```
