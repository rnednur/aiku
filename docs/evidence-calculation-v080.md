# v0.80 — Transport queues, policy, loss and service quality

Definition 0.53.0, 40 additional required routes. Transport/core: **80/264 (30.3%)**, 20/66 hypotheses; overall **2,007/3,671 (54.7%)**, 498/914 complete hypotheses and 1437 distinct calculator IDs.

New mechanisms:

- `net.path.link-utilization-saturation`
- `net.path.transport-queue-delay`
- `net.path.transport-boundary-loss`
- `net.path.transport-queue-drop`
- `net.path.transport-policer`
- `net.path.transport-shaper`
- `net.path.class-marking-mismatch`
- `net.path.transport-jitter`
- `net.path.transport-error-discard-mix`
- `net.path.microburst-pressure`


The synthetic comparison contract consumes independently normalized, eligible observation ledgers on exact route-pinned sources. Each normalized observation numerator describes a named prequalified mechanism; the independent corroboration ledger explicitly reconciles its eligible population and feasible intersection with the first. The discriminator checks known alternative explanations, not the absence of data. These are arithmetic and integration contracts for normalized observations; deriving these numerators and exclusions from raw vendor counters, configuration, procedure and packet metadata is a separate onboarding task. The sample proportions and thresholds are illustrative, not operator policy or standardized limits.

Missing, incomplete, contradictory, duplicate or impossible qualified observations remain unknown. Dual-compatible units have an NR representative, with LTE-only targets in a separate overlay. Positive observations are independent engineered populations, not simultaneous network faults or established causes. No live collection, subscriber identifiers, packet payload, vendor mappings or network changes.

Transport-boundary e2/e3 use historical definition 0.53.1 with the exact session/path/direction scope and catalog pins. They are never merged with a cohort replay.

Large comparison positive snapshots are regenerated from the digest-pinned manifest rather than duplicated in Git; historical exact-session snapshots remain stored.

[Machine-readable coverage](../examples/evidence-calculation-v080/coverage-summary.json) is computed from exact pinned routes, not a measure of production readiness.

```sh
python scripts/build_path_calculation.py --release 80 --check
python scripts/build_path_calculation.py --release 80 --expand positive --output /tmp/aiku-path-80-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v080/definition.json --snapshot /tmp/aiku-path-80-snapshot.json --overlay examples/evidence-calculation-v080/overlay.json --request examples/evidence-calculation-v080/request-dl.json --pack knowledge/packs/transport-core --bindings examples/evidence-bindings/transport-core-v025-catalog.yaml --capabilities examples/capabilities/telecom-v0.11.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v080/definition-boundary.json --snapshot examples/evidence-calculation-v080/positive-boundary.json --overlay examples/evidence-calculation-v080/overlay-boundary.json --request examples/evidence-calculation-v080/request-dl-boundary.json --pack knowledge/packs/transport-core --bindings examples/evidence-bindings/transport-boundary-catalog.yaml --capabilities examples/capabilities/telecom-v0.3.yaml
```
