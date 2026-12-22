# Synthetic recipe: Qualified sources appear to disagree about a hypothesis

**Recipe:** `synthetic.investigation_contradictory_evidence` (0.1.0). **Unit:** `invest.int.contradictory-evidence` (0.19.0). **Catalog:** `synthetic.telecom.data-capabilities` (0.8.0).

Read-only OKF-style metadata for four independently qualified assertion requests. No connector invocation, data collection, investigation dispatch, policy approval or network change.

## Required scope

`case_token` (opaque_token), `scope_token` (opaque_token), `window_start` (timestamp), `window_end` (timestamp), `episode_token` (opaque_token), `as_of` (timestamp), `candidate_set_token` (opaque_token). Resolve actual scope, time, lineage, access and applicable policy independently in the harness.

## Logical dependencies

- `synthetic.investigation_case`: Case status, effective scope, approved exact episode correlation key, ownership/active status, timestamps, prior verdict and retry history; no automatic incident mutation.
- `synthetic.investigation_scope`: Actual affected population boundary, site/cell/service and dependency role, valid time and identity uncertainty; no personal records, inferred adjacency or causal edges.
- `synthetic.investigation_evidence`: Metric/predicate and source versions, observation time, freshness, qualification, boundary, independent lineage, missing/false distinction, conflicts and censored outcomes; no raw tool payload.
- `synthetic.investigation_candidates`: Exact pack/unit/evidence IDs and versions, applicability, required predicates, explicit competing refs, recipe/capability/catalog pins and unresolved mappings; no automatic retrieval or query.

## Independent assertions

- **symptom** (`investigation_review_gap_observed`): Qualified scoped discrepancy in investigation trigger, case identity, priority, evidence, stopping or reviewed feedback; not on its own a network fault, causal conclusion, business priority or authorization.
- **e1** (`investigation_contradictory_evidence_observation`): Separate qualified observations yield incompatible outcome assertions on a purportedly matching scope.
- **e2** (`investigation_contradictory_evidence_corroboration`): Lineage, units, event times, boundary and independently measured effects support conflict or explain mismatch.
- **e3** (`investigation_contradictory_evidence_discriminator`): Exclude repeated views of the same data, stale values, different windows and forced binary resolution.

Return each flag independently with provenance and freshness. Unknown stays unknown. No policy, execution permission, causal conclusion, knowledge promotion or auto-learning is implied.
