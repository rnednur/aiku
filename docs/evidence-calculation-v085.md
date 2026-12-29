# v0.85 — DNS, application gateways and core stage/delay (transport/core inventory complete)

Definition 0.58.0, 24 additional required routes. Transport/core: **264/264 (100.0%)**, 66/66 hypotheses; overall **2,191/3,671 (59.7%)**, 544/914 complete hypotheses and 1575 distinct calculator IDs.

New mechanisms:

- `net.path.dns-timeout`
- `net.path.dns-negative-response`
- `net.path.dns-delay-cohort`
- `net.path.application-gateway-gap`
- `net.path.amf-smf-stage-gap`
- `net.path.upf-scoped-delay`


The synthetic comparison contract consumes independently normalized, eligible observation ledgers on exact route-pinned sources. Each normalized observation numerator describes a named prequalified mechanism; the independent corroboration ledger explicitly reconciles its eligible population and feasible intersection with the first. The discriminator checks known alternative explanations, not the absence of data. These are arithmetic and integration contracts for normalized observations; deriving these numerators and exclusions from raw vendor counters, configuration, procedure and packet metadata is a separate onboarding task. The sample proportions and thresholds are illustrative, not operator policy or standardized limits.

Missing, incomplete, contradictory, duplicate or impossible qualified observations remain unknown. Dual-compatible units have an NR representative, with LTE-only targets in a separate overlay. Positive observations are independent engineered populations, not simultaneous network faults or established causes. No live collection, subscriber identifiers, packet payload, vendor mappings or network changes.

Transport-boundary e2/e3 use historical definition 0.53.1 with the exact session/path/direction scope and catalog pins. They are never merged with a cohort replay.

UPF-forwarding e2/e3 likewise use historical definition 0.56.1; both exact session contracts account for known unique ingress/egress and explicit outcomes, reject incomplete identity or timing, and distinguish policy and path-change exclusions.

Large comparison positive snapshots are regenerated from the digest-pinned manifest rather than duplicated in Git; historical exact-session snapshots remain stored.

[Machine-readable coverage](../examples/evidence-calculation-v085/coverage-summary.json) is computed from exact pinned routes, not a measure of production readiness.

```sh
python scripts/build_path_calculation.py --release 85 --check
python scripts/build_path_calculation.py --release 85 --expand positive --output /tmp/aiku-path-85-snapshot.json
python scripts/build_path_calculation.py --release 85 --expand positive-lte --output /tmp/aiku-path-85-snapshot-lte.json
aiku calculate-evidence --definition examples/evidence-calculation-v085/definition.json --snapshot /tmp/aiku-path-85-snapshot.json --overlay examples/evidence-calculation-v085/overlay.json --request examples/evidence-calculation-v085/request-dl.json --pack knowledge/packs/transport-core --bindings examples/evidence-bindings/transport-core-v025-catalog.yaml --capabilities examples/capabilities/telecom-v0.11.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v085/definition-lte.json --snapshot /tmp/aiku-path-85-snapshot-lte.json --overlay examples/evidence-calculation-v085/overlay-lte.json --request examples/evidence-calculation-v085/request-dl-lte.json --pack knowledge/packs/transport-core --bindings examples/evidence-bindings/transport-core-v025-catalog.yaml --capabilities examples/capabilities/telecom-v0.11.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v085/definition-boundary.json --snapshot examples/evidence-calculation-v085/positive-boundary.json --overlay examples/evidence-calculation-v085/overlay-boundary.json --request examples/evidence-calculation-v085/request-dl-boundary.json --pack knowledge/packs/transport-core --bindings examples/evidence-bindings/transport-boundary-catalog.yaml --capabilities examples/capabilities/telecom-v0.3.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v085/definition-upf.json --snapshot examples/evidence-calculation-v085/positive-upf.json --overlay examples/evidence-calculation-v085/overlay-upf.json --request examples/evidence-calculation-v085/request-dl-upf.json --pack knowledge/packs/transport-core --bindings examples/evidence-bindings/upf-forwarding-catalog.yaml --capabilities examples/capabilities/telecom-v0.3.yaml
```
