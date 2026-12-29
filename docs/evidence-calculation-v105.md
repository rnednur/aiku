# v0.105 — Spatial model validation and calibration

Definition 0.78.0; 40 newly implemented required routes. Geospatial: **240/320 (75.0%)**, 60/80 hypotheses; overall **2,935/3,671 (80.0%)**, 730/914 complete hypotheses and 2136 distinct calculator IDs.

New mechanisms:

- `geo.int.residual-spatial-cluster`
- `geo.int.dominance-residual`
- `geo.int.handover-boundary-residual`
- `geo.int.indoor-penetration-residual`
- `geo.int.coverage-probability-gap`
- `geo.int.uncertainty-calibration-gap`
- `geo.int.model-target-mismatch`
- `geo.int.model-v-network-gap`
- `geo.int.model-drift`
- `geo.int.capacity-forecast-gap`

These are typed read-only evidence recipes over independently qualified synthetic aggregate observations. They compare exact context, scope, source lineage and sample identities, and separate corroboration from known alternatives. Geographic geometry and spatial joins (including coordinates, polygon intersection, grid adjacency, route map matching and model holdouts) are upstream normalized inputs, not GIS algorithms. Missing, suppressed, censored or unqualified observations are never converted to failed service or zero exposure. Thresholds, such as 5 dB and the minimum support count, are illustrative, not operator policy. Evidence supports or refutes a predicate, not a causal or operational conclusion. NR represents dual-compatible hypotheses; no vendor-specific LTE/NR mappings, real data, privacy authorization or field validation are claimed.

Exact historical definition pins (separate replays, never joined to comparison scope): `coverage`, `corridor`, `residual`.

## Replay

```bash
python scripts/build_geo_calculation.py --release 105 --expand positive --output /tmp/aiku-geo-105-dl-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v105/definition.json --snapshot /tmp/aiku-geo-105-dl-snapshot.json --overlay examples/evidence-calculation-v105/overlay.json --request examples/evidence-calculation-v105/request-dl.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geospatial-intelligence-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
python scripts/build_geo_calculation.py --release 105 --expand positive-ul --output /tmp/aiku-geo-105-ul-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v105/definition.json --snapshot /tmp/aiku-geo-105-ul-snapshot.json --overlay examples/evidence-calculation-v105/overlay.json --request examples/evidence-calculation-v105/request-ul.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geospatial-intelligence-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v105/definition-coverage.json --snapshot examples/evidence-calculation-v105/positive-coverage.json --overlay examples/evidence-calculation-v105/overlay-coverage.json --request examples/evidence-calculation-v105/request-dl-coverage.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geo-coverage-catalog.yaml --capabilities examples/capabilities/telecom-v0.5.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v105/definition-corridor.json --snapshot examples/evidence-calculation-v105/positive-corridor.json --overlay examples/evidence-calculation-v105/overlay-corridor.json --request examples/evidence-calculation-v105/request-dl-corridor.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geo-corridor-catalog.yaml --capabilities examples/capabilities/telecom-v0.5.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v105/definition-residual.json --snapshot examples/evidence-calculation-v105/positive-residual.json --overlay examples/evidence-calculation-v105/overlay-residual.json --request examples/evidence-calculation-v105/request-dl-residual.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geo-residual-catalog.yaml --capabilities examples/capabilities/telecom-v0.5.yaml
```
