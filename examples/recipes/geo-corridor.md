# Synthetic recipe: Qualified mobility failures recur on a traveled corridor segment

**Recipe:** `synthetic.spatial_corridor` (0.1.0). **AIKU:** `geo.int.corridor-mobility-gap` (0.15.0). **Catalog:** `synthetic.telecom.data-capabilities` (0.5.0).

Inert OKF-style metadata, not an executable spatial query, model, classifier or production decision.

## Required scope

Required opaque tokens and typed interval/direction: `zone_token`, `window_start`, `window_end`, `cell_token`, `cohort_token`, `direction`, `corridor_token`.

Compare privacy-qualified segment/direction/speed classes, position uncertainty, eligible transition stages and actual cell context; do not reconstruct individual mobility.

A harness must independently resolve actual effective-time spatial-to-network mappings, geometry version/CRS, sampling/measurement uncertainty, privacy suppression, and comparable eligible cohort. No exact coordinates, addresses, member identifiers or individual trajectories. Missing mappings remain unknown.

## Reusable logical dependencies

- `synthetic.spatial_grid_context`: Read versioned spatial grid and geometry metadata; no real geometry or raw location. Grid system and implementation version, resolution, area, hierarchy, boundary policy, CRS/axis metadata, uncertainty; exact intersection is independent of logical hierarchy..

- `synthetic.spatial_sample_binding`: Read approved aggregate observation-to-zone, actual serving context and eligible cohort binding. Effective mapping, position-method/uncertainty class, match quality, observed versus candidate association, source vintage and unresolved allocation; no point-level coordinates or identity..

- `synthetic.spatial_rf_service`: Read existing qualified aggregate RF/access/mobility/service outcome observations at defined boundaries. Measurement definition, compatible signal/boundary, eligible demand and outcomes, support count, uncertainty, collection coverage and suppression state; not measurements synthesized from forecasts..

- `synthetic.spatial_exposure`: Read approved eligible aggregate exposure and deduplicated known and unknown outcome categories. Eligibility and unit, unique aggregate eligible/failed/served/unknown counts, reporting completeness, suppression, denominator and deduplication method; no member identifier or individual path..

- `synthetic.spatial_mobility`: Read existing approved aggregate corridor travel and mobility-stage outcomes. Qualified mobility stage, corridor direction/speed class, mapping confidence, target eligibility, aggregate transition counts and unknown cases; no trajectories or individual events..

- `synthetic.spatial_context`: Read effective-dated zone context and permitted environmental/POI/corridor classification. Coarse morphology, indoor/outdoor/height category, terrain, road/rail, POI and geometry validity, overlap policy and source provenance; no real address or individual location..

- `synthetic.network_topology`: Read effective-time cell/node relationships without inferring physical path. Typed source/target roles, relation validity and independently verified dependency; unresolved identities explicit.

- `synthetic.serving_configuration`: Read scoped effective configuration and deployment context. Applicable RAT, band, carrier, resource and role state with effective timestamps; no vendor parameter names.

- `synthetic.cell_pm`: Read scoped cell and carrier PM with semantic revision and known collection coverage. Metric identity, numerator, denominator, unit, eligible exposure, interval, coverage.

- `synthetic.baseline_cohorts`: Read versioned matched historical cohort summaries. Metric semantics, cohort definition, eligible denominator, common support, missingness and uncertainty.

## Assertions

- e2 `synthetic.corroborate_spatial_corridor`: Independent source/target RF and mobility-stage outcomes corroborate the localized issue.

- e3 `synthetic.discriminate_spatial_corridor`: Exclude map-match uncertainty, sample scarcity, target eligibility and stationary users.

Return 1 only with independently supported, matched evidence; 0 only for explicit refutation; omit unknown, suppressed, stale or inapplicable assertions. A passing fixture does not validate a field hypothesis. No live data collection or execution is authorized.
