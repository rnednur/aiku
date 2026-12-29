# v0.84 — Network slicing and cross-domain service attribution

Definition 0.57.0, 40 additional required routes. Transport/core: **240/264 (90.9%)**, 60/66 hypotheses; overall **2,167/3,671 (59.0%)**, 538/914 complete hypotheses and 1557 distinct calculator IDs.

New mechanisms:

- `net.path.slice-selection-gap`
- `net.path.slice-session-gap`
- `net.path.slice-shared-pressure`
- `net.path.slice-policy-limit`
- `net.path.slice-mapping-artifact`
- `net.path.ran-service-limitation`
- `net.path.multi-domain-overlap`
- `net.path.alarm-without-impact`
- `net.path.outcome-denominator`
- `net.path.recovery-not-restored`


The synthetic comparison contract consumes independently normalized, eligible observation ledgers on exact route-pinned sources. Each normalized observation numerator describes a named prequalified mechanism; the independent corroboration ledger explicitly reconciles its eligible population and feasible intersection with the first. The discriminator checks known alternative explanations, not the absence of data. These are arithmetic and integration contracts for normalized observations; deriving these numerators and exclusions from raw vendor counters, configuration, procedure and packet metadata is a separate onboarding task. The sample proportions and thresholds are illustrative, not operator policy or standardized limits.

Missing, incomplete, contradictory, duplicate or impossible qualified observations remain unknown. Dual-compatible units have an NR representative, with LTE-only targets in a separate overlay. Positive observations are independent engineered populations, not simultaneous network faults or established causes. No live collection, subscriber identifiers, packet payload, vendor mappings or network changes.

Transport-boundary e2/e3 use historical definition 0.53.1 with the exact session/path/direction scope and catalog pins. They are never merged with a cohort replay.

UPF-forwarding e2/e3 likewise use historical definition 0.56.1; both exact session contracts account for known unique ingress/egress and explicit outcomes, reject incomplete identity or timing, and distinguish policy and path-change exclusions.

Large comparison positive snapshots are regenerated from the digest-pinned manifest rather than duplicated in Git; historical exact-session snapshots remain stored.

[Machine-readable coverage](../examples/evidence-calculation-v084/coverage-summary.json) is computed from exact pinned routes, not a measure of production readiness.

```sh
python scripts/build_path_calculation.py --release 84 --check
python scripts/build_path_calculation.py --release 84 --expand positive --output /tmp/aiku-path-84-snapshot.json
python scripts/build_path_calculation.py --release 84 --expand positive-lte --output /tmp/aiku-path-84-snapshot-lte.json
aiku calculate-evidence --definition examples/evidence-calculation-v084/definition.json --snapshot /tmp/aiku-path-84-snapshot.json --overlay examples/evidence-calculation-v084/overlay.json --request examples/evidence-calculation-v084/request-dl.json --pack knowledge/packs/transport-core --bindings examples/evidence-bindings/transport-core-v025-catalog.yaml --capabilities examples/capabilities/telecom-v0.11.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v084/definition-lte.json --snapshot /tmp/aiku-path-84-snapshot-lte.json --overlay examples/evidence-calculation-v084/overlay-lte.json --request examples/evidence-calculation-v084/request-dl-lte.json --pack knowledge/packs/transport-core --bindings examples/evidence-bindings/transport-core-v025-catalog.yaml --capabilities examples/capabilities/telecom-v0.11.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v084/definition-boundary.json --snapshot examples/evidence-calculation-v084/positive-boundary.json --overlay examples/evidence-calculation-v084/overlay-boundary.json --request examples/evidence-calculation-v084/request-dl-boundary.json --pack knowledge/packs/transport-core --bindings examples/evidence-bindings/transport-boundary-catalog.yaml --capabilities examples/capabilities/telecom-v0.3.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v084/definition-upf.json --snapshot examples/evidence-calculation-v084/positive-upf.json --overlay examples/evidence-calculation-v084/overlay-upf.json --request examples/evidence-calculation-v084/request-dl-upf.json --pack knowledge/packs/transport-core --bindings examples/evidence-bindings/upf-forwarding-catalog.yaml --capabilities examples/capabilities/telecom-v0.3.yaml
```
