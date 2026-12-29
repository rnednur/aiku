# v0.67 — QoS: Class identity, bearer mapping and GBR admission

Definition 0.40.0 implements 40 additional required evidence routes. QoS: **40/216 (18.5%)**, 10/54 complete hypotheses. Corpus: **1,535/3,671 (41.8%)**, 380/914 complete hypotheses and 1081 distinct calculator IDs.

Class label mix, custom 5QI profiles, session-scoped QFI, SDAP and DRB attribution, EPS bearer role, QoS rules, interworking and treatment mismatch, and explicit GBR admission rejection. The synthetic counts preserve unresolved observations rather than treating them as confirmed mismatches.

Every predicate consumes its exact catalog-pinned logical sources and independently qualified observations, with matching context, unique sample identifiers and completeness. Unknown evidence is not false; conflicting accounts and impossible or incomplete ledgers stay unknown. Dual-compatible units have one NR representative; LTE-only routes use a separately pinned LTE overlay. This is required-route implementation coverage, not technology or vendor field validation. The normalized fields and illustrative thresholds are synthetic, not vendor defaults or production recipes. No collection, intervention or execution is authorized.

Historical session-scoped PDB e2/e3 use a distinct original binding; they are not credited under the comparison definition.

[Machine-readable coverage](../examples/evidence-calculation-v067/coverage-summary.json) is derived from exact definition targets and the required corpus inventory.

```sh
python scripts/build_qos_calculation.py --release 67 --check
python scripts/build_qos_calculation.py --release 67 --expand class-label-mix --output /tmp/aiku-qos-67.json
aiku calculate-evidence --definition examples/evidence-calculation-v067/definition.json --snapshot examples/evidence-calculation-v067/class-label-mix.json --overlay examples/evidence-calculation-v067/overlay.json --request examples/evidence-calculation-v067/request-dl.json --pack knowledge/packs/qos-latency --bindings examples/evidence-bindings/qos-latency-v025-catalog.yaml --capabilities examples/capabilities/telecom-v0.11.yaml
```
