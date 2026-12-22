# Temporal and investigation evidence: complete logical corpus coverage (v0.27)

This release closes the remaining logical predicate gaps in the existing vendor-neutral, draft corpus. It does not add knowledge units, vendor definitions, operator data, an executor, verified physical availability or causal validation.

| Pack | Version | Units | Required predicates | Historical pins retained | New pins |
|---|---|---:|---:|---:|---:|
| Temporal intelligence | 0.16.0 | 80 | 320 | 12 | 308 |
| Investigation intelligence | 0.19.0 | 36 | 144 | 40 | 104 |
| Total | | 116 | 464 | 52 | 412 |

The [corpus report](../examples/coverage/logical-v0.27.json) covers all 16 existing packs: 914 of 914 units fully logically bound, 3,671 of 3,671 required predicates pinned, zero unbound required predicates. This is completeness relative to the current draft corpus, not all possible telecom use cases, nor physical source availability or production readiness.

| Release | Pinned required predicates | Total | Logical coverage |
|---|---:|---:|---:|
| v0.22 | 124 | 3,671 | 3.4% |
| v0.23 | 715 | 3,671 | 19.5% |
| v0.24 | 1,619 | 3,671 | 44.1% |
| v0.25 | 2,307 | 3,671 | 62.8% |
| v0.26 | 3,259 | 3,671 | 88.8% |
| v0.27 | 3,671 | 3,671 | 100% |

## Preserve historical definitions

The [explicit authoring plan](../examples/ran-binding-authoring/plan-v027.yaml) reserves the 12 historical temporal e2/e3 pins (alarm flapping, change regression, chronic cohort, priority uncertainty, service forecast and silent degradation) in their six original overlays and v0.6 catalog. All four predicates of each of the ten fully bound investigation units remain pinned to their original v0.8 catalog and original case-specific scopes. The compiler validates historical pins against the unchanged base definitions, rejects duplicate or conflicting authoring, and adds only missing predicate routes. All prior catalog and profile entries are preserved.

The [v0.13 capability catalog](../examples/capabilities/telecom-v0.13.yaml) includes 156 logical source contracts and 2,060 capabilities (including 12 new primitives and 207 new composites with 312 independent output definitions). The [profile library v0.5](../examples/source-profiles/ran-v0.27.yaml) contains 82 normalized profiles, preserving all 70 prior profiles. Thirty-two prior families are reused. Source types are typed record-group requirements, not actual native schema or executable calculation functions.

## New logical source families

| Source | Evidence requirement |
|---|---|
| temporal | Closed event-time windows, calendar, episode history and completeness |
| comparison | Prespecified reference, matched control, independent evaluation and uncertainty |
| forecast | Forecast origin, horizon, target, input availability and matured held-out validation |
| change | Actual effective change, concurrent changes, comparator and follow-up |
| business | Privacy-approved aggregate service context and matured business-outcome semantics |
| case | Exact case/episode scope, versioned queue, status and readiness |
| policy | Externally provided review criteria, restricted scope, and explicit authorization status |
| trace | Redacted decision, step and artifact version lineage and gaps |
| hypothesis | Applicable candidate universe, discriminating evidence and tri-state assessments |
| evidence | Exact route and predicate contracts, eligibility, age, scope and source readiness |
| feedback | Independent adjudication, learning and promotion readiness, matured outcome |
| trigger | Versioned eligible detection/warning ledger, outcome classification and censoring |

Two additional [recipe identities](../examples/recipes/ran-comparison-v027.md) qualify temporal and investigation evidence independently. They do not issue queries, apply policy or perform actions.

The normalized shared comparison grain remains unchanged. For case history, the anchor must denote the exact approved case/episode analysis context, with scoped policy, evidence and version identity in the record groups. Time windows and reference must be qualified (for example an applicable decision snapshot and declared comparison history), not fabricated to satisfy a schema. A raw case or trace event is not itself a normalized comparison record. If a valid transform or applicable reference is unavailable, leave the output unknown. Historical case-token or temporal scopes remain distinct; a normalization does not automatically join those scopes.

## Review-only distinctions

- Distinct alarms, notifications, observed service episodes, collection gaps and censored outcomes are not interchangeable.
- Forecast risk is not observed impairment; evaluate only eligible matured targets with correct origin/horizon, independent time-separated validation and uncertainty. Prevented or unobserved outcomes cannot be scored as false positives by default.
- Time ordering, pre/post differences, or correlated neighbor changes are not causal attribution. Retain concurrent changes, comparison contamination and spillover uncertainty.
- Aggregate service deficit is not automatically a complaint, churn outcome, contractual breach or cost. Respect applicable policy and exposure semantics.
- A bound predicate is not an available measurement; a candidate can be supported by supplied qualified flags while competitors remain unknown. Stale evidence is not false.
- A queue decision or closure label is not ground truth, production readiness or authorization; review and held-out validation are required before promotion.

## Regression fixtures

The existing metadata-discovery request now has exact logical routes on all seven targets but supplies only the original four SCG requirement profiles; two targets qualify for metadata review, other targets still lack source candidates. The planner's previously unbound demonstration case now has routes but is deferred by the unchanged request quota. Separate deliberately partial-catalog tests preserve missing-route and unbound-review behavior for deployments with incomplete pinned sets. Old cases, policies, observations, source inventory and native vendor fixtures are untouched.

```sh
python scripts/build_ran_evidence_v027.py --check
aiku validate-capabilities --catalog examples/capabilities/telecom-v0.13.yaml
aiku evidence-coverage --packs-root knowledge/packs --bindings-root examples/evidence-bindings --catalog-root examples/capabilities
python -m unittest discover -s tests -v
```

## Next phase: actual data readiness

Start with a private pilot domain, register approved metadata and native vendor definitions, map exact source/version, field semantics, units, scope/grain and time alignment, independently validate calculations against known cases, then assess coverage of actual qualified data and calibration. Keep vendor/operator definitions and queries in authorized private overlays, never publish private traces or data. Track logical completeness separately from requirements/profile completeness, physical source readiness, computation validation, evaluated diagnostic quality and operational authorization.
