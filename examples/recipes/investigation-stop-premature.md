# Synthetic recipe: A candidate appears supported while competing evidence remains unresolved

**Recipe:** `synthetic.investigation_stop_premature` (0.1.0). **Unit:** `invest.int.stop-premature` (0.19.0). **Catalog:** `synthetic.telecom.data-capabilities` (0.8.0).

Read-only OKF-style metadata for four independently qualified assertion requests. No connector invocation, data collection, investigation dispatch, policy approval or network change.

## Required scope

`case_token` (opaque_token), `scope_token` (opaque_token), `window_start` (timestamp), `window_end` (timestamp), `episode_token` (opaque_token), `as_of` (timestamp), `candidate_set_token` (opaque_token), `policy_token` (opaque_token). Resolve actual scope, time, lineage, access and applicable policy independently in the harness.

## Logical dependencies

- `synthetic.investigation_case`: Case status, effective scope, approved exact episode correlation key, ownership/active status, timestamps, prior verdict and retry history; no automatic incident mutation.
- `synthetic.investigation_scope`: Actual affected population boundary, site/cell/service and dependency role, valid time and identity uncertainty; no personal records, inferred adjacency or causal edges.
- `synthetic.investigation_evidence`: Metric/predicate and source versions, observation time, freshness, qualification, boundary, independent lineage, missing/false distinction, conflicts and censored outcomes; no raw tool payload.
- `synthetic.investigation_candidates`: Exact pack/unit/evidence IDs and versions, applicability, required predicates, explicit competing refs, recipe/capability/catalog pins and unresolved mappings; no automatic retrieval or query.
- `synthetic.investigation_policy`: Policy revision, approved planning scope, protected constraints, explicit priority and deadlines, escalation/stop conditions and allowed read-only metadata; no operational authority.

## Independent assertions

- **symptom** (`investigation_review_gap_observed`): Qualified scoped discrepancy in investigation trigger, case identity, priority, evidence, stopping or reviewed feedback; not on its own a network fault, causal conclusion, business priority or authorization.
- **e1** (`investigation_stop_premature_observation`): One hypothesis is fully supported by supplied flags while other plausible candidates remain unresolved.
- **e2** (`investigation_stop_premature_corroboration`): Explicit candidate universe, competing refs, tri-state evidence and scope show incomplete discrimination.
- **e3** (`investigation_stop_premature_discriminator`): Exclude claim of proven root cause or closed-loop decision; request independent review.

Return each flag independently with provenance and freshness. Unknown stays unknown. No policy, execution permission, causal conclusion, knowledge promotion or auto-learning is implied.
