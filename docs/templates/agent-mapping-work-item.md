# AIKU private integration work item (blank template)

Copy this template to an **approved private workspace outside the public
repository**. Do not fill it with internal data here. This is a work tracker,
not an AIKU schema, a policy token, a source of authorization or a substitute
for the intake/discovery/review artifacts. See the
[agent integration runbook](../agent-vendor-data-integration.md).

## Scope and assumptions

- Work item / owner / date / authorized private workspace:
- Public upstream commit and package version:
- Private operator bundle ID/version:
- Vendor / product / technology / exact software / hardware / feature:
- Target use case and competing hypotheses:
- Permitted resource, time, purpose, sensitivity and access constraints:
- Known missing documents, metadata or tools:
- Scope of this batch, exclusions and justified not-applicable routes:

## Exact route inventory

One row per applicable required predicate, not per KPI. Preserve historical
catalog and definition pins. Keep unavailable evidence and unknown applicability
visible. Pin hashes/versions using the existing validators; list the artifact
location privately.

| Pack ID/version | Unit ID/revision | Evidence ID and required? | Binding + catalog/capability/recipe/source pins | Definition ID/version/digest + calculator ID/version | Route/predicate/capability digests | Typed scope and expected output |
|---|---|---|---|---|---|---|
| | | | | | | |

## Vendor semantic mapping

One row per exact required source-role/native-field combination. Distinguish
documented meanings from proposed interpretations; link to intake candidate
ID and approved document revision/locator. If a source needs no vendor mapping,
record the reason and independently documented operator semantics.

| Source ID/rev + required semantic role | Document ID/rev/digest + locator | Native ID / release / definition | Object, direction, unit, time, aggregation, reset, denominator, eligibility | Candidate ID / status / blocker | Independent SME receipt |
|---|---|---|---|---|---|
| | | | | | |

## Parameter/intervention review (if declared by the unit)

- Canonical parameter/intervention ID, native identifier and managed object:
- Exact release, feature prerequisites/dependencies, value contract, conversion:
- Configured/effective CM readback mapping, scope and validity interval:
- Independent evidence, contraindications, impact/uncertainty, risk and rollback
  criteria; SME and policy owner review:
- Unresolved safety/semantics blockers (no changes or executable commands):

## Physical source and transform ledger

One row per required normalized field/role. For derived values, identify all
input rows and the reviewed transform. Use the exact discovery artifact and
candidate IDs; metadata evidence does not prove observed data quality.

| Logical source/rev + role | Inventory/table/column rev + candidate pin | Native mapping or owner attestation | Types, units, grain, time basis, nullability, uniqueness | Conversion, filters, keys/cardinality, effective time, numerator/denominator, reset/dedup | Data-quality checks / unknown reason | Data-owner review receipt |
|---|---|---|---|---|---|---|
| | | | | | | |

## Private capability and recipe design

- Existing capability ID/version or new proposed contract:
- Typed scope/input/output schema and applicability:
- Approved connector identity, query template/version, parameter allowlist,
  access/purpose/scope receipt and budget limits (never credentials):
- Source/profile/native mapping pins, transform version, criteria/reference:
- Join/reconciliation, freshness, coverage, denominator and independence checks:
- Markdown OKF recipe ID/version, dependencies, output states and blocker reasons:
- Trace lineage, reproducibility and redaction strategy:
- Approval/revocation owner; prior compatible bundle for rollback:

## Validation and release

| Scenario | Expected state/qualification | Mock/fixture or separately authorized data | Actual outcome + trace/receipt reference | Pass/fail/blocked | Reviewer |
|---|---|---|---|---|---|
| Positive / refuted / unknown | | | | | |
| Missing, stale, reset, zero denominator, duplicate/fanout | | | | | |
| Wrong scope/release/direction; incompatible baseline or schema drift | | | | | |
| Denied/unapproved access or budget | No collection or execution | | | | |
| Independent held-out real incident / negative control | | | | | |

## Route readiness and coverage

Use the work-tracker axes defined in the runbook; do not invent AIKU schema
enums. A structural candidate is not a reviewed mapping, and a read-only
approval must come from the external harness.

| Unit/revision/evidence + context | Vendor state | Metadata state | Adapter state | Predicate state | Deployment state | Blocker / next action / owner |
|---|---|---|---|---|---|---|
| | | | | | | |

- Public baseline: 3,671 required routes / 914 hypotheses (v0.124.0).
- Selected applicable required routes / hypotheses / unique source contracts:
- Unselected, inapplicable with reason, applicability unknown:
- Reviewed native and physical mappings; routes with all required sources mapped:
- Mock-tested, authorized-data-tested, field-validated routes (separate counts):
- Fully mapped / fully field-validated hypotheses (all applicable required routes):
- Open blockers by affected exact routes, priority, owner and next action:
- Tests run / pending; risk, approvals or rollback decisions:

For a public PR or status update, provide only approved redacted metrics and
generic tests/changes. Never attach this completed record, proprietary queries,
metadata, documents, private review receipts or trace details to public AIKU.
