# Synthetic recipe: Ranking is unstable because impact or urgency is unknown

**Recipe:** `synthetic.investigation_priority_uncertainty` (0.1.0). **Unit:** `invest.int.priority-uncertainty` (0.19.0). **Catalog:** `synthetic.telecom.data-capabilities` (0.8.0).

Read-only OKF-style metadata for four independently qualified assertion requests. No connector invocation, data collection, investigation dispatch, policy approval or network change.

## Required scope

`case_token` (opaque_token), `scope_token` (opaque_token), `window_start` (timestamp), `window_end` (timestamp), `episode_token` (opaque_token), `as_of` (timestamp), `policy_token` (opaque_token). Resolve actual scope, time, lineage, access and applicable policy independently in the harness.

## Logical dependencies

- `synthetic.investigation_case`: Case status, effective scope, approved exact episode correlation key, ownership/active status, timestamps, prior verdict and retry history; no automatic incident mutation.
- `synthetic.investigation_impact`: Scoped eligible exposure and outcome, coverage/availability and qualified uncertainty, protected-service class supplied externally; do not infer business value from alarms.
- `synthetic.investigation_policy`: Policy revision, approved planning scope, protected constraints, explicit priority and deadlines, escalation/stop conditions and allowed read-only metadata; no operational authority.
- `synthetic.investigation_budget`: Snapshot identity, candidate ordering context, approved request quota, existing active reservations/attempts, retry not-before and review deadlines; no resource reservation.

## Independent assertions

- **symptom** (`investigation_review_gap_observed`): Qualified scoped discrepancy in investigation trigger, case identity, priority, evidence, stopping or reviewed feedback; not on its own a network fault, causal conclusion, business priority or authorization.
- **e1** (`investigation_priority_uncertainty_observation`): Queue order changes with approved plausible impact/urgency values or unknown criticality.
- **e2** (`investigation_priority_uncertainty_corroboration`): Qualified exposure, protected-service obligations and effective policy show unresolved ordering.
- **e3** (`investigation_priority_uncertainty_discriminator`): Exclude arbitrary imputation, alarm severity as customer impact and unauthorized business scoring.

Return each flag independently with provenance and freshness. Unknown stays unknown. No policy, execution permission, causal conclusion, knowledge promotion or auto-learning is implied.
