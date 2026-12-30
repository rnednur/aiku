# v0.122 — Evidence qualification, contradiction and candidate discrimination

Definition 0.95.0; 40 newly implemented required routes. Investigation: **80/144 (55.6%)**, 20/36 hypotheses; overall **3,607/3,671 (98.3%)**, 898/914 complete hypotheses and 2663 distinct calculator IDs.

New mechanisms:

- `invest.int.contradictory-evidence`
- `invest.int.route-access-gap`
- `invest.int.insufficient-scope`
- `invest.int.lineage-overlap`
- `invest.int.stale-evidence`
- `invest.int.refuted-candidate`
- `invest.int.compound-hypothesis`
- `invest.int.shared-dependency`
- `invest.int.dependency-ambiguity`
- `invest.int.evidence-value-gap`

These are typed, read-only evidence recipes over qualified synthetic case, source lineage, temporal and review-policy observations. The historical contracts intentionally have no direction field and pin the case, scope, episode and as-of explicitly. The primary catalog includes DL/UL as exact comparison-context fields; no operational collection follows. Assertions and candidate outcomes preserve the explicit true/false/unknown partition: missing route, stale record and unresolved qualification are not negative evidence. An access-status observation is not permission; an escalation condition is not an action. Quotas are request counts, not estimated query cost. Scope overlap is not a deduplication action; an observed evidence-value gap is not statistical information gain. A reviewed outcome or recorded closure is not proof of causal benefit, and proposed feedback does not promote a bundle automatically. Thresholds and versioned metadata are illustrative only; real vendor/organizational mappings, operator policies, production validation, actual execution or private data capture are not claimed. NR represents dual-compatible hypotheses.

Exact historical definition pins (four routes each, separate directionless replays): `silent-trigger-gap`, `duplicate-investigation`, `contradictory-evidence`, `route-access-gap`.

## Replay

```bash
python scripts/build_investigation_calculation.py --release 122 --expand positive --output /tmp/aiku-investigation-122-dl-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v122/definition.json --snapshot /tmp/aiku-investigation-122-dl-snapshot.json --overlay examples/evidence-calculation-v122/overlay.json --request examples/evidence-calculation-v122/request-dl.json --pack knowledge/packs/investigation-intelligence --bindings examples/evidence-bindings/investigation-intelligence-v027-catalog.yaml --capabilities examples/capabilities/telecom-v0.13.yaml
python scripts/build_investigation_calculation.py --release 122 --expand positive-ul --output /tmp/aiku-investigation-122-ul-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v122/definition.json --snapshot /tmp/aiku-investigation-122-ul-snapshot.json --overlay examples/evidence-calculation-v122/overlay.json --request examples/evidence-calculation-v122/request-ul.json --pack knowledge/packs/investigation-intelligence --bindings examples/evidence-bindings/investigation-intelligence-v027-catalog.yaml --capabilities examples/capabilities/telecom-v0.13.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v122/definition-silent-trigger-gap.json --snapshot examples/evidence-calculation-v122/positive-silent-trigger-gap.json --overlay examples/evidence-calculation-v122/overlay-silent-trigger-gap.json --request examples/evidence-calculation-v122/request-silent-trigger-gap.json --pack knowledge/packs/investigation-intelligence --bindings examples/evidence-bindings/investigation-silent-trigger-gap-catalog.yaml --capabilities examples/capabilities/telecom-v0.8.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v122/definition-duplicate-investigation.json --snapshot examples/evidence-calculation-v122/positive-duplicate-investigation.json --overlay examples/evidence-calculation-v122/overlay-duplicate-investigation.json --request examples/evidence-calculation-v122/request-duplicate-investigation.json --pack knowledge/packs/investigation-intelligence --bindings examples/evidence-bindings/investigation-duplicate-investigation-catalog.yaml --capabilities examples/capabilities/telecom-v0.8.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v122/definition-contradictory-evidence.json --snapshot examples/evidence-calculation-v122/positive-contradictory-evidence.json --overlay examples/evidence-calculation-v122/overlay-contradictory-evidence.json --request examples/evidence-calculation-v122/request-contradictory-evidence.json --pack knowledge/packs/investigation-intelligence --bindings examples/evidence-bindings/investigation-contradictory-evidence-catalog.yaml --capabilities examples/capabilities/telecom-v0.8.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v122/definition-route-access-gap.json --snapshot examples/evidence-calculation-v122/positive-route-access-gap.json --overlay examples/evidence-calculation-v122/overlay-route-access-gap.json --request examples/evidence-calculation-v122/request-route-access-gap.json --pack knowledge/packs/investigation-intelligence --bindings examples/evidence-bindings/investigation-route-access-gap-catalog.yaml --capabilities examples/capabilities/telecom-v0.8.yaml
```
