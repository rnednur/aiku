# Synthetic recipe: Traffic is uneven across eligible sector and band pools

**Recipe:** `synthetic.site_energy_sector_band_imbalance` (0.1.0). **Unit:** `site.en.sector-band-imbalance` (0.18.0). **Catalog:** `synthetic.telecom.data-capabilities` (0.7.0).

Read-only metadata for an OKF harness. Four bound predicates, not data-source access, measured results, or a validated classifier.

## Required scope

`boundary_token` (opaque_token), `window_start` (timestamp), `window_end` (timestamp), `service_scope_token` (opaque_token), `cluster_scope_token` (opaque_token), `baseline_token` (opaque_token), `baseline_start` (timestamp), `baseline_end` (timestamp). Resolve effective boundary, membership and time independently; validate time order, coverage, allocation, eligibility and access in the harness. Unknown stays unknown.

## Logical dependencies

- `synthetic.site_energy_assets`: Parent/child meter and equipment roles, effective validity, included/excluded loads, AC/DC, storage flow, allocation method and uncertainty. Nonoverlapping accounting boundary is externally qualified.
- `synthetic.site_energy_load`: Actual eligible resource-time, occupied/configured versus available, directional offered/served/blocked demand, peak strata, radio/load/quality context; no inferred idle users.
- `synthetic.site_energy_service`: Eligible served/blocked/unknown demand, coverage alternatives, availability, access/retainability/throughput/QoS strata, visibility and unknowns; no individual history or policy inference.
- `synthetic.site_energy_relationships`: Actual cluster members, serving/neighbor directed relationships, independent overlap evidence, shared power/transport dependencies and validity; no adjacency inferred from distance alone.
- `synthetic.site_energy_comparison`: Matched membership, scope, windows, workload, ambient and equipment strata, comparator contamination, known uncertainty, completeness and method/version. No causal claim.

## Independent assertions

- **symptom** (`site_energy_anomaly_observed`): Qualified site/equipment or cluster energy, delivered service, asset/resource state, coverage or investment scenario discrepancy; not alone evidence of a fault, a saving, an attributable effect or a decision.
- **e1** (`site_energy_sector_band_imbalance_observation`): A loaded pool coexists with measured headroom in another pool within a qualified shared service region.
- **e2** (`site_energy_sector_band_imbalance_corroboration`): Actual overlap, device compatibility, mobility and effective neighbor relationships corroborate feasible demand redistribution context.
- **e3** (`site_energy_sector_band_imbalance_discriminator`): Exclude inaccessible spectrum, asymmetric RF, QoS obligations and nonoverlapping footprints; no steering action.

Return each flag independently, with lineage and freshness. A qualified observation is not causal attribution; never infer collection or execution authorization. A missing or suppressed input is not a negative observation. Preserve explicit outcome and comparison uncertainty.
