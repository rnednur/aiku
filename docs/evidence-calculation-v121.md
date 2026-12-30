# v0.121 — Trigger qualification, case identity and lifecycle

Definition 0.94.0; 40 newly implemented required routes. Investigation: **40/144 (27.8%)**, 10/36 hypotheses; overall **3,567/3,671 (97.2%)**, 888/914 complete hypotheses and 2631 distinct calculator IDs.

New mechanisms:

- `invest.int.silent-trigger-gap`
- `invest.int.duplicate-investigation`
- `invest.int.repeat-trigger`
- `invest.int.transient-trigger`
- `invest.int.forecast-trigger`
- `invest.int.trigger-data-gap`
- `invest.int.trigger-threshold-drift`
- `invest.int.case-reopen`
- `invest.int.scope-expansion`
- `invest.int.cooldown-conflict`

These are typed, read-only evidence recipes over qualified synthetic case, source lineage, temporal and review-policy observations. The historical contracts intentionally have no direction field and pin the case, scope, episode and as-of explicitly. The primary catalog includes DL/UL as exact comparison-context fields; no operational collection follows. Assertions and candidate outcomes preserve the explicit true/false/unknown partition: missing route, stale record and unresolved qualification are not negative evidence. An access-status observation is not permission; an escalation condition is not an action. Quotas are request counts, not estimated query cost. Scope overlap is not a deduplication action; an observed evidence-value gap is not statistical information gain. A reviewed outcome or recorded closure is not proof of causal benefit, and proposed feedback does not promote a bundle automatically. Thresholds and versioned metadata are illustrative only; real vendor/organizational mappings, operator policies, production validation, actual execution or private data capture are not claimed. NR represents dual-compatible hypotheses.

Exact historical definition pins (four routes each, separate directionless replays): `silent-trigger-gap`, `duplicate-investigation`.

## Replay

```bash
python scripts/build_investigation_calculation.py --release 121 --expand positive --output /tmp/aiku-investigation-121-dl-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v121/definition.json --snapshot /tmp/aiku-investigation-121-dl-snapshot.json --overlay examples/evidence-calculation-v121/overlay.json --request examples/evidence-calculation-v121/request-dl.json --pack knowledge/packs/investigation-intelligence --bindings examples/evidence-bindings/investigation-intelligence-v027-catalog.yaml --capabilities examples/capabilities/telecom-v0.13.yaml
python scripts/build_investigation_calculation.py --release 121 --expand positive-ul --output /tmp/aiku-investigation-121-ul-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v121/definition.json --snapshot /tmp/aiku-investigation-121-ul-snapshot.json --overlay examples/evidence-calculation-v121/overlay.json --request examples/evidence-calculation-v121/request-ul.json --pack knowledge/packs/investigation-intelligence --bindings examples/evidence-bindings/investigation-intelligence-v027-catalog.yaml --capabilities examples/capabilities/telecom-v0.13.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v121/definition-silent-trigger-gap.json --snapshot examples/evidence-calculation-v121/positive-silent-trigger-gap.json --overlay examples/evidence-calculation-v121/overlay-silent-trigger-gap.json --request examples/evidence-calculation-v121/request-silent-trigger-gap.json --pack knowledge/packs/investigation-intelligence --bindings examples/evidence-bindings/investigation-silent-trigger-gap-catalog.yaml --capabilities examples/capabilities/telecom-v0.8.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v121/definition-duplicate-investigation.json --snapshot examples/evidence-calculation-v121/positive-duplicate-investigation.json --overlay examples/evidence-calculation-v121/overlay-duplicate-investigation.json --request examples/evidence-calculation-v121/request-duplicate-investigation.json --pack knowledge/packs/investigation-intelligence --bindings examples/evidence-bindings/investigation-duplicate-investigation-catalog.yaml --capabilities examples/capabilities/telecom-v0.8.yaml
```
