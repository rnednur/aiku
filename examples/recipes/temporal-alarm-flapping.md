# Synthetic recipe: Same qualified alarm repeatedly transitions between active and cleared

**Recipe:** `synthetic.temporal_flapping` (0.1.0). **AIKU:** `time.int.alarm-flapping` (0.16.0). **Catalog:** `synthetic.telecom.data-capabilities` (0.6.0).

Inert OKF-style metadata, not an executable query, time-series model, classifier, monetary estimate or production decision.

## Required scope

Required opaque tokens and typed time/direction: `cell_token`, `cohort_token`, `metric_token`, `window_start`, `window_end`, `direction`, `episode_scope_token`.

Separate valid state transitions from repeated notifications, missing collector visibility and actual service interruption or restoration.

A private harness must independently resolve effective-time actual cell/cohort/metric relationships, approved access and privacy policy, UTC/event time, qualified reference membership and observation completeness. A current authorization flag does not prove historical data freshness, comparable horizons, or causal identification. No subscriber identifiers, private contracts or monetary values. Missing mappings remain unknown.

## Reusable logical dependencies

- `synthetic.temporal_series`: Read existing qualified network/service metric intervals; no trend computation. Metric version, unit, event and ingestion interval, numerator, eligible denominator, distribution boundary, demand, known/unknown outcome and actual observation coverage.

- `synthetic.temporal_quality`: Read source completeness and effective measurement semantics over the scoped interval. Expected cadence, watermark/completeness, reset and entity discontinuity, time uncertainty, suppression, timezone/calendar, source and metric revision. Unobserved is not observed zero.

- `synthetic.temporal_episodes`: Read authorized episode/notification lineage for a stable alarm or service episode scope. Alarm identity and lifecycle transitions, deduplication semantics, known active/cleared/unknown states, actual service episode bounds, overlap, observation coverage and independent recovery evidence. No raw notification content.

- `synthetic.availability`: Read qualified availability independently of traffic absence. Verified state, eligible availability duration and missing intervals.

- `synthetic.fault_episodes`: Read normalized alarm episodes, not duplicated notifications. Pseudonymous event identity, lifecycle and severity category, time and collector completeness.

- `synthetic.network_topology`: Read effective-time cell/node relationships without inferring physical path. Typed source/target roles, relation validity and independently verified dependency; unresolved identities explicit.

- `synthetic.cell_pm`: Read scoped cell and carrier PM with semantic revision and known collection coverage. Metric identity, numerator, denominator, unit, eligible exposure, interval, coverage.

## Assertions

- e2 `synthetic.corroborate_temporal_flapping`: Independent alarm lifecycle and collection provenance confirms distinct transitions.

- e3 `synthetic.discriminate_temporal_flapping`: Exclude duplicated notifications, object reassignment and unknown state coverage; service effect independently assessed.

Return 1 only with independently supported, matched evidence; 0 only for explicit refutation; omit unknown, censored, suppressed, stale or inapplicable assertions. A successful fixture does not validate a field hypothesis. No live data collection or execution is authorized.
