# Synthetic recipe: Incident ordering is unstable under plausible impact uncertainty

**Recipe:** `synthetic.temporal_priority` (0.1.0). **AIKU:** `time.int.priority-uncertainty-gap` (0.16.0). **Catalog:** `synthetic.telecom.data-capabilities` (0.6.0).

Inert OKF-style metadata, not an executable query, time-series model, classifier, monetary estimate or production decision.

## Required scope

Required opaque tokens and typed time/direction: `cell_token`, `cohort_token`, `metric_token`, `window_start`, `window_end`, `direction`, `baseline_token`, `baseline_start`, `baseline_end`, `policy_token`.

Compare compatible bounded impact scenarios and versioned approved policy, protected outcomes and uncertain exposure. No inferred customer criticality or value, monetary calculation or automatic ranking/action.

A private harness must independently resolve effective-time actual cell/cohort/metric relationships, approved access and privacy policy, UTC/event time, qualified reference membership and observation completeness. A current authorization flag does not prove historical data freshness, comparable horizons, or causal identification. No subscriber identifiers, private contracts or monetary values. Missing mappings remain unknown.

## Reusable logical dependencies

- `synthetic.temporal_series`: Read existing qualified network/service metric intervals; no trend computation. Metric version, unit, event and ingestion interval, numerator, eligible denominator, distribution boundary, demand, known/unknown outcome and actual observation coverage.

- `synthetic.temporal_quality`: Read source completeness and effective measurement semantics over the scoped interval. Expected cadence, watermark/completeness, reset and entity discontinuity, time uncertainty, suppression, timezone/calendar, source and metric revision. Unobserved is not observed zero.

- `synthetic.temporal_baseline`: Read qualified versioned baseline and comparison artifacts, not compute a statistical reference. Baseline membership and version, eligible reference strata, calendar/event context, comparator eligibility, method and support, uncertainty, drift/contamination and held-out periods; observation window and reference interval are distinct.

- `synthetic.temporal_cohort_burden`: Read qualified privacy-approved longitudinal aggregate service exposure and burden. Eligible distinct exposure/unit and duration, known failed/served/unknown/suppressed categories, actual cell and service boundary, deduplication and overlap, stable aggregate eligibility and within-stratum observations; no member identifiers or individual histories.

- `synthetic.temporal_business_context`: Read authorized abstract policy, outcome/priority and scenario metadata; no private contracts or monetary amounts. Policy version/scope, abstract eligible commitment/criticality class, protected outcome context, operator-provided estimand and bounded impact/scenario metadata, decision and follow-up lineage, uncertainty and unknown policy. No scoring or policy execution.

- `synthetic.network_topology`: Read effective-time cell/node relationships without inferring physical path. Typed source/target roles, relation validity and independently verified dependency; unresolved identities explicit.

- `synthetic.availability`: Read qualified availability independently of traffic absence. Verified state, eligible availability duration and missing intervals.

- `synthetic.fault_episodes`: Read normalized alarm episodes, not duplicated notifications. Pseudonymous event identity, lifecycle and severity category, time and collector completeness.

- `synthetic.cell_pm`: Read scoped cell and carrier PM with semantic revision and known collection coverage. Metric identity, numerator, denominator, unit, eligible exposure, interval, coverage.

- `synthetic.baseline_cohorts`: Read versioned matched historical cohort summaries. Metric semantics, cohort definition, eligible denominator, common support, missingness and uncertainty.

## Assertions

- e2 `synthetic.corroborate_temporal_priority`: Independent evidence and bounds audit corroborates instability.

- e3 `synthetic.discriminate_temporal_priority`: Exclude invalid comparison, double-counting and unsupported point values; no forced ranking.

Return 1 only with independently supported, matched evidence; 0 only for explicit refutation; omit unknown, censored, suppressed, stale or inapplicable assertions. A successful fixture does not validate a field hypothesis. No live data collection or execution is authorized.
