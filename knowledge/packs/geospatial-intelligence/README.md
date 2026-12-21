# Geospatial network intelligence (v0.15.0)

**80 draft AIKUs**, 244 normalized evidence/control flags, 32 public technical
or methodological references, and 80 synthetic positive fixtures. This is the
thirteenth public research pack; the cumulative corpus contains 750 draft
knowledge units. No field validation, vendor mappings, live data access or
network change is implied.

| Investigation family | Drafts |
|---|---:|
| Location, grid and GIS integrity | 10 |
| Coverage gaps and morphology | 10 |
| Serving footprints and spatial interaction | 10 |
| Corridor, mobility and POI intelligence | 10 |
| Prediction versus measured RF | 10 |
| Prediction versus measured service and demand | 10 |
| Spatial service and outage impact | 10 |
| Spatial statistics, validation and uncertainty | 10 |

## Evidence and spatial contracts

- Spatial keys represent approved aggregate zones; actual cell, candidate cell,
  model, cohort, path, corridor, effective-time and direction are distinct
  concepts. Co-location, strongest predicted signal, and actual serving
  association are not interchangeable.
- Record grid implementation and resolution, geometry vintage, CRS/axis
  conventions, position uncertainty, valid match policy and source lineage.
  H3 logical hierarchy is not exact geometric containment; H3 cells have
  variable actual areas. OGC DGGS provides conceptual context, not a claim
  that H3 is an equal-area implementation. GeoParquet metadata does not
  establish the correctness of any geometry or join.
- Preserve eligible, observed, failed, served, unknown and suppressed
  populations, with approved aggregation/deduplication rules and distinct
  denominators for area density, exposure events and unique exposure.
  Unobserved measurement is not zero coverage; predicted footprint is not
  observed outage impact; actual alternative service needs independent evidence.
- Match prediction targets, measurement methods, candidate and actual context,
  model/configuration vintages, demand, direction and evaluation partition.
  Retain signed residuals and model/measurement uncertainty. Spatial
  dependence, multiple testing, grain sensitivity and leakage need qualified
  external methods; no statistical procedure is implemented.
- Restrict all examples and plans to opaque aggregate tokens, no actual
  coordinates, subscriber/device IDs, individual mobility trajectories,
  sensitive POI attendance or raw location records.

Every unit requires a qualified symptom, a case-specific observation,
independent corroboration, and discriminator for plausible confounders, with
three alternative in-pack hypotheses and read-only investigation. The
research profile's provenance label `public_standard` is also used for the
explicitly scoped non-normative H3 documentation, OGC abstract specification,
GeoParquet specification and methodological research/documentation; these
sources inform engineering hypotheses, not standards-defined classifiers.
Verify technology, actual releases, applicability and policy in a private
harness. The 80 synthetic positive examples test retrieval and gate semantics,
not hypothesis accuracy; regression tests exercise absent/refuted evidence.

## Evidence-to-data recipes

Pin [catalog version 0.5.0](../../../examples/capabilities/telecom-v0.5.yaml)
to the following metadata-only plans:

- [Confirmed dead zone](../../../examples/recipes/geo-coverage.md)
- [Spatial prediction residual cluster](../../../examples/recipes/geo-residual.md)
- [Outage exposure and alternative service](../../../examples/recipes/geo-outage.md)
- [Corridor mobility gap](../../../examples/recipes/geo-corridor.md)

See the [synthetic spatial exposure walkthrough](../../../examples/geospatial/exposure-walkthrough.md)
for a distinction between modeled exposure and qualified observed service.
The following command returns two unfilled evidence requests with referenced
logical source IDs and dependency metadata, not actual connector queries.

```sh
aiku validate knowledge/packs/geospatial-intelligence
aiku search knowledge/packs/geospatial-intelligence --observation knowledge/packs/geospatial-intelligence/example-observation.yaml --top-k 5
aiku assess knowledge/packs/geospatial-intelligence --observation knowledge/packs/geospatial-intelligence/example-observation.yaml --unit geo.int.confirmed-dead-zone
aiku validate-capabilities --catalog examples/capabilities/telecom-v0.5.yaml
aiku evidence-plan knowledge/packs/geospatial-intelligence --observation examples/evidence-bindings/geo-outage-exposure-incomplete.yaml --unit geo.int.outage-exposure --bindings examples/evidence-bindings/geo-outage-catalog.yaml --capabilities examples/capabilities/telecom-v0.5.yaml
```

No actual H3 library, GIS processing, prediction engine, outage computation,
hot-spot test or data connector is part of this release.
