# Synthetic recipe: Observed service unavailability recurs in a sampled geographic zone

**Recipe:** `synthetic.spatial_coverage` (0.1.0). **AIKU:** `geo.int.confirmed-dead-zone` (0.15.0). **Catalog:** `synthetic.telecom.data-capabilities` (0.5.0).

Inert OKF-style metadata, not an executable spatial query, model, classifier or production decision.

## Required scope

Required opaque tokens and typed interval/direction: `zone_token`, `window_start`, `window_end`, `cell_token`, `cohort_token`, `direction`.

Distinguish observed unavailable service from predicted weak coverage, missing samples, eligibility restrictions and nonradio failures.

A harness must independently resolve actual effective-time spatial-to-network mappings, geometry version/CRS, sampling/measurement uncertainty, privacy suppression, and comparable eligible cohort. No exact coordinates, addresses, member identifiers or individual trajectories. Missing mappings remain unknown.

## Reusable logical dependencies

- `synthetic.spatial_grid_context`: Read versioned spatial grid and geometry metadata; no real geometry or raw location. Grid system and implementation version, resolution, area, hierarchy, boundary policy, CRS/axis metadata, uncertainty; exact intersection is independent of logical hierarchy..

- `synthetic.spatial_sample_binding`: Read approved aggregate observation-to-zone, actual serving context and eligible cohort binding. Effective mapping, position-method/uncertainty class, match quality, observed versus candidate association, source vintage and unresolved allocation; no point-level coordinates or identity..

- `synthetic.spatial_rf_service`: Read existing qualified aggregate RF/access/mobility/service outcome observations at defined boundaries. Measurement definition, compatible signal/boundary, eligible demand and outcomes, support count, uncertainty, collection coverage and suppression state; not measurements synthesized from forecasts..

- `synthetic.spatial_exposure`: Read approved eligible aggregate exposure and deduplicated known and unknown outcome categories. Eligibility and unit, unique aggregate eligible/failed/served/unknown counts, reporting completeness, suppression, denominator and deduplication method; no member identifier or individual path..

- `synthetic.spatial_context`: Read effective-dated zone context and permitted environmental/POI/corridor classification. Coarse morphology, indoor/outdoor/height category, terrain, road/rail, POI and geometry validity, overlap policy and source provenance; no real address or individual location..

- `synthetic.network_topology`: Read effective-time cell/node relationships without inferring physical path. Typed source/target roles, relation validity and independently verified dependency; unresolved identities explicit.

- `synthetic.serving_configuration`: Read scoped effective configuration and deployment context. Applicable RAT, band, carrier, resource and role state with effective timestamps; no vendor parameter names.

- `synthetic.availability`: Read qualified availability independently of traffic absence. Verified state, eligible availability duration and missing intervals.

- `synthetic.fault_episodes`: Read normalized alarm episodes, not duplicated notifications. Pseudonymous event identity, lifecycle and severity category, time and collector completeness.

- `synthetic.cell_pm`: Read scoped cell and carrier PM with semantic revision and known collection coverage. Metric identity, numerator, denominator, unit, eligible exposure, interval, coverage.

## Assertions

- e2 `synthetic.corroborate_spatial_coverage`: Independent radio/access outcome evidence corroborates unavailable service despite eligible demand.

- e3 `synthetic.discriminate_spatial_coverage`: Exclude no reporting, indoor-only sample mix, device or subscription restrictions, and unrelated service-path outages.

Return 1 only with independently supported, matched evidence; 0 only for explicit refutation; omit unknown, suppressed, stale or inapplicable assertions. A passing fixture does not validate a field hypothesis. No live data collection or execution is authorized.
