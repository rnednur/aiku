# v0.64 — NR HARQ: HARQ timing, process pressure and RLC receive state

Definition 0.37.0 implements 10 additional hypotheses and 40 required evidence routes. HARQ: **160/224 (71.4%)**, 40/56 complete hypotheses and 121 distinct calculator IDs. Corpus: **1,431/3,671 (39.0%)**, 354/914 complete hypotheses, 1002 distinct calculator IDs.

Measured same-block delay with feedback, processing and scheduling intervals; occupied/free eligible process conservation; actual TDD opportunities; DRX and BWP context reconciliation; matched recovery priority; RLC AM STATUS/sequence, segment and reassembly gaps.

New synthetic cases: harq-rtt-delay, harq-process-pressure, tdd-opportunity, drx-context, bwp-context, recovery-priority, rlc-am-recovery, rlc-status-delay, rlc-segment-gap, rlc-reassembly-gap.

Each predicate consumes its exact catalog-pinned logical sources, matched scope, distinct pseudonymous observations and complete applicable normalized evidence. Impossible counts, unknown outcomes and incomplete trace lineage remain unknown. Explicit DL/UL applicability is checked; independently reconciled counterpart and history attestations are supplied by authorized adapters, not raw trace decoders. Calculated flags are engineering hypotheses, not causal proof. Criteria and bounded synthetic branches are illustrative—not vendor defaults, retry limits, or recommendations. Missing feedback is not a measured decoding failure, and repeated IDs are not inferred to be the same block without contextual reconciliation. No collection, intervention or execution is authorized.

[Machine-readable coverage](../examples/evidence-calculation-v064/coverage-summary.json) is regenerated from the exact cumulative definitions and required corpus inventory; it measures implementation rather than production validation.

```sh
python scripts/build_harq_calculation.py --release 64 --check
python scripts/build_harq_calculation.py --release 64 --expand harq-rtt-delay --output /tmp/aiku-harq-64.json
aiku calculate-evidence --definition examples/evidence-calculation-v064/definition.json --snapshot /tmp/aiku-harq-64.json --overlay examples/evidence-calculation-v064/overlay.json --request examples/evidence-calculation-v064/request-dl.json --pack knowledge/packs/nr-harq-reliability --bindings examples/evidence-bindings/nr-harq-reliability-v024-catalog.yaml --capabilities examples/capabilities/telecom-v0.10.yaml
```
