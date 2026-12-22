# Synthetic recipe: Requested investigation scope exceeds an approved effort budget

**Recipe:** `synthetic.investigation_budget_exhaustion` (0.1.0). **Unit:** `invest.int.budget-exhaustion` (0.19.0). **Catalog:** `synthetic.telecom.data-capabilities` (0.8.0).

Read-only OKF-style metadata for four independently qualified assertion requests. No connector invocation, data collection, investigation dispatch, policy approval or network change.

## Required scope

`case_token` (opaque_token), `scope_token` (opaque_token), `window_start` (timestamp), `window_end` (timestamp), `episode_token` (opaque_token), `as_of` (timestamp), `policy_token` (opaque_token), `candidate_set_token` (opaque_token). Resolve actual scope, time, lineage, access and applicable policy independently in the harness.

## Logical dependencies

- `synthetic.investigation_case`: Case status, effective scope, approved exact episode correlation key, ownership/active status, timestamps, prior verdict and retry history; no automatic incident mutation.
- `synthetic.investigation_policy`: Policy revision, approved planning scope, protected constraints, explicit priority and deadlines, escalation/stop conditions and allowed read-only metadata; no operational authority.
- `synthetic.investigation_budget`: Snapshot identity, candidate ordering context, approved request quota, existing active reservations/attempts, retry not-before and review deadlines; no resource reservation.
- `synthetic.investigation_candidates`: Exact pack/unit/evidence IDs and versions, applicability, required predicates, explicit competing refs, recipe/capability/catalog pins and unresolved mappings; no automatic retrieval or query.

## Independent assertions

- **symptom** (`investigation_review_gap_observed`): Qualified scoped discrepancy in investigation trigger, case identity, priority, evidence, stopping or reviewed feedback; not on its own a network fault, causal conclusion, business priority or authorization.
- **e1** (`investigation_budget_exhaustion_observation`): Sum of planned evidence requests exceeds the planner's allowed review quota.
- **e2** (`investigation_budget_exhaustion_corroboration`): Explicit external budget version, route scope and planned request counts confirm constraint.
- **e3** (`investigation_budget_exhaustion_discriminator`): Exclude claiming estimated query cost or resource reservations from counts alone; don't schedule unauthorized calls.

Return each flag independently with provenance and freshness. Unknown stays unknown. No policy, execution permission, causal conclusion, knowledge promotion or auto-learning is implied.
