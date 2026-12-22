# Synthetic recipe: Multiple alerts point to an already open qualified investigation

**Recipe:** `synthetic.investigation_duplicate_investigation` (0.1.0). **Unit:** `invest.int.duplicate-investigation` (0.19.0). **Catalog:** `synthetic.telecom.data-capabilities` (0.8.0).

Read-only OKF-style metadata for four independently qualified assertion requests. No connector invocation, data collection, investigation dispatch, policy approval or network change.

## Required scope

`case_token` (opaque_token), `scope_token` (opaque_token), `window_start` (timestamp), `window_end` (timestamp), `episode_token` (opaque_token), `as_of` (timestamp). Resolve actual scope, time, lineage, access and applicable policy independently in the harness.

## Logical dependencies

- `synthetic.investigation_trigger`: Trigger type and actual source/metric revision, event and ingestion times, qualified event scope and episode identity, deduplicated provenance and trigger outcome; no raw alerts.
- `synthetic.investigation_case`: Case status, effective scope, approved exact episode correlation key, ownership/active status, timestamps, prior verdict and retry history; no automatic incident mutation.
- `synthetic.investigation_scope`: Actual affected population boundary, site/cell/service and dependency role, valid time and identity uncertainty; no personal records, inferred adjacency or causal edges.
- `synthetic.investigation_impact`: Scoped eligible exposure and outcome, coverage/availability and qualified uncertainty, protected-service class supplied externally; do not infer business value from alarms.

## Independent assertions

- **symptom** (`investigation_review_gap_observed`): Qualified scoped discrepancy in investigation trigger, case identity, priority, evidence, stopping or reviewed feedback; not on its own a network fault, causal conclusion, business priority or authorization.
- **e1** (`investigation_duplicate_investigation_observation`): A new trigger shares an approved correlation key and effective scope/window with a documented open case.
- **e2** (`investigation_duplicate_investigation_corroboration`): Independent event lineage and current case status confirm overlapping question and comparable scope.
- **e3** (`investigation_duplicate_investigation_discriminator`): Exclude new affected entities, new failure domain, changed severity, closed incidents and false correlation.

Return each flag independently with provenance and freshness. Unknown stays unknown. No policy, execution permission, causal conclusion, knowledge promotion or auto-learning is implied.
