# v0.106 — Spatial statistics, sampling and privacy

Definition 0.79.0; 40 newly implemented required routes. Geospatial: **280/320 (87.5%)**, 70/80 hypotheses; overall **2,975/3,671 (81.0%)**, 740/914 complete hypotheses and 2166 distinct calculator IDs.

New mechanisms:

- `geo.int.interpolation-support-gap`
- `geo.int.scale-sensitivity`
- `geo.int.spatial-autocorrelation-gap`
- `geo.int.spatial-edge-gap`
- `geo.int.spatial-holdout-leakage`
- `geo.int.spatial-multiple-testing`
- `geo.int.measurement-selection-gap`
- `geo.int.small-sample-gap`
- `geo.int.privacy-suppression-gap`
- `geo.int.user-dedup-gap`

These are typed read-only evidence recipes over independently qualified synthetic aggregate observations. They compare exact context, scope, source lineage and sample identities, and separate corroboration from known alternatives. Geographic geometry and spatial joins (including coordinates, polygon intersection, grid adjacency, route map matching and model holdouts) are upstream normalized inputs, not GIS algorithms. Missing, suppressed, censored or unqualified observations are never converted to failed service or zero exposure. Thresholds, such as 5 dB and the minimum support count, are illustrative, not operator policy. Evidence supports or refutes a predicate, not a causal or operational conclusion. NR represents dual-compatible hypotheses; no vendor-specific LTE/NR mappings, real data, privacy authorization or field validation are claimed.

Exact historical definition pins (separate replays, never joined to comparison scope): `coverage`, `corridor`, `residual`.

## Replay

```bash
python scripts/build_geo_calculation.py --release 106 --expand positive --output /tmp/aiku-geo-106-dl-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v106/definition.json --snapshot /tmp/aiku-geo-106-dl-snapshot.json --overlay examples/evidence-calculation-v106/overlay.json --request examples/evidence-calculation-v106/request-dl.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geospatial-intelligence-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
python scripts/build_geo_calculation.py --release 106 --expand positive-ul --output /tmp/aiku-geo-106-ul-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v106/definition.json --snapshot /tmp/aiku-geo-106-ul-snapshot.json --overlay examples/evidence-calculation-v106/overlay.json --request examples/evidence-calculation-v106/request-ul.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geospatial-intelligence-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v106/definition-coverage.json --snapshot examples/evidence-calculation-v106/positive-coverage.json --overlay examples/evidence-calculation-v106/overlay-coverage.json --request examples/evidence-calculation-v106/request-dl-coverage.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geo-coverage-catalog.yaml --capabilities examples/capabilities/telecom-v0.5.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v106/definition-corridor.json --snapshot examples/evidence-calculation-v106/positive-corridor.json --overlay examples/evidence-calculation-v106/overlay-corridor.json --request examples/evidence-calculation-v106/request-dl-corridor.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geo-corridor-catalog.yaml --capabilities examples/capabilities/telecom-v0.5.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v106/definition-residual.json --snapshot examples/evidence-calculation-v106/positive-residual.json --overlay examples/evidence-calculation-v106/overlay-residual.json --request examples/evidence-calculation-v106/request-dl-residual.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geo-residual-catalog.yaml --capabilities examples/capabilities/telecom-v0.5.yaml
```
