# v0.71 — QoS: UPF accounting, timing integrity, LTE cohorts and class normalization

Definition 0.44.0 implements 40 additional required evidence routes. QoS: **200/216 (92.6%)**, 50/54 complete hypotheses. Corpus: **1,695/3,671 (46.2%)**, 420/914 complete hypotheses and 1201 distinct calculator IDs.

UPF discard, RTT versus one-way timing, clock alignment, qualified delay-range comparison, LTE QCI 1 voice and QCI 8/9 data cohorts, delay-critical outcomes, geographic cohort comparisons, common-support class-mix reweighting and class denominator artifacts. LTE-specific cohorts are independently scoped; class labels do not establish guarantees, actual media or bearer roles.

Every predicate consumes its exact catalog-pinned logical sources and independently qualified observations, with matching context, unique sample identifiers and completeness. Unknown evidence is not false; conflicting accounts and impossible or incomplete ledgers stay unknown. Dual-compatible units have one NR representative; LTE-only routes use a separately pinned LTE overlay. This is required-route implementation coverage, not technology or vendor field validation. The normalized fields and illustrative thresholds are synthetic, not vendor defaults or production recipes. No collection, intervention or execution is authorized.

Historical session-scoped PDB e2/e3 use a distinct original binding; they are not credited under the comparison definition.

[Machine-readable coverage](../examples/evidence-calculation-v071/coverage-summary.json) is derived from exact definition targets and the required corpus inventory.

```sh
python scripts/build_qos_calculation.py --release 71 --check
python scripts/build_qos_calculation.py --release 71 --expand upf-packet-discard --output /tmp/aiku-qos-71.json
aiku calculate-evidence --definition examples/evidence-calculation-v071/definition.json --snapshot examples/evidence-calculation-v071/upf-packet-discard.json --overlay examples/evidence-calculation-v071/overlay.json --request examples/evidence-calculation-v071/request-dl.json --pack knowledge/packs/qos-latency --bindings examples/evidence-bindings/qos-latency-v025-catalog.yaml --capabilities examples/capabilities/telecom-v0.11.yaml
```
