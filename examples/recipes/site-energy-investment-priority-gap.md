# Synthetic recipe: Investment ranking is unstable under uncertain benefits and constraints

**Recipe:** `synthetic.site_energy_investment_priority_gap` (0.1.0). **Unit:** `site.en.investment-priority-gap` (0.18.0). **Catalog:** `synthetic.telecom.data-capabilities` (0.7.0).

Read-only metadata for an OKF harness. Four bound predicates, not data-source access, measured results, or a validated classifier.

## Required scope

`boundary_token` (opaque_token), `window_start` (timestamp), `window_end` (timestamp), `service_scope_token` (opaque_token), `cluster_scope_token` (opaque_token), `baseline_token` (opaque_token), `baseline_start` (timestamp), `baseline_end` (timestamp), `scenario_token` (opaque_token), `forecast_origin` (timestamp), `target_start` (timestamp), `target_end` (timestamp), `policy_token` (opaque_token). Resolve effective boundary, membership and time independently; validate time order, coverage, allocation, eligibility and access in the harness. Unknown stays unknown.

## Logical dependencies

- `synthetic.site_energy_assets`: Parent/child meter and equipment roles, effective validity, included/excluded loads, AC/DC, storage flow, allocation method and uncertainty. Nonoverlapping accounting boundary is externally qualified.
- `synthetic.site_energy_load`: Actual eligible resource-time, occupied/configured versus available, directional offered/served/blocked demand, peak strata, radio/load/quality context; no inferred idle users.
- `synthetic.site_energy_delivery`: Layer/boundary, decimal byte unit, DL/UL policy, actual service boundary, known eligible delivered volume, duplicate and retransmission accounting, complete intervals; no payload or identifiers.
- `synthetic.site_energy_service`: Eligible served/blocked/unknown demand, coverage alternatives, availability, access/retainability/throughput/QoS strata, visibility and unknowns; no individual history or policy inference.
- `synthetic.site_energy_relationships`: Actual cluster members, serving/neighbor directed relationships, independent overlap evidence, shared power/transport dependencies and validity; no adjacency inferred from distance alone.
- `synthetic.site_energy_comparison`: Matched membership, scope, windows, workload, ambient and equipment strata, comparator contamination, known uncertainty, completeness and method/version. No causal claim.
- `synthetic.site_energy_scenario`: Scenario version, candidate and alternative boundaries, model origin/horizon, approved nonfinancial constraints, resource/energy/service projections and uncertainty; actual outcomes separate. No real amounts.
- `synthetic.site_energy_policy`: Eligibility and obligation classes, service/risk constraints, abstract cost scope/horizon and uncertainty handling, approved policy version; no confidential values, ranking or execution.

## Independent assertions

- **symptom** (`site_energy_anomaly_observed`): Qualified site/equipment or cluster energy, delivered service, asset/resource state, coverage or investment scenario discrepancy; not alone evidence of a fault, a saving, an attributable effect or a decision.
- **e1** (`site_energy_investment_priority_gap_observation`): Relative candidate order changes under approved alternate scenarios or uncertainty bounds.
- **e2** (`site_energy_investment_priority_gap_corroboration`): Versioned policy, qualified baseline, comparable benefit/cost scope and scenario uncertainty support sensitivity.
- **e3** (`site_energy_investment_priority_gap_discriminator`): Exclude unsupported causal savings, noncomparable options and confidential financial inputs; no ranking authority.

Return each flag independently, with lineage and freshness. A qualified observation is not causal attribution; never infer collection or execution authorization. A missing or suppressed input is not a negative observation. Preserve explicit outcome and comparison uncertainty.
