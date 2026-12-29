# v0.102 — Serving footprints and spatial mobility

Definition 0.75.0; 40 newly implemented required routes. Geospatial: **120/320 (37.5%)**, 30/80 hypotheses; overall **2,815/3,671 (76.7%)**, 700/914 complete hypotheses and 2046 distinct calculator IDs.

New mechanisms:

- `geo.int.corridor-mobility-gap`
- `geo.int.highway-direction-gap`
- `geo.int.rail-service-gap`
- `geo.int.street-corner-transition`
- `geo.int.insufficient-overlap`
- `geo.int.excessive-overlap`
- `geo.int.neighbor-eligibility-gap`
- `geo.int.dominance-ambiguity`
- `geo.int.serving-overshoot`
- `geo.int.unexpected-serving-footprint`

These are typed read-only evidence recipes over independently qualified synthetic aggregate observations. They compare exact context, scope, source lineage and sample identities, and separate corroboration from known alternatives. Geographic geometry and spatial joins (including coordinates, polygon intersection, grid adjacency, route map matching and model holdouts) are upstream normalized inputs, not GIS algorithms. Missing, suppressed, censored or unqualified observations are never converted to failed service or zero exposure. Thresholds, such as 5 dB and the minimum support count, are illustrative, not operator policy. Evidence supports or refutes a predicate, not a causal or operational conclusion. NR represents dual-compatible hypotheses; no vendor-specific LTE/NR mappings, real data, privacy authorization or field validation are claimed.

Exact historical definition pins (separate replays, never joined to comparison scope): `coverage`, `corridor`.

## Replay

```bash
python scripts/build_geo_calculation.py --release 102 --expand positive --output /tmp/aiku-geo-102-dl-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v102/definition.json --snapshot /tmp/aiku-geo-102-dl-snapshot.json --overlay examples/evidence-calculation-v102/overlay.json --request examples/evidence-calculation-v102/request-dl.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geospatial-intelligence-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
python scripts/build_geo_calculation.py --release 102 --expand positive-ul --output /tmp/aiku-geo-102-ul-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v102/definition.json --snapshot /tmp/aiku-geo-102-ul-snapshot.json --overlay examples/evidence-calculation-v102/overlay.json --request examples/evidence-calculation-v102/request-ul.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geospatial-intelligence-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v102/definition-coverage.json --snapshot examples/evidence-calculation-v102/positive-coverage.json --overlay examples/evidence-calculation-v102/overlay-coverage.json --request examples/evidence-calculation-v102/request-dl-coverage.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geo-coverage-catalog.yaml --capabilities examples/capabilities/telecom-v0.5.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v102/definition-corridor.json --snapshot examples/evidence-calculation-v102/positive-corridor.json --overlay examples/evidence-calculation-v102/overlay-corridor.json --request examples/evidence-calculation-v102/request-dl-corridor.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geo-corridor-catalog.yaml --capabilities examples/capabilities/telecom-v0.5.yaml
```
