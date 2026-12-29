# v0.104 — Model versus measured residuals

Definition 0.77.0; 40 newly implemented required routes. Geospatial: **200/320 (62.5%)**, 50/80 hypotheses; overall **2,895/3,671 (78.9%)**, 720/914 complete hypotheses and 2106 distinct calculator IDs.

New mechanisms:

- `geo.int.rsrp-residual`
- `geo.int.rsrq-residual`
- `geo.int.sinr-residual`
- `geo.int.dl-throughput-residual`
- `geo.int.ul-throughput-residual`
- `geo.int.latency-residual`
- `geo.int.jitter-residual`
- `geo.int.prb-load-residual`
- `geo.int.traffic-load-residual`
- `geo.int.offload-residual`

These are typed read-only evidence recipes over independently qualified synthetic aggregate observations. They compare exact context, scope, source lineage and sample identities, and separate corroboration from known alternatives. Geographic geometry and spatial joins (including coordinates, polygon intersection, grid adjacency, route map matching and model holdouts) are upstream normalized inputs, not GIS algorithms. Missing, suppressed, censored or unqualified observations are never converted to failed service or zero exposure. Thresholds, such as 5 dB and the minimum support count, are illustrative, not operator policy. Evidence supports or refutes a predicate, not a causal or operational conclusion. NR represents dual-compatible hypotheses; no vendor-specific LTE/NR mappings, real data, privacy authorization or field validation are claimed.

Exact historical definition pins (separate replays, never joined to comparison scope): `coverage`, `corridor`.

## Replay

```bash
python scripts/build_geo_calculation.py --release 104 --expand positive --output /tmp/aiku-geo-104-dl-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v104/definition.json --snapshot /tmp/aiku-geo-104-dl-snapshot.json --overlay examples/evidence-calculation-v104/overlay.json --request examples/evidence-calculation-v104/request-dl.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geospatial-intelligence-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
python scripts/build_geo_calculation.py --release 104 --expand positive-ul --output /tmp/aiku-geo-104-ul-snapshot.json
aiku calculate-evidence --definition examples/evidence-calculation-v104/definition.json --snapshot /tmp/aiku-geo-104-ul-snapshot.json --overlay examples/evidence-calculation-v104/overlay.json --request examples/evidence-calculation-v104/request-ul.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geospatial-intelligence-v026-catalog.yaml --capabilities examples/capabilities/telecom-v0.12.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v104/definition-coverage.json --snapshot examples/evidence-calculation-v104/positive-coverage.json --overlay examples/evidence-calculation-v104/overlay-coverage.json --request examples/evidence-calculation-v104/request-dl-coverage.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geo-coverage-catalog.yaml --capabilities examples/capabilities/telecom-v0.5.yaml
aiku calculate-evidence --definition examples/evidence-calculation-v104/definition-corridor.json --snapshot examples/evidence-calculation-v104/positive-corridor.json --overlay examples/evidence-calculation-v104/overlay-corridor.json --request examples/evidence-calculation-v104/request-dl-corridor.json --pack knowledge/packs/geospatial-intelligence --bindings examples/evidence-bindings/geo-corridor-catalog.yaml --capabilities examples/capabilities/telecom-v0.5.yaml
```
