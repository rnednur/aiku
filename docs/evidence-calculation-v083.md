# v0.83 — UPF, PFCP and core service dependencies

Definition 0.56.0, 40 additional required routes. Transport/core: **200/264 (75.8%)**, 50/66 hypotheses; overall **2,127/3,671 (57.9%)**, 528/914 complete hypotheses and 1527 distinct calculator IDs.

New mechanisms:

- `net.path.upf-forwarding-gap`
- `net.path.upf-rule-application`
- `net.path.pfcp-session-gap`
- `net.path.pfcp-association-gap`
- `net.path.upf-processing-pressure`
- `net.path.core-control-timeout`
- `net.path.core-service-reject`
- `net.path.core-shared-dependency`
- `net.path.anchor-relocation-gap`
- `net.path.external-path-gap`


The synthetic comparison contract consumes independently normalized, eligible observation ledgers on exact route-pinned sources. Each normalized observation numerator describes a named prequalified mechanism; the independent corroboration ledger explicitly reconciles its eligible population and feasible intersection with the first. The discriminator checks known alternative explanations, not the absence of data. These are arithmetic and integration contracts for normalized observations; deriving these numerators and exclusions from raw vendor counters, configuration, procedure and packet metadata is a separate onboarding task. The sample proportions and thresholds are illustrative, not operator policy or standardized limits.

Missing, incomplete, contradictory, duplicate or impossible qualified observations remain unknown. Dual-compatible units have an NR representative, with LTE-only targets in a separate overlay. Positive observations are independent engineered populations, not simultaneous network faults or established causes. No live collection, subscriber identifiers, packet payload, vendor mappings or network changes.

Transport-boundary e2/e3 use historical definition 0.53.1 with the exact session/path/direction scope and catalog pins. They are never merged with a cohort replay.

UPF-forwarding e2/e3 likewise use historical definition 0.56.1; both exact session contracts account for known unique ingress/egress and explicit outcomes, reject incomplete identity or timing, and distinguish policy and path-change exclusions.

Large comparison positive snapshots are regenerated from the digest-pinned manifest rather than duplicated in Git; historical exact-session snapshots remain stored.

[Machine-readable coverage](../examples/evidence-calculation-v083/coverage-summary.json) is computed from exact pinned routes, not a measure of production readiness.

```sh
python scripts/build_path_calculation.py --release 83 --check
python scripts/build_path_calculation.py --release 83 --expand positive --output /tmp/aiku-path-83-snapshot.json
python scripts/build_path_calculation.py --release 83 --expand positive-lte --output /tmp/aiku-path-83-snapshot-lte.json
aiku calculate-evidence --definition examples/evidence-calculation-v083/definition.json --snapshot /tmp/aiku-path-83-snapshot.json --overlay examples/evidence-calculation-v083/overlay.json --request examples/evidence-calculation-v083/request-dl.json --pack knowledge/packs/transport-core --bindings examples/evidence-bindings/transport-core-v025-catalog.yaml --capabilities examples/capabilities/telecom-v0.11.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v083/definition-lte.json --snapshot /tmp/aiku-path-83-snapshot-lte.json --overlay examples/evidence-calculation-v083/overlay-lte.json --request examples/evidence-calculation-v083/request-dl-lte.json --pack knowledge/packs/transport-core --bindings examples/evidence-bindings/transport-core-v025-catalog.yaml --capabilities examples/capabilities/telecom-v0.11.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v083/definition-boundary.json --snapshot examples/evidence-calculation-v083/positive-boundary.json --overlay examples/evidence-calculation-v083/overlay-boundary.json --request examples/evidence-calculation-v083/request-dl-boundary.json --pack knowledge/packs/transport-core --bindings examples/evidence-bindings/transport-boundary-catalog.yaml --capabilities examples/capabilities/telecom-v0.3.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v083/definition-upf.json --snapshot examples/evidence-calculation-v083/positive-upf.json --overlay examples/evidence-calculation-v083/overlay-upf.json --request examples/evidence-calculation-v083/request-dl-upf.json --pack knowledge/packs/transport-core --bindings examples/evidence-bindings/upf-forwarding-catalog.yaml --capabilities examples/capabilities/telecom-v0.3.yaml
```
