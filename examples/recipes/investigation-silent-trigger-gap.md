# Synthetic recipe: Independent service impairment lacks an actionable alarm trigger

**Recipe:** `synthetic.investigation_silent_trigger_gap` (0.1.0). **Unit:** `invest.int.silent-trigger-gap` (0.19.0). **Catalog:** `synthetic.telecom.data-capabilities` (0.8.0).

Read-only OKF-style metadata for four independently qualified assertion requests. No connector invocation, data collection, investigation dispatch, policy approval or network change.

## Required scope

`case_token` (opaque_token), `scope_token` (opaque_token), `window_start` (timestamp), `window_end` (timestamp), `episode_token` (opaque_token), `as_of` (timestamp). Resolve actual scope, time, lineage, access and applicable policy independently in the harness.

## Logical dependencies

- `synthetic.investigation_trigger`: Trigger type and actual source/metric revision, event and ingestion times, qualified event scope and episode identity, deduplicated provenance and trigger outcome; no raw alerts.
- `synthetic.investigation_scope`: Actual affected population boundary, site/cell/service and dependency role, valid time and identity uncertainty; no personal records, inferred adjacency or causal edges.
- `synthetic.investigation_impact`: Scoped eligible exposure and outcome, coverage/availability and qualified uncertainty, protected-service class supplied externally; do not infer business value from alarms.
- `synthetic.investigation_evidence`: Metric/predicate and source versions, observation time, freshness, qualification, boundary, independent lineage, missing/false distinction, conflicts and censored outcomes; no raw tool payload.

## Independent assertions

- **symptom** (`investigation_review_gap_observed`): Qualified scoped discrepancy in investigation trigger, case identity, priority, evidence, stopping or reviewed feedback; not on its own a network fault, causal conclusion, business priority or authorization.
- **e1** (`investigation_silent_trigger_gap_observation`): Qualified service deviation persists across an eligible interval without a matching qualified alarm.
- **e2** (`investigation_silent_trigger_gap_corroboration`): Independent service observations and known alarm visibility confirm an unresolved trigger candidate.
- **e3** (`investigation_silent_trigger_gap_discriminator`): Exclude missing collectors, planned maintenance, shifted cohorts and model-only impairment.

Return each flag independently with provenance and freshness. Unknown stays unknown. No policy, execution permission, causal conclusion, knowledge promotion or auto-learning is implied.
