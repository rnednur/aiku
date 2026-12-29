# v0.107 — Exposure, dependency and temporal experience (geospatial route inventory complete)

Definition 0.80.0; 40 newly implemented required routes. Geospatial: **320/320 (100.0%)**, 80/80 hypotheses; overall **3,015/3,671 (82.1%)**, 750/914 complete hypotheses and 2196 distinct calculator IDs.

New mechanisms:

- `geo.int.outage-exposure`
- `geo.int.outage-duration-censoring`
- `geo.int.shared-dependency-gap`
- `geo.int.alternate-service-gap`
- `geo.int.complaint-hotspot`
- `geo.int.recurrent-experience-gap`
- `geo.int.cohort-composition-gap`
- `geo.int.exposure-denominator-gap`
- `geo.int.temporal-alignment-gap`
- `geo.int.temporal-change-point`

These are typed read-only evidence recipes over independently qualified synthetic aggregate observations. They compare exact context, scope, source lineage and sample identities, and separate corroboration from known alternatives. Geographic geometry and spatial joins (including coordinates, polygon intersection, grid adjacency, route map matching and model holdouts) are upstream normalized inputs, not GIS algorithms. Missing, suppressed, censored or unqualified observations are never converted to failed service or zero exposure. Thresholds, such as 5 dB and the minimum support count, are illustrative, not operator policy. Evidence supports or refutes a predicate, not a causal or operational conclusion. NR represents dual-compatible hypotheses; no vendor-specific LTE/NR mappings, real data, privacy authorization or field validation are claimed.

Exact historical definition pins (separate replays, never joined to comparison scope): `coverage`, `corridor`, `residual`, `outage`.

## Replay

```bash
python scripts/build_geo_calculation.py --release 107 --expand positive --output /tmp/aiku-geo-107-dl-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v107/definition.json --snapshot /tmp/aiku-geo-107-dl-snapshot.json --overlay examples/evidence-calculation-v107/overlay.json --request examples/evidence-calculation-v107/request-dl.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geospatial-intelligence-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
python scripts/build_geo_calculation.py --release 107 --expand positive-ul --output /tmp/aiku-geo-107-ul-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v107/definition.json --snapshot /tmp/aiku-geo-107-ul-snapshot.json --overlay examples/evidence-calculation-v107/overlay.json --request examples/evidence-calculation-v107/request-ul.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geospatial-intelligence-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v107/definition-coverage.json --snapshot examples/evidence-calculation-v107/positive-coverage.json --overlay examples/evidence-calculation-v107/overlay-coverage.json --request examples/evidence-calculation-v107/request-dl-coverage.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geo-coverage-catalog.yaml --capabilities examples/capabilities/telecom-v0.5.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v107/definition-corridor.json --snapshot examples/evidence-calculation-v107/positive-corridor.json --overlay examples/evidence-calculation-v107/overlay-corridor.json --request examples/evidence-calculation-v107/request-dl-corridor.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geo-corridor-catalog.yaml --capabilities examples/capabilities/telecom-v0.5.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v107/definition-residual.json --snapshot examples/evidence-calculation-v107/positive-residual.json --overlay examples/evidence-calculation-v107/overlay-residual.json --request examples/evidence-calculation-v107/request-dl-residual.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geo-residual-catalog.yaml --capabilities examples/capabilities/telecom-v0.5.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v107/definition-outage.json --snapshot examples/evidence-calculation-v107/positive-outage.json --overlay examples/evidence-calculation-v107/overlay-outage.json --request examples/evidence-calculation-v107/request-dl-outage.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geo-outage-catalog.yaml --capabilities examples/capabilities/telecom-v0.5.yaml
```
