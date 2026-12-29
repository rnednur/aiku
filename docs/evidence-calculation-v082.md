# v0.82 — GTP-U tunnel lifecycle and segment paths

Definition 0.55.0, 40 additional required routes. Transport/core: **160/264 (60.6%)**, 40/66 hypotheses; overall **2,087/3,671 (56.9%)**, 518/914 complete hypotheses and 1497 distinct calculator IDs.

New mechanisms:

- `net.path.gtpu-context-mismatch`
- `net.path.gtpu-error-indication`
- `net.path.gtpu-peer-path-gap`
- `net.path.gtpu-path-switch-gap`
- `net.path.gtpu-end-marker-gap`
- `net.path.gtpu-duplicate-delivery`
- `net.path.gtpu-release-stale`
- `net.path.gtpu-encapsulation-gap`
- `net.path.n3-n9-segment-gap`
- `net.path.s1u-s5s8-segment-gap`


The synthetic comparison contract consumes independently normalized, eligible observation ledgers on exact route-pinned sources. Each normalized observation numerator describes a named prequalified mechanism; the independent corroboration ledger explicitly reconciles its eligible population and feasible intersection with the first. The discriminator checks known alternative explanations, not the absence of data. These are arithmetic and integration contracts for normalized observations; deriving these numerators and exclusions from raw vendor counters, configuration, procedure and packet metadata is a separate onboarding task. The sample proportions and thresholds are illustrative, not operator policy or standardized limits.

Missing, incomplete, contradictory, duplicate or impossible qualified observations remain unknown. Dual-compatible units have an NR representative, with LTE-only targets in a separate overlay. Positive observations are independent engineered populations, not simultaneous network faults or established causes. No live collection, subscriber identifiers, packet payload, vendor mappings or network changes.

Transport-boundary e2/e3 use historical definition 0.53.1 with the exact session/path/direction scope and catalog pins. They are never merged with a cohort replay.

Large comparison positive snapshots are regenerated from the digest-pinned manifest rather than duplicated in Git; historical exact-session snapshots remain stored.

[Machine-readable coverage](../examples/evidence-calculation-v082/coverage-summary.json) is computed from exact pinned routes, not a measure of production readiness.

```sh
python scripts/build_path_calculation.py --release 82 --check
python scripts/build_path_calculation.py --release 82 --expand positive --output /tmp/aiku-path-82-snapshot.json
python scripts/build_path_calculation.py --release 82 --expand positive-lte --output /tmp/aiku-path-82-snapshot-lte.json
aiku calculate-evidence --definition examples/evidence-calculation-v082/definition.json --snapshot /tmp/aiku-path-82-snapshot.json --overlay examples/evidence-calculation-v082/overlay.json --request examples/evidence-calculation-v082/request-dl.json --pack knowledge/packs/transport-core --bindings examples/evidence-bindings/transport-core-v025-catalog.yaml --capabilities examples/capabilities/telecom-v0.11.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v082/definition-lte.json --snapshot /tmp/aiku-path-82-snapshot-lte.json --overlay examples/evidence-calculation-v082/overlay-lte.json --request examples/evidence-calculation-v082/request-dl-lte.json --pack knowledge/packs/transport-core --bindings examples/evidence-bindings/transport-core-v025-catalog.yaml --capabilities examples/capabilities/telecom-v0.11.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v082/definition-boundary.json --snapshot examples/evidence-calculation-v082/positive-boundary.json --overlay examples/evidence-calculation-v082/overlay-boundary.json --request examples/evidence-calculation-v082/request-dl-boundary.json --pack knowledge/packs/transport-core --bindings examples/evidence-bindings/transport-boundary-catalog.yaml --capabilities examples/capabilities/telecom-v0.3.yaml
```
