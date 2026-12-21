# Synthetic digital-twin walkthrough: from footprint to qualified exposure

A proposed OKF integration pattern for `geo.int.outage-exposure`. All
counts below are invented demonstration values, not customers, measurements,
computed outputs, a field estimator, or production policy.

## 1. Establish the investigation grain

An authorized private harness would resolve an opaque zone token, effective
grid version/resolution and geometry, aggregate cohort token and eligible
time window/direction. H3 is one possible spatial index and GeoParquet a
possible storage format; neither is a required runtime dependency. Actual
geometry intersection and qualified sample assignment are distinct from
logical H3 rollup. Density uses actual area; service rate uses the applicable
eligible exposure denominator. Retain geometry version, sample uncertainty,
unknown and privacy-suppressed categories.

## 2. Join independent boundaries

A predicted footprint/model target is not the actual serving cell. Bind
observed aggregate service to actual effective serving cell and path, identify
the outage dependency and interval, and independently examine alternate
eligible serving outcomes. Never treat a nearby cell's predicted footprint as
proof of service. Deduplicate at the approved exposure unit over the full
window before comparing aggregate counts; raw per-zone sums may count the same
eligible exposure more than once. No member identities leave the private
authorized aggregation boundary.

## 3. Preserve unresolved impact explicitly

Assume 100 illustrative eligible **distinct exposure units** already
deduplicated for the same approved window, with mutually exclusive outcomes:

| Outcome | Hypothetical count |
|---|---:|
| Confirmed failed with independently supported outage contribution | 30 |
| Confirmed qualified served, including observed alternative service | 45 |
| Unresolved service or dependency outcome | 25 |
| Total eligible distinct exposure units | 100 |

In this constructed example the confirmed affected fraction is 30/100.
If every unresolved unit ultimately qualified as affected, the fraction
would be 55/100; otherwise it would be lower. Thus 30–55% is an illustrative
partial-identification range **for this eligible population under the stated
classification assumptions**, not a confidence interval, a forecast, a
causal outage estimate for all people, or an actual customer count. It must
not be produced when the denominator is itself unresolved, the categories
overlap, the cohort is suppressed, or outage attribution is unsupported.
Do not discard the unknown group or claim it is served or failed.

## 4. Return AIKU evidence rather than a change

The pinned [outage recipe](../recipes/geo-outage.md) requests independent
corroboration and a discriminator for alternate service, pre-existing
failures, and incomplete mappings. Flag 1 requires supported matched evidence,
flag 0 explicit refutation, and omission unresolved evidence. The CLI plans
logical dependencies only; private adapters must implement access controls,
joins, geometry, aggregation, uncertainty, and evidence validation. The
draft pack cannot authorize changes.
