# Synthetic recipe: Energy comparison uses inconsistent physical meter boundaries

**Recipe:** `synthetic.site_energy_meter_boundary_gap` (0.1.0). **Unit:** `site.en.meter-boundary-gap` (0.18.0). **Catalog:** `synthetic.telecom.data-capabilities` (0.7.0).

Read-only metadata for an OKF harness. Four bound predicates, not data-source access, measured results, or a validated classifier.

## Required scope

`boundary_token` (opaque_token), `window_start` (timestamp), `window_end` (timestamp), `baseline_token` (opaque_token), `baseline_start` (timestamp), `baseline_end` (timestamp). Resolve effective boundary, membership and time independently; validate time order, coverage, allocation, eligibility and access in the harness. Unknown stays unknown.

## Logical dependencies

- `synthetic.site_energy_meter`: Meter token, declared physical boundary, interval, kWh reading or qualified delta, power samples/calibration/cadence, completeness, polarity, reset/replacement and uncertainty. No inferred missing interval.
- `synthetic.site_energy_assets`: Parent/child meter and equipment roles, effective validity, included/excluded loads, AC/DC, storage flow, allocation method and uncertainty. Nonoverlapping accounting boundary is externally qualified.
- `synthetic.site_energy_comparison`: Matched membership, scope, windows, workload, ambient and equipment strata, comparator contamination, known uncertainty, completeness and method/version. No causal claim.

## Independent assertions

- **symptom** (`site_energy_anomaly_observed`): Qualified site/equipment or cluster energy, delivered service, asset/resource state, coverage or investment scenario discrepancy; not alone evidence of a fault, a saving, an attributable effect or a decision.
- **e1** (`site_energy_meter_boundary_gap_observation`): Reported energy changes when the effective metering boundary changes.
- **e2** (`site_energy_meter_boundary_gap_corroboration`): Meter topology, effective asset inventory and independent readings confirm excluded or newly included loads.
- **e3** (`site_energy_meter_boundary_gap_discriminator`): Exclude actual consumption change on a stable boundary; reconcile overlapping meters and upstream/downstream flows.

Return each flag independently, with lineage and freshness. A qualified observation is not causal attribution; never infer collection or execution authorization. A missing or suppressed input is not a negative observation. Preserve explicit outcome and comparison uncertainty.
