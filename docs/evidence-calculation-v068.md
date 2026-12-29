# v0.68 — QoS: Rate guarantees, resource policy and queue pressure

Definition 0.41.0 implements 40 additional required evidence routes. QoS: **80/216 (37.0%)**, 20/54 complete hypotheses. Corpus: **1,575/3,671 (42.9%)**, 390/914 complete hypotheses and 1111 distinct calculator IDs.

GBR rate shortfall, non-GBR service gap, per-flow and aggregate cap enforcement, ARP retention/preemption, policy activation, delay-critical burst, averaging window mismatch, queue backlog and priority inversion. Measured useful rates use unique delivered bytes over the qualified interval; non-GBR comparisons do not infer guarantees, and ARP is not scheduler priority.

Every predicate consumes its exact catalog-pinned logical sources and independently qualified observations, with matching context, unique sample identifiers and completeness. Unknown evidence is not false; conflicting accounts and impossible or incomplete ledgers stay unknown. Dual-compatible units have one NR representative; LTE-only routes use a separately pinned LTE overlay. This is required-route implementation coverage, not technology or vendor field validation. The normalized fields and illustrative thresholds are synthetic, not vendor defaults or production recipes. No collection, intervention or execution is authorized.

Historical session-scoped PDB e2/e3 use a distinct original binding; they are not credited under the comparison definition.

[Machine-readable coverage](../examples/evidence-calculation-v068/coverage-summary.json) is derived from exact definition targets and the required corpus inventory.

```sh
python scripts/build_qos_calculation.py --release 68 --check
python scripts/build_qos_calculation.py --release 68 --expand gbr-rate-shortfall --output /tmp/aiku-qos-68.json
aiku calculate-evidence --definition examples/evidence-calculation-v068/definition.json --snapshot examples/evidence-calculation-v068/gbr-rate-shortfall.json --overlay examples/evidence-calculation-v068/overlay.json --request examples/evidence-calculation-v068/request-dl.json --pack knowledge/packs/qos-latency --bindings examples/evidence-bindings/qos-latency-v025-catalog.yaml --capabilities examples/capabilities/telecom-v0.11.yaml
```
