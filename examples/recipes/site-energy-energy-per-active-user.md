# Synthetic recipe: Qualified energy per active user is elevated

**Recipe:** `synthetic.site_energy_energy_per_active_user` (0.1.0). **Unit:** `site.en.energy-per-active-user` (0.18.0). **Catalog:** `synthetic.telecom.data-capabilities` (0.7.0).

Read-only metadata for an OKF harness. Four bound predicates, not data-source access, measured results, or a validated classifier.

## Required scope

`boundary_token` (opaque_token), `window_start` (timestamp), `window_end` (timestamp), `population_scope_token` (opaque_token), `service_scope_token` (opaque_token), `baseline_token` (opaque_token), `baseline_start` (timestamp), `baseline_end` (timestamp). Resolve effective boundary, membership and time independently; validate time order, coverage, allocation, eligibility and access in the harness. Unknown stays unknown.

## Logical dependencies

- `synthetic.site_energy_meter`: Meter token, declared physical boundary, interval, kWh reading or qualified delta, power samples/calibration/cadence, completeness, polarity, reset/replacement and uncertainty. No inferred missing interval.
- `synthetic.site_energy_assets`: Parent/child meter and equipment roles, effective validity, included/excluded loads, AC/DC, storage flow, allocation method and uncertainty. Nonoverlapping accounting boundary is externally qualified.
- `synthetic.site_energy_population`: Window-distinct count or integrated user-hours separately, known eligible population definition and thresholds, cross-cell/time deduplication, coverage and suppression. Absent/suppressed is unknown; no user records.
- `synthetic.site_energy_load`: Actual eligible resource-time, occupied/configured versus available, directional offered/served/blocked demand, peak strata, radio/load/quality context; no inferred idle users.
- `synthetic.site_energy_service`: Eligible served/blocked/unknown demand, coverage alternatives, availability, access/retainability/throughput/QoS strata, visibility and unknowns; no individual history or policy inference.
- `synthetic.site_energy_comparison`: Matched membership, scope, windows, workload, ambient and equipment strata, comparator contamination, known uncertainty, completeness and method/version. No causal claim.

## Independent assertions

- **symptom** (`site_energy_anomaly_observed`): Qualified site/equipment or cluster energy, delivered service, asset/resource state, coverage or investment scenario discrepancy; not alone evidence of a fault, a saving, an attributable effect or a decision.
- **e1** (`site_energy_energy_per_active_user_observation`): Complete aligned energy and positive privacy-approved window-distinct active-user denominator show higher kWh/user than a comparable reference.
- **e2** (`site_energy_energy_per_active_user_corroboration`): Audit user definition and deduplication, energy completeness and independent demand/user-time context.
- **e3** (`site_energy_energy_per_active_user_discriminator`): Exclude summing distinct users across time/cells, changed activity eligibility, suppressed count or zero denominator.

Return each flag independently, with lineage and freshness. A qualified observation is not causal attribution; never infer collection or execution authorization. A missing or suppressed input is not a negative observation. Preserve explicit outcome and comparison uncertainty.
