# Synthetic walkthrough: temporal diagnosis, change evaluation and business-aware priority

An illustrative integration pattern for an OKF-style evidence harness. All
values and identifiers below are invented (not production measurements,
customers, detector outputs or business outcomes). No query, scoring
implementation, statistical test, policy or network action is provided.

## 1. Diagnose the temporal pattern before attributing cause

Suppose an eligible service-success metric has consistently qualified
measurement semantics and sufficient coverage. A named opaque cell/cohort
supports a nominal weekday baseline; observed success is lower for several
matched periods. Alarm visibility must be established independently, as must
the actual service boundary and population. If alarm coverage is unknown,
the silent-degradation discriminator remains unknown even if service failure
is independently established. The [silent-degradation plan](../recipes/temporal-silent-degradation.md)
requests temporal series, collection metadata, baseline, exposure, PM,
availability, fault history, topology and change context.

An alarm that clears repeatedly is not proof of repeated service restoration.
The [flapping plan](../recipes/temporal-alarm-flapping.md) distinguishes stable
alarm identity, qualified state transitions, notification duplication,
missing collection and observed episode outcomes.

## 2. Compare actual change and matched control without asserting causation

For illustration only, assume 1,000 comparable eligible attempts in each
period and scope:

| Scope | Qualified successes before | Qualified successes after | Change |
|---|---:|---:|---:|
| Treated aggregate exposure | 960/1,000 (96%) | 910/1,000 (91%) | −5 percentage points |
| Proposed comparison aggregate | 970/1,000 (97%) | 950/1,000 (95%) | −2 percentage points |

The descriptive difference in changes is −3 percentage points. It is
**not established causal effect**. The actual effective change time and
treated scope must be independently established, with adequate pretrends,
compatible populations, contemporaneous alternative explanations, uncertainty
and a valid control not exposed to shared dependencies or spillover. This
example contains neither sufficient pretrend history nor causal validation.
If a comparison is contaminated, do not use the difference to assign cause
or recommend rollback. The [change-regression recipe](../recipes/temporal-change-regression.md)
requires explicit reference and observed windows, comparison cohort and
effective change token in addition to service and collection provenance.

## 3. Distinguish forecast warning from observed event

A forecast artifact issued at time T must retain its target interval,
version, feature availability at T, horizon, calibrated risk, evaluation
method and actual outcome maturity. An intervention during its target
period may alter the outcome; an unresolved horizon is neither a false
positive nor a successful prediction. A prediction alone cannot establish
service failure or authorize action. The [forecast plan](../recipes/temporal-service-forecast.md)
requests those independent contracts rather than running prediction.

## 4. Compare uncertainty before priority

Assume two aggregate incident scopes each have 100 eligible distinct
exposure units already deduplicated at the same approved observation grain.
The categories below are exhaustive and mutually exclusive, with
independently supported affected and served classification.

| Scope | Confirmed affected | Confirmed served | Unresolved | Possible affected fraction |
|---|---:|---:|---:|---:|
| A | 20 | 50 | 30 | 20–50% |
| B | 32 | 65 | 3 | 32–35% |

Lower bound is confirmed affected / eligible; upper bound additionally treats
every unresolved exposure as potentially affected. These are hypothetical
partial-identification ranges, not confidence intervals, forecasts, customer
counts or causal estimates. If any denominator, classification or deduplication
assumption is unresolved, such a range is not justified. A and B overlap, so
there is no ordering that is guaranteed by this exposure information alone.
Neither raw alarm count nor the confirmed fraction alone resolves ordering.

Keep technical severity, eligible exposure, measured experience, protected
service commitments and approved business policy separate. The
[priority-uncertainty recipe](../recipes/temporal-priority-uncertainty.md)
requests an independently versioned abstract policy context and compatible
impact bounds; it provides no numerical weights or priority decision.
No individual contract, customer value, churn attribution or monetary amount
is inferred. Private policy owners may supply justified constraints or request
more evidence. Omit unresolved assertions, preserve refutation and never
turn missing data into an observed zero.

## 5. Link the outcome back to the evidence and decision

The private harness can retain the pack/unit and catalog/capability versions,
evidence provenance, scoped time/metric/cohort/actual cell and model or
change/policy versions, independent review and later outcome lineage. Keep
unexecuted recommendation, executed action, matured observed outcome and
estimated attributable effect distinct. AIKU's draft profile remains
read-only; the plan does not authorize collection or execution.
