# v0.103 — Vertical context, venues and aggregate traffic

Definition 0.76.0; 40 newly implemented required routes. Geospatial: **160/320 (50.0%)**, 40/80 hypotheses; overall **2,855/3,671 (77.8%)**, 710/914 complete hypotheses and 2076 distinct calculator IDs.

New mechanisms:

- `geo.int.basement-gap`
- `geo.int.high-rise-gap`
- `geo.int.indoor-outdoor-gap`
- `geo.int.vertical-context-gap`
- `geo.int.dwell-hotspot-gap`
- `geo.int.venue-load-gap`
- `geo.int.small-cell-offload-gap`
- `geo.int.displaced-load`
- `geo.int.aggregate-flow-shift`
- `geo.int.diurnal-spatial-shift`

These are typed read-only evidence recipes over independently qualified synthetic aggregate observations. They compare exact context, scope, source lineage and sample identities, and separate corroboration from known alternatives. Geographic geometry and spatial joins (including coordinates, polygon intersection, grid adjacency, route map matching and model holdouts) are upstream normalized inputs, not GIS algorithms. Missing, suppressed, censored or unqualified observations are never converted to failed service or zero exposure. Thresholds, such as 5 dB and the minimum support count, are illustrative, not operator policy. Evidence supports or refutes a predicate, not a causal or operational conclusion. NR represents dual-compatible hypotheses; no vendor-specific LTE/NR mappings, real data, privacy authorization or field validation are claimed.

Exact historical definition pins (separate replays, never joined to comparison scope): `coverage`, `corridor`.

## Replay

```bash
python scripts/build_geo_calculation.py --release 103 --expand positive --output /tmp/aiku-geo-103-dl-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v103/definition.json --snapshot /tmp/aiku-geo-103-dl-snapshot.json --overlay examples/evidence-calculation-v103/overlay.json --request examples/evidence-calculation-v103/request-dl.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geospatial-intelligence-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
python scripts/build_geo_calculation.py --release 103 --expand positive-ul --output /tmp/aiku-geo-103-ul-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v103/definition.json --snapshot /tmp/aiku-geo-103-ul-snapshot.json --overlay examples/evidence-calculation-v103/overlay.json --request examples/evidence-calculation-v103/request-ul.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geospatial-intelligence-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v103/definition-coverage.json --snapshot examples/evidence-calculation-v103/positive-coverage.json --overlay examples/evidence-calculation-v103/overlay-coverage.json --request examples/evidence-calculation-v103/request-dl-coverage.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geo-coverage-catalog.yaml --capabilities examples/capabilities/telecom-v0.5.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v103/definition-corridor.json --snapshot examples/evidence-calculation-v103/positive-corridor.json --overlay examples/evidence-calculation-v103/overlay-corridor.json --request examples/evidence-calculation-v103/request-dl-corridor.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geo-corridor-catalog.yaml --capabilities examples/capabilities/telecom-v0.5.yaml
```
