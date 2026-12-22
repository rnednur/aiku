# Synthetic recipe: Missing investigation trajectory prevents reproducibility

**Recipe:** `synthetic.investigation_feedback_trace_gap` (0.1.0). **Unit:** `invest.int.feedback-trace-gap` (0.19.0). **Catalog:** `synthetic.telecom.data-capabilities` (0.8.0).

Read-only OKF-style metadata for four independently qualified assertion requests. No connector invocation, data collection, investigation dispatch, policy approval or network change.

## Required scope

`case_token` (opaque_token), `scope_token` (opaque_token), `window_start` (timestamp), `window_end` (timestamp), `episode_token` (opaque_token), `as_of` (timestamp), `policy_token` (opaque_token), `candidate_set_token` (opaque_token), `outcome_start` (timestamp), `outcome_end` (timestamp), `trace_token` (opaque_token). Resolve actual scope, time, lineage, access and applicable policy independently in the harness.

## Logical dependencies

- `synthetic.investigation_case`: Case status, effective scope, approved exact episode correlation key, ownership/active status, timestamps, prior verdict and retry history; no automatic incident mutation.
- `synthetic.investigation_policy`: Policy revision, approved planning scope, protected constraints, explicit priority and deadlines, escalation/stop conditions and allowed read-only metadata; no operational authority.
- `synthetic.investigation_evidence`: Metric/predicate and source versions, observation time, freshness, qualification, boundary, independent lineage, missing/false distinction, conflicts and censored outcomes; no raw tool payload.
- `synthetic.investigation_candidates`: Exact pack/unit/evidence IDs and versions, applicability, required predicates, explicit competing refs, recipe/capability/catalog pins and unresolved mappings; no automatic retrieval or query.
- `synthetic.investigation_outcome`: Review label and provenance separate from independently qualified matured service outcome, comparator, intervention history, missing outcome and external disposition; no self-grading.
- `synthetic.investigation_trace`: Snapshot/case, candidate versions, decisions, evidence request identities, result states, failures, timing, version and policy, reviewer/artifact refs; no payloads or executable tools.

## Independent assertions

- **symptom** (`investigation_review_gap_observed`): Qualified scoped discrepancy in investigation trigger, case identity, priority, evidence, stopping or reviewed feedback; not on its own a network fault, causal conclusion, business priority or authorization.
- **e1** (`investigation_feedback_trace_gap_observation`): A reviewed case has incomplete trace lineage for a material decision.
- **e2** (`investigation_feedback_trace_gap_corroboration`): Independent log inventory and versioned artifacts identify missing steps or observations.
- **e3** (`investigation_feedback_trace_gap_discriminator`): Exclude reconstruction from guesswork, private payload logging and assuming a failed request produced a result.

Return each flag independently with provenance and freshness. Unknown stays unknown. No policy, execution permission, causal conclusion, knowledge promotion or auto-learning is implied.
