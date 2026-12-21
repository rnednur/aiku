# AIKU evidence acquisition through operator recipes (experimental v0.1 overlay)

A portable engineering rule should define **what evidence would discriminate a
hypothesis**, not where a particular operator stores it or how to execute a query.
Data acquisition belongs to the operator-side recipe and capability registry.
This lets several vendors or operators reuse an AIKU with different counter,
trace, inventory and topology systems. Keep vendor-specific mechanisms, counter
mappings and authorized source locations in restricted overlays; do not add them
to a public research pack.

```mermaid
flowchart LR
  K[AIKU pack: hypothesis and required evidence] --> P[Evidence planner]
  O[Trusted scoped observations] --> P
  B[Versioned operator recipe bindings] --> P
  P --> H[OKF harness: policy and capability resolution]
  H --> C[Authorized read-only connectors]
  C --> D[Source records and derivation]
  D --> O
  O --> A[AIKU reassessment]
  A --> R[Reviewed decision and trace]
```

## Responsibilities

| Layer | Contains | Does not contain |
|---|---|---|
| Public AIKU | Stable unit ID/revision, mechanism, alternative explanations, evidence definitions/predicates | Source tables, credentials, agent prompts, actual vendor config |
| Restricted vendor/operator overlays | Vendor/software mapping, canonical counter IDs and units, internal evidence-to-recipe bindings, versions and feature applicability | Authority to execute changes |
| OKF recipe | Ordered investigation, required scope, data semantics, permitted capability IDs, derivation and missing-data behavior | Unreviewed assumptions that missing data is zero |
| Data capability | Authorized source read, typed input/result, source/schema version and policy-constrained queries | Uncontrolled SQL or API access |
| Harness | Identity, scope authorization, budget, bounded steps, provenance and trajectory, uncertainty, human or policy review | Further access inferred from a valid AIKU binding |

For scale, group common data capabilities (e.g., cell KPI time series, actual
serving configuration, per-procedure state, UE cohort distribution, topology),
then let recipes compose them. A many-to-many mapping is better than one query
per AIKU. Distinguish raw measurements, derived metrics and composite assertions;
cache by source snapshot, semantic revision, scope and validity interval, not by
metric name alone. A single shared dataset is not multiple independent sources.

## Implemented MVP: inert evidence planning

The [experimental overlay schema](../src/aiku/schemas/evidence-bindings.schema.json)
pins the pack ID and version, unit revision, evidence ID and expected metric and
unit. Each binding refers symbolically to a recipe ID/version, capability ID,
source IDs and required scope field names. It rejects duplicates, stale
version references, mismatched metrics/units, unrecognized evidence items and
arbitrary query fields. It does not link gate predicates: access/scope/critical
operation decisions must come from independently governed authority.

```sh
aiku evidence-plan knowledge/packs/nr-multiconnectivity \
  --observation examples/evidence-bindings/incomplete-observation.yaml \
  --unit nr.mc.scg-active-no-data \
  --bindings examples/evidence-bindings/nr-multiconnectivity.yaml
```

Expected: two known evidence items and two unknown items with symbolic recipe
bindings (`e2` and `e3`). Explicitly refuted items are not requests to search
for favorable evidence. Unknown without a binding is explicit. Incompatible or
deprecated units do not surface recipe routes. A binding never changes evidence
state or implies authorization. `collection_authorized` and
`execution_authorized` are always false. No connector, Markdown recipe or
query is executed. All observations and bindings are synthetic; no production
mode or actual OKF API compatibility is implemented.

The [example recipe](../examples/recipes/scg-service-gap.md) illustrates scope
and the stages for resolving these two requests. In a deployed system a recipe
would be registered in the harness with verified capability contract versions,
source/schema/semantic mapping versions and an independently reviewed derivation.
No internal data source or real vendor details are needed in the public repo.

## Proposed next integration (not implemented)

1. Resolve the unit and evidence definitions; discover compatible, approved
   recipe versions using equipment/software, architecture, source availability
   and data permissions. Plan only missing evidence; preserve refutations.
2. Resolve field names and sources in the operator catalog. Enforce purpose,
   scope, read-only least privilege, query/time/row budgets and allowlisted
   connector capabilities. Never authorize data collection from a recipe alone.
3. Let validated capabilities return typed, timestamped results with explicit
   grain (site/sector/carrier/session/bearer), direction, interval, exposure,
   denominator, completeness, and provenance. Establish time, topology and ID
   matching before joining; reject incompatible aggregation or scope.
4. Derive the normalized flag only under a versioned, independently reviewed
   evidence contract; omit unsupported/ambiguous flags with reason. Distinguish
   actual falsehood from absent, censored or stale evidence. Record the source
   snapshot, query/transform fingerprint, code revision and lineage.
5. Reassess after new evidence. Preserve AIKU, binding, recipe, capability,
   semantic mapping, source/schema and observation versions in the execution
   trace, along with competing hypotheses, refutations, unknowns, decisions,
   policy checks and eventually reviewed outcomes. Reuse evidence without
   double-counting independence. Bound iterations and abstain on insufficiency.

Candidate metrics may be catalog-level canonical raw measures or
operator-derived assertions. For example, an active-SCG-with-no-data symptom
requires actual serving and bearer configuration, demand, real grants and
unique delivery; an activation counter alone cannot resolve routing or service
alternatives. No operator-specific counter name or threshold is assumed.

Before production integration, the operator must implement and validate the
capability registry, result provenance schema, access/tenant policy, semantic
metric resolution, actual adapter to OKF, trace integrity, and held-out
diagnostic evaluation. An evidence plan is neither an execution plan nor a
validated diagnosis.

## Optional exact capability catalog pin (v0.11)

See [data-capabilities.md](data-capabilities.md). A synthetic overlay may pin
capability catalog ID/version plus capability versions; a pinned plan requires
the corresponding catalog and verifies source, scope, output and dependency
references. Unpinned v0.10 overlays preserve their earlier symbolic-only behavior.
No actual acquisition, scope authorization or evidence derivation follows from
reference validation.
