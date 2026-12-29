# v0.69 — QoS: Shared radio resources, control progression and bearer lifecycle

Definition 0.42.0 implements 40 additional required evidence routes. QoS: **120/216 (55.6%)**, 30/54 complete hypotheses. Corpus: **1,615/3,671 (44.0%)**, 400/914 complete hypotheses and 1141 distinct calculator IDs.

Shared resource pressure, control opportunity and UL demand/grant gaps, DRX first-packet delay, radio recovery delay, scheduler format mix, queue discard, and resource setup, modification and unexpected release. Explicit UL applicability separates direction-specific mechanisms; missing capture is not an inferred rejection or discard.

Every predicate consumes its exact catalog-pinned logical sources and independently qualified observations, with matching context, unique sample identifiers and completeness. Unknown evidence is not false; conflicting accounts and impossible or incomplete ledgers stay unknown. Dual-compatible units have one NR representative; LTE-only routes use a separately pinned LTE overlay. This is required-route implementation coverage, not technology or vendor field validation. The normalized fields and illustrative thresholds are synthetic, not vendor defaults or production recipes. No collection, intervention or execution is authorized.

Historical session-scoped PDB e2/e3 use a distinct original binding; they are not credited under the comparison definition.

[Machine-readable coverage](../examples/evidence-calculation-v069/coverage-summary.json) is derived from exact definition targets and the required corpus inventory.

```sh
python scripts/build_qos_calculation.py --release 69 --check
python scripts/build_qos_calculation.py --release 69 --expand shared-resource-pressure --output /tmp/aiku-qos-69.json
aiku calculate-evidence --definition examples/evidence-calculation-v069/definition.json --snapshot examples/evidence-calculation-v069/shared-resource-pressure.json --overlay examples/evidence-calculation-v069/overlay.json --request examples/evidence-calculation-v069/request-dl.json --pack knowledge/packs/qos-latency --bindings examples/evidence-bindings/qos-latency-v025-catalog.yaml --capabilities examples/capabilities/telecom-v0.11.yaml
```
