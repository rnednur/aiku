# Temporal network intelligence (v0.16.0)

**80 draft AIKUs**, 244 normalized evidence/control flags, 31 public technical
or methodological references, and 80 synthetic positive fixtures. The
fourteenth public research pack brings the cumulative corpus to 830 draft
knowledge units. No field validation, proprietary mappings, live access,
detector, model, automatic decision or network change is implied.

| Investigation family | Drafts |
|---|---:|
| Temporal measurement integrity | 10 |
| Seasonality and demand dynamics | 10 |
| Chronic and silent degradation | 10 |
| Intermittency, flapping and recovery | 10 |
| Change attribution and counterfactual evaluation | 10 |
| Predictive degradation and forecast quality | 10 |
| Longitudinal customer/service experience | 10 |
| Business-aware impact and prioritization | 10 |

## Evidence and temporal contracts

- Distinguish event/collection/ingestion/effective timestamps, closed versus
  incomplete windows, clock quality, timezone/calendar, counter continuity,
  metric revision and eligible denominator. Unknown, censored and suppressed
  intervals are not zero. A new assertion's freshness does not establish
  underlying source quality; the draft one-hour flag age is not a standard
  monitoring interval.
- Separate observed service, alarm visibility and actual alarm state.
  Notification duplication is not recurrence; a clear does not establish
  recovery; incomplete visibility cannot establish absence.
- Compare explicit matched, versioned reference windows. Retain calendar,
  cohort mix, resource denominator, demand, uncertainty and baseline
  membership, including contamination by degraded periods. Use qualified
  external methods for trend, change point, seasonality and dependence.
- Require independently effective change rather than planned change, actual
  affected dependency and separate comparison cohort. Check pretrends,
  spillover, concurrent changes, regression to the mean and counterfactual
  assumptions. A before/after difference (even comparator-adjusted) is not
  automatically an attributable effect.
- Forecast artifacts retain origin, data available then, target interval,
  horizon, model, evaluation windows, benchmark, outcome maturity and
  uncertainty. Missing follow-up and intervening actions are not ordinary
  false positives/negatives. Future forecast risk is not observed failure.
- Use only approved aggregate eligible population, distinct exposure and
  duration, known failed/served/unknown and privacy suppression. Repeated
  events, time-at-risk and unique exposure are different estimands. Never
  infer churn, contract, willingness to pay, customer identity or monetary
  impact from network data alone.
- Technical severity, observed experience, modeled business risk, actual
  business outcomes and approved priority policy are separate. Business
  context must be independently provided by an authorized operator and
  versioned; no priority weights, financial estimates or action logic
  are assumed in a public draft.

Each unit requires a generic qualified symptom, case-specific observation,
independent corroboration and a discriminator, with exactly three alternative
in-pack hypotheses. All units specify shared LTE/NR coarse applicability;
verify actual release, architecture, authorized observation scope and
technology-specific semantics. The research profile's `public_standard`
provenance label also covers explicitly scoped public methodological
references (NIST, forecasting textbook, published research) for context,
not normative troubleshooting rules. The synthetic flags test retrieval and
gate semantics, not field accuracy or mathematical evidence derivation.

## Evidence-to-data recipes

Pin [catalog version 0.6.0](../../../examples/capabilities/telecom-v0.6.yaml)
to the six metadata-only plans:

- [Silent service degradation](../../../examples/recipes/temporal-silent-degradation.md)
- [Alarm flapping](../../../examples/recipes/temporal-alarm-flapping.md)
- [Change regression](../../../examples/recipes/temporal-change-regression.md)
- [Future service risk](../../../examples/recipes/temporal-service-forecast.md)
- [Chronic cohort degradation](../../../examples/recipes/temporal-cohort-degradation.md)
- [Uncertain business priority](../../../examples/recipes/temporal-priority-uncertainty.md)

See the [synthetic temporal investigation and impact walkthrough](../../../examples/temporal/decision-walkthrough.md)
for separation of current evidence, comparator-adjusted change, future
risk and bounded impact. The following command produces two unfilled
evidence requests, not actual connector queries or a runtime score.

```sh
aiku validate knowledge/packs/temporal-intelligence
aiku search knowledge/packs/temporal-intelligence --observation knowledge/packs/temporal-intelligence/example-observation.yaml --top-k 5
aiku assess knowledge/packs/temporal-intelligence --observation knowledge/packs/temporal-intelligence/example-observation.yaml --unit time.int.silent-service-degradation
aiku validate-capabilities --catalog examples/capabilities/telecom-v0.6.yaml
aiku evidence-plan knowledge/packs/temporal-intelligence --observation examples/evidence-bindings/temporal-change-regression-incomplete.yaml --unit time.int.change-regression --bindings examples/evidence-bindings/temporal-change-regression-catalog.yaml --capabilities examples/capabilities/telecom-v0.6.yaml
```

No time-series feature processing, statistical tests, counterfactual
estimation, forecasts, business impact or policy ranking computation
is implemented. Private harnesses must resolve and validate actual data.
