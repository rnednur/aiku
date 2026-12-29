# v0.72 — QoS: PDB and denominator integrity (QoS route inventory complete)

Definition 0.45.0 implements 16 additional required evidence routes. QoS: **216/216 (100.0%)**, 54/54 complete hypotheses. Corpus: **1,711/3,671 (46.6%)**, 424/914 complete hypotheses and 1213 distinct calculator IDs.

Scoped PDB exceedance, unique-rate denominator reconciliation, exact nearest-rank P90 reconstruction from ten qualified samples, and mutually exclusive deadline outcome accounting. The historical e2/e3 use definition 0.45.1 with the original telecom-v0.2 catalog and session-token scope; the comparison definition 0.45.0 implements the other 214 routes. No assessment merges independent comparison and session scopes.

Every predicate consumes its exact catalog-pinned logical sources and independently qualified observations, with matching context, unique sample identifiers and completeness. Unknown evidence is not false; conflicting accounts and impossible or incomplete ledgers stay unknown. Dual-compatible units have one NR representative; LTE-only routes use a separately pinned LTE overlay. This is required-route implementation coverage, not technology or vendor field validation. The normalized fields and illustrative thresholds are synthetic, not vendor defaults or production recipes. No collection, intervention or execution is authorized.

Historical session-scoped PDB e2/e3 use a distinct original binding; they are not credited under the comparison definition.

[Machine-readable coverage](../examples/evidence-calculation-v072/coverage-summary.json) is derived from exact definition targets and the required corpus inventory.

```sh
python scripts/build_qos_calculation.py --release 72 --check
python scripts/build_qos_calculation.py --release 72 --expand pdb-exceedance --output /tmp/aiku-qos-72.json
aiku calculate-evidence --definition examples/evidence-calculation-v072/definition.json --snapshot examples/evidence-calculation-v072/pdb-exceedance.json --overlay examples/evidence-calculation-v072/overlay.json --request examples/evidence-calculation-v072/request-dl.json --pack knowledge/packs/qos-latency --bindings examples/evidence-bindings/qos-latency-v025-catalog.yaml --capabilities examples/capabilities/telecom-v0.11.yaml
```

## Historical PDB session replay

The original e2/e3 pins require the six distinct sources: effective QoS profiles, packet timing, actual bearer inventory, eligible demand, delivery outcomes and scheduler events. The session-only calculation validates independently reconciled packet identities and effective budget, compares directional boundary timing with bounded clock uncertainty, separates known lost from known delivered, and refuses ambiguous, missing and incomparable observations. Known loss is not converted to an inferred latency sample. RTT, application delay, nonconforming demand and permitted exceptions are not comparable PDB observations.

216/216 measures the union of implemented required routes, not a single fully supported cross-scope hypothesis; the original two session predicates and comparison symptom/e1 are independently replayed. The historical synthetic positive and negative cases are manifest-pinned separately.

```sh
aiku calculate-evidence --definition examples/evidence-calculation-v072/definition-pdb.json --snapshot examples/evidence-calculation-v072/pdb-session.json --overlay examples/evidence-calculation-v072/overlay-pdb.json --request examples/evidence-calculation-v072/request-dl-pdb.json --pack knowledge/packs/qos-latency --bindings examples/evidence-bindings/qos-latency-catalog.yaml --capabilities examples/capabilities/telecom-v0.2.yaml
```
