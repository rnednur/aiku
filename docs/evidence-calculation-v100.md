# v0.100 — Spatial data quality and geometry

Definition 0.73.0; 40 newly implemented required routes. Geospatial: **40/320 (12.5%)**, 10/80 hypotheses; overall **2,735/3,671 (74.5%)**, 680/914 complete hypotheses and 1986 distinct calculator IDs.

New mechanisms:

- `geo.int.coordinate-reference-gap`
- `geo.int.location-uncertainty`
- `geo.int.inventory-vintage-gap`
- `geo.int.geometry-overlap-gap`
- `geo.int.grid-parent-boundary-gap`
- `geo.int.grid-area-normalization-gap`
- `geo.int.grid-resolution-gap`
- `geo.int.poi-overlap-gap`
- `geo.int.corridor-map-match-gap`
- `geo.int.pci-spatial-ambiguity`

These are typed read-only evidence recipes over independently qualified synthetic aggregate observations. They compare exact context, scope, source lineage and sample identities, and separate corroboration from known alternatives. Geographic geometry and spatial joins (including coordinates, polygon intersection, grid adjacency, route map matching and model holdouts) are upstream normalized inputs, not GIS algorithms. Missing, suppressed, censored or unqualified observations are never converted to failed service or zero exposure. Thresholds, such as 5 dB and the minimum support count, are illustrative, not operator policy. Evidence supports or refutes a predicate, not a causal or operational conclusion. NR represents dual-compatible hypotheses; no vendor-specific LTE/NR mappings, real data, privacy authorization or field validation are claimed.

## Replay

```bash
python scripts/build_geo_calculation.py --release 100 --expand positive --output /tmp/aiku-geo-100-dl-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v100/definition.json --snapshot /tmp/aiku-geo-100-dl-snapshot.json --overlay examples/evidence-calculation-v100/overlay.json --request examples/evidence-calculation-v100/request-dl.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geospatial-intelligence-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
python scripts/build_geo_calculation.py --release 100 --expand positive-ul --output /tmp/aiku-geo-100-ul-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v100/definition.json --snapshot /tmp/aiku-geo-100-ul-snapshot.json --overlay examples/evidence-calculation-v100/overlay.json --request examples/evidence-calculation-v100/request-ul.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geospatial-intelligence-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
```
