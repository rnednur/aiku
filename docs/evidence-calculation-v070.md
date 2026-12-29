# v0.70 — QoS: Packet outcomes, mobility continuity and boundary-specific delay

Definition 0.43.0 implements 40 additional required evidence routes. QoS: **160/216 (74.1%)**, 40/54 complete hypotheses. Corpus: **1,655/3,671 (45.1%)**, 410/914 complete hypotheses and 1171 distinct calculator IDs.

Mobility continuity gaps, radio packet loss, late delivery, PDCP reordering, duplication overcount, first-packet service gaps, PDB scope, path delay split, transport class treatment and UPF rule mismatch. Delivered-late, loss and duplicate accounting are distinct; measured boundaries and clock quality are qualified separately.

Every predicate consumes its exact catalog-pinned logical sources and independently qualified observations, with matching context, unique sample identifiers and completeness. Unknown evidence is not false; conflicting accounts and impossible or incomplete ledgers stay unknown. Dual-compatible units have one NR representative; LTE-only routes use a separately pinned LTE overlay. This is required-route implementation coverage, not technology or vendor field validation. The normalized fields and illustrative thresholds are synthetic, not vendor defaults or production recipes. No collection, intervention or execution is authorized.

Historical session-scoped PDB e2/e3 use a distinct original binding; they are not credited under the comparison definition.

[Machine-readable coverage](../examples/evidence-calculation-v070/coverage-summary.json) is derived from exact definition targets and the required corpus inventory.

```sh
python scripts/build_qos_calculation.py --release 70 --check
python scripts/build_qos_calculation.py --release 70 --expand qos-mobility-gap --output /tmp/aiku-qos-70.json
aiku calculate-evidence --definition examples/evidence-calculation-v070/definition.json --snapshot examples/evidence-calculation-v070/qos-mobility-gap.json --overlay examples/evidence-calculation-v070/overlay.json --request examples/evidence-calculation-v070/request-dl.json --pack knowledge/packs/qos-latency --bindings examples/evidence-bindings/qos-latency-v025-catalog.yaml --capabilities examples/capabilities/telecom-v0.11.yaml
```
