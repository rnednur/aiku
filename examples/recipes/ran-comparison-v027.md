# Temporal and investigation comparison recipe contracts

These v0.1.0 identifiers extend the [v0.26 comparison contracts](ran-comparison-v026.md). They are logical review-only contracts. Existing exact historical catalog and recipe pins remain unchanged.

| Recipe ID | Domain-specific evidence qualification |
|---|---|
| synthetic.ran_comparison_recipe.temporal | Qualify event versus arrival time, closed intervals and eligible exposure, observed and censored states, valid reference and seasonal strata. Verify actual change and comparator lineage, forecasts at their declared origin/horizon and matured outcome support; retain selection, lag, leakage and attribution uncertainty. |
| synthetic.ran_comparison_recipe.investigation | Establish exact approved case and episode, applicable candidate revisions, predicate tri-state, source route and actual readiness, distinct discriminating lineage, policy version and decision trace. Respect unknown approval, partial coverage, independent outcome maturity, quotas and review gates; no scheduling, promotion or execution. |

Interpret each exact predicate separately: emit 1 only when independently supported, 0 only with explicit qualified refutation, otherwise omit and retain missingness. The shared grain is a normalized analysis envelope, not raw case or trace data. A candidate set is not guaranteed exhaustive. Do not infer authorized source access, valid execution, an incident outcome, or confirmed causal attribution from these identifiers.
