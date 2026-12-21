# Synthetic recipe: Low observed utilization is not proof of excess capacity

**Recipe:** `synthetic.site_energy_low_utilization` (0.1.0). **Unit:** `site.en.low-utilization` (0.18.0). **Catalog:** `synthetic.telecom.data-capabilities` (0.7.0).

Read-only metadata for an OKF harness. Four bound predicates, not data-source access, measured results, or a validated classifier.

## Required scope

`boundary_token` (opaque_token), `window_start` (timestamp), `window_end` (timestamp), `service_scope_token` (opaque_token), `cluster_scope_token` (opaque_token), `asset_scope_token` (opaque_token), `baseline_token` (opaque_token), `baseline_start` (timestamp), `baseline_end` (timestamp). Resolve effective boundary, membership and time independently; validate time order, coverage, allocation, eligibility and access in the harness. Unknown stays unknown.

## Logical dependencies

- `synthetic.site_energy_assets`: Parent/child meter and equipment roles, effective validity, included/excluded loads, AC/DC, storage flow, allocation method and uncertainty. Nonoverlapping accounting boundary is externally qualified.
- `synthetic.site_energy_load`: Actual eligible resource-time, occupied/configured versus available, directional offered/served/blocked demand, peak strata, radio/load/quality context; no inferred idle users.
- `synthetic.site_energy_service`: Eligible served/blocked/unknown demand, coverage alternatives, availability, access/retainability/throughput/QoS strata, visibility and unknowns; no individual history or policy inference.
- `synthetic.site_energy_relationships`: Actual cluster members, serving/neighbor directed relationships, independent overlap evidence, shared power/transport dependencies and validity; no adjacency inferred from distance alone.
- `synthetic.site_energy_states`: Effective resource availability, asset role, state transitions and time, independently observed outcome, planned work and concurrent change episodes; no execution path.
- `synthetic.site_energy_comparison`: Matched membership, scope, windows, workload, ambient and equipment strata, comparator contamination, known uncertainty, completeness and method/version. No causal claim.

## Independent assertions

- **symptom** (`site_energy_anomaly_observed`): Qualified site/equipment or cluster energy, delivered service, asset/resource state, coverage or investment scenario discrepancy; not alone evidence of a fault, a saving, an attributable effect or a decision.
- **e1** (`site_energy_low_utilization_observation`): Comparable eligible intervals show low actual occupied resources and low traffic.
- **e2** (`site_energy_low_utilization_corroboration`): Demand/access outcomes, available versus configured resource-time and coverage obligations distinguish genuine slack.
- **e3** (`site_energy_low_utilization_discriminator`): Exclude denied demand, outage, sparse sampling and unsupported extrapolation to peak periods.

Return each flag independently, with lineage and freshness. A qualified observation is not causal attribution; never infer collection or execution authorization. A missing or suppressed input is not a negative observation. Preserve explicit outcome and comparison uncertainty.
