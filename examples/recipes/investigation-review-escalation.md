# Synthetic recipe: Ambiguity or protected impact requires human review

**Recipe:** `synthetic.investigation_review_escalation` (0.1.0). **Unit:** `invest.int.review-escalation` (0.19.0). **Catalog:** `synthetic.telecom.data-capabilities` (0.8.0).

Read-only OKF-style metadata for four independently qualified assertion requests. No connector invocation, data collection, investigation dispatch, policy approval or network change.

## Required scope

`case_token` (opaque_token), `scope_token` (opaque_token), `window_start` (timestamp), `window_end` (timestamp), `episode_token` (opaque_token), `as_of` (timestamp), `policy_token` (opaque_token), `candidate_set_token` (opaque_token). Resolve actual scope, time, lineage, access and applicable policy independently in the harness.

## Logical dependencies

- `synthetic.investigation_case`: Case status, effective scope, approved exact episode correlation key, ownership/active status, timestamps, prior verdict and retry history; no automatic incident mutation.
- `synthetic.investigation_scope`: Actual affected population boundary, site/cell/service and dependency role, valid time and identity uncertainty; no personal records, inferred adjacency or causal edges.
- `synthetic.investigation_impact`: Scoped eligible exposure and outcome, coverage/availability and qualified uncertainty, protected-service class supplied externally; do not infer business value from alarms.
- `synthetic.investigation_policy`: Policy revision, approved planning scope, protected constraints, explicit priority and deadlines, escalation/stop conditions and allowed read-only metadata; no operational authority.
- `synthetic.investigation_evidence`: Metric/predicate and source versions, observation time, freshness, qualification, boundary, independent lineage, missing/false distinction, conflicts and censored outcomes; no raw tool payload.
- `synthetic.investigation_candidates`: Exact pack/unit/evidence IDs and versions, applicability, required predicates, explicit competing refs, recipe/capability/catalog pins and unresolved mappings; no automatic retrieval or query.

## Independent assertions

- **symptom** (`investigation_review_gap_observed`): Qualified scoped discrepancy in investigation trigger, case identity, priority, evidence, stopping or reviewed feedback; not on its own a network fault, causal conclusion, business priority or authorization.
- **e1** (`investigation_review_escalation_observation`): An approved escalation condition is satisfied or required policy/criticality is unknown.
- **e2** (`investigation_review_escalation_corroboration`): Traceable policy version and reasoned evidence state identify why autonomous planning stops.
- **e3** (`investigation_review_escalation_discriminator`): Exclude unauthorized override and assumption that escalation grants collection or execution authorization.

Return each flag independently with provenance and freshness. Unknown stays unknown. No policy, execution permission, causal conclusion, knowledge promotion or auto-learning is implied.
