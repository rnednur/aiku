# v0.81 — Routing, OAM, failover and measurement integrity

Definition 0.54.0, 40 additional required routes. Transport/core: **120/264 (45.5%)**, 30/66 hypotheses; overall **2,047/3,671 (55.8%)**, 508/914 complete hypotheses and 1467 distinct calculator IDs.

New mechanisms:

- `net.path.ecmp-member-skew`
- `net.path.path-failover-gap`
- `net.path.asymmetric-route`
- `net.path.path-mtu-mismatch`
- `net.path.bfd-connectivity-gap`
- `net.path.ethernet-oam-gap`
- `net.path.probe-scope-mismatch`
- `net.path.measurement-clock-gap`
- `net.path.counter-discontinuity`
- `net.path.path-map-stale`


The synthetic comparison contract consumes independently normalized, eligible observation ledgers on exact route-pinned sources. Each normalized observation numerator describes a named prequalified mechanism; the independent corroboration ledger explicitly reconciles its eligible population and feasible intersection with the first. The discriminator checks known alternative explanations, not the absence of data. These are arithmetic and integration contracts for normalized observations; deriving these numerators and exclusions from raw vendor counters, configuration, procedure and packet metadata is a separate onboarding task. The sample proportions and thresholds are illustrative, not operator policy or standardized limits.

Missing, incomplete, contradictory, duplicate or impossible qualified observations remain unknown. Dual-compatible units have an NR representative, with LTE-only targets in a separate overlay. Positive observations are independent engineered populations, not simultaneous network faults or established causes. No live collection, subscriber identifiers, packet payload, vendor mappings or network changes.

Transport-boundary e2/e3 use historical definition 0.53.1 with the exact session/path/direction scope and catalog pins. They are never merged with a cohort replay.

Large comparison positive snapshots are regenerated from the digest-pinned manifest rather than duplicated in Git; historical exact-session snapshots remain stored.

[Machine-readable coverage](../examples/evidence-calculation-v081/coverage-summary.json) is computed from exact pinned routes, not a measure of production readiness.

```sh
python scripts/build_path_calculation.py --release 81 --check
python scripts/build_path_calculation.py --release 81 --expand positive --output /tmp/aiku-path-81-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v081/definition.json --snapshot /tmp/aiku-path-81-snapshot.json --overlay examples/evidence-calculation-v081/overlay.json --request examples/evidence-calculation-v081/request-dl.json --pack knowledge/packs/transport-core --bindings examples/evidence-bindings/transport-core-v025-catalog.yaml --capabilities examples/capabilities/telecom-v0.11.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v081/definition-boundary.json --snapshot examples/evidence-calculation-v081/positive-boundary.json --overlay examples/evidence-calculation-v081/overlay-boundary.json --request examples/evidence-calculation-v081/request-dl-boundary.json --pack knowledge/packs/transport-core --bindings examples/evidence-bindings/transport-boundary-catalog.yaml --capabilities examples/capabilities/telecom-v0.3.yaml
```
