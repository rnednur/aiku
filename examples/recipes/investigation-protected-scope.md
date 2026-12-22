# Synthetic recipe: Investigation planning requires explicit scope and protected-service clearance

**Recipe:** `synthetic.investigation_protected_scope` (0.1.0). **Unit:** `invest.int.protected-scope` (0.19.0). **Catalog:** `synthetic.telecom.data-capabilities` (0.8.0).

Read-only OKF-style metadata for four independently qualified assertion requests. No connector invocation, data collection, investigation dispatch, policy approval or network change.

## Required scope

`case_token` (opaque_token), `scope_token` (opaque_token), `window_start` (timestamp), `window_end` (timestamp), `episode_token` (opaque_token), `as_of` (timestamp), `policy_token` (opaque_token). Resolve actual scope, time, lineage, access and applicable policy independently in the harness.

## Logical dependencies

- `synthetic.investigation_case`: Case status, effective scope, approved exact episode correlation key, ownership/active status, timestamps, prior verdict and retry history; no automatic incident mutation.
- `synthetic.investigation_scope`: Actual affected population boundary, site/cell/service and dependency role, valid time and identity uncertainty; no personal records, inferred adjacency or causal edges.
- `synthetic.investigation_impact`: Scoped eligible exposure and outcome, coverage/availability and qualified uncertainty, protected-service class supplied externally; do not infer business value from alarms.
- `synthetic.investigation_policy`: Policy revision, approved planning scope, protected constraints, explicit priority and deadlines, escalation/stop conditions and allowed read-only metadata; no operational authority.

## Independent assertions

- **symptom** (`investigation_review_gap_observed`): Qualified scoped discrepancy in investigation trigger, case identity, priority, evidence, stopping or reviewed feedback; not on its own a network fault, causal conclusion, business priority or authorization.
- **e1** (`investigation_protected_scope_observation`): Requested investigation overlaps an unresolved or restricted service/scope policy.
- **e2** (`investigation_protected_scope_corroboration`): Effective approved policy, scope and independently provided authorization status confirm review need.
- **e3** (`investigation_protected_scope_discriminator`): Exclude treating unknown approval as permission, using old tokens, or inferring execution rights from knowledge.

Return each flag independently with provenance and freshness. Unknown stays unknown. No policy, execution permission, causal conclusion, knowledge promotion or auto-learning is implied.
