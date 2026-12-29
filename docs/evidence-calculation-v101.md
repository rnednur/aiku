# v0.101 — Coverage and radio geography

Definition 0.74.0; 40 newly implemented required routes. Geospatial: **80/320 (25.0%)**, 20/80 hypotheses; overall **2,775/3,671 (75.6%)**, 690/914 complete hypotheses and 2016 distinct calculator IDs.

New mechanisms:

- `geo.int.confirmed-dead-zone`
- `geo.int.coverage-discontinuity`
- `geo.int.inter-site-gap`
- `geo.int.terrain-shadow-gap`
- `geo.int.coverage-redundancy-gap`
- `geo.int.low-band-only-gap`
- `geo.int.nr-beam-footprint-gap`
- `geo.int.uplink-spatial-gap`
- `geo.int.interference-footprint`
- `geo.int.adjacent-channel-context`

These are typed read-only evidence recipes over independently qualified synthetic aggregate observations. They compare exact context, scope, source lineage and sample identities, and separate corroboration from known alternatives. Geographic geometry and spatial joins (including coordinates, polygon intersection, grid adjacency, route map matching and model holdouts) are upstream normalized inputs, not GIS algorithms. Missing, suppressed, censored or unqualified observations are never converted to failed service or zero exposure. Thresholds, such as 5 dB and the minimum support count, are illustrative, not operator policy. Evidence supports or refutes a predicate, not a causal or operational conclusion. NR represents dual-compatible hypotheses; no vendor-specific LTE/NR mappings, real data, privacy authorization or field validation are claimed.

Exact historical definition pins (separate replays, never joined to comparison scope): `coverage`.

## Replay

```bash
python scripts/build_geo_calculation.py --release 101 --expand positive --output /tmp/aiku-geo-101-dl-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v101/definition.json --snapshot /tmp/aiku-geo-101-dl-snapshot.json --overlay examples/evidence-calculation-v101/overlay.json --request examples/evidence-calculation-v101/request-dl.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geospatial-intelligence-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
python scripts/build_geo_calculation.py --release 101 --expand positive-ul --output /tmp/aiku-geo-101-ul-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v101/definition.json --snapshot /tmp/aiku-geo-101-ul-snapshot.json --overlay examples/evidence-calculation-v101/overlay.json --request examples/evidence-calculation-v101/request-ul.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geospatial-intelligence-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v101/definition-coverage.json --snapshot examples/evidence-calculation-v101/positive-coverage.json --overlay examples/evidence-calculation-v101/overlay-coverage.json --request examples/evidence-calculation-v101/request-dl-coverage.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geo-coverage-catalog.yaml --capabilities examples/capabilities/telecom-v0.5.yaml
```
