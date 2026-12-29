# v0.79 — Fronthaul, F1, synchronization and shared links

Definition 0.52.0, 40 additional required routes. Transport/core: **40/264 (15.2%)**, 10/66 hypotheses; overall **1,967/3,671 (53.6%)**, 488/914 complete hypotheses and 1407 distinct calculator IDs.

New mechanisms:

- `net.path.fronthaul-window`
- `net.path.fronthaul-sequence-gap`
- `net.path.fronthaul-capacity`
- `net.path.fronthaul-physical-error`
- `net.path.ptp-phase-gap`
- `net.path.timing-holdover`
- `net.path.f1-delivery-gap`
- `net.path.f1-flow-control`
- `net.path.link-flap`
- `net.path.shared-link-dependency`


The synthetic comparison contract consumes independently normalized, eligible observation ledgers on exact route-pinned sources. Each normalized observation numerator describes a named prequalified mechanism; the independent corroboration ledger explicitly reconciles its eligible population and feasible intersection with the first. The discriminator checks known alternative explanations, not the absence of data. These are arithmetic and integration contracts for normalized observations; deriving these numerators and exclusions from raw vendor counters, configuration, procedure and packet metadata is a separate onboarding task. The sample proportions and thresholds are illustrative, not operator policy or standardized limits.

Missing, incomplete, contradictory, duplicate or impossible qualified observations remain unknown. Dual-compatible units have an NR representative, with LTE-only targets in a separate overlay. Positive observations are independent engineered populations, not simultaneous network faults or established causes. No live collection, subscriber identifiers, packet payload, vendor mappings or network changes.

[Machine-readable coverage](../examples/evidence-calculation-v079/coverage-summary.json) is computed from exact pinned routes, not a measure of production readiness.

```sh
python scripts/build_path_calculation.py --release 79 --check
aiku calculate-evidence --definition examples/evidence-calculation-v079/definition.json --snapshot examples/evidence-calculation-v079/positive.json --overlay examples/evidence-calculation-v079/overlay.json --request examples/evidence-calculation-v079/request-dl.json --pack knowledge/packs/transport-core --bindings examples/evidence-bindings/transport-core-v025-catalog.yaml --capabilities examples/capabilities/telecom-v0.11.yaml
```
