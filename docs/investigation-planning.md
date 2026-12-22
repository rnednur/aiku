# Synthetic investigation review planning (v0.19)

## Boundary and integration

AIKU owns versioned knowledge, required evidence and symbolic data contracts. An operator's agent harness (e.g. an OKF harness with bundle management, recipes, capability registry, connectors and execution traces) owns workflow lifecycle, actual policy, scheduling triggers, identity resolution, authorization, concurrency, cost, data access, evidence qualification, human review, learning and changes.

```mermaid
flowchart TD
    A[Harness: qualified event and explicit scope] --> B[Harness: retrieve candidate contracts]
    B --> C[AIKU: assess required evidence and scope compatibility]
    P[Externally supplied policy and queue snapshot] --> D[AIKU: deterministic review plan]
    C --> D
    D --> E[Proposed bounded evidence metadata, defer or review]
    E --> F[Harness: approve scope, resolve mappings, arbitrate and gather evidence]
    F --> G[Harness: qualified observations and trace]
    G --> C
    G --> H[Independent review and outcome validation]
    H --> I[Versioned proposal for knowledge or policy improvement]
```

Only C and D's read-only planning are in this reference implementation. It is a one-shot CLI, not a daemon, timer, task creator, lock manager, query runner, policy engine, causal estimator, closure authority or learned scheduler. No operational access or changes are authorized.

## Input snapshot v0.1

[Schema](../src/aiku/schemas/investigation-plan.schema.json), [synthetic queue example](../examples/investigation/queue-snapshot.json). The caller supplies a common as-of timestamp, a versioned synthetic policy and explicit cases. All case identifiers, scope and episode tokens are synthetic; observations must conform to the existing synthetic observation contract. The caller attests correct matching scope and event window; the planner checks basic timestamps and observation as-of, but cannot validate actual topology, data completeness, cohort membership or lineage.

- The policy supplies explicit planning permission, maximum planned cases, total and per-case assertion quota, max attempts and max wait from trigger time. Quotas count independent evidence assertions, not connector queries, wall time, tokens, cost or leases.
- Per case: exact scope/episode, closed observation window, trigger kind/time, status (pending, active, reviewed), priority (critical/high/normal/low/unknown), explicit planning scope and protected status, attempt count, optional not-before and review-by timestamps, observation and explicitly versioned candidate references. Version mismatches, duplicate IDs, future trigger, open/inverted interval, invalid observation and stale candidate references reject the snapshot.
- Priority is supplied by external policy, not inferred from severity, number of users or business value. Null approval/protection, unknown priority, or critical/protected scope fail closed. A fresh normalized scope/protection flag can contradict a supplied attestation; the planner escalates the conflict. A planning flag never confers actual data-access authorization.
- Exact deduplication is conservative. Only confirmed matched scope, episode, trigger/window, kind, priority, scope/protection, deadline, versioned candidate set and identical observation snapshot permit deferral to an active or selected case; a scope or evidence change is not silently merged. In practice the caller owns correlation and concurrency.

## Deterministic decision rules

1. Respect already-reviewed case state without asserting recovery or closure. Escalate unapproved policy/scope, protection/criticality, deadline or maximum wait; respect active state, attempts and not-before. Do not bypass gates to meet a deadline.
2. For eligible pending cases, assess each exact candidate using the existing technology compatibility and tri-state evaluator. Incompatible is distinct from refuted. One explicitly false required predicate refutes the candidate on the supplied scope; missing, invalid or stale evidence is unknown. All required flags true is scoped support, not causal attribution. No compatible candidate, all compatible listed candidates refuted, or supported resolved candidates is independent-review work, not auto-closure.
3. For each unresolved compatible candidate, distinguish unknown required predicates with exact catalog-pinned routes from those without a mapping. Do not suggest routes to seek favorable evidence for refuted candidates. Preserve all unresolved candidates and unbound missing predicates. Listed candidates may not be exhaustive; declared competing unit IDs are returned for review, not automatically appended.
4. Sort by externally supplied priority, then earlier deadline, trigger time, stable case ID. Active/exact duplicate, defer and escalation remain separate dispositions. For eligible cases, rank candidates by fingerprint score/coverage/ID (not probability); round-robin missing bound assertions across candidates. Within each candidate the draft order is symptom, observation, discriminator, corroboration, then other IDs. No statistical information gain, optimal scheduling, fairness guarantee or business score is claimed. A max wait escalation prevents an indefinite silent queue in the fixture, not a production fairness proof.
5. Stop proposing requests once case/total/per-case quotas are reached. Each request is an inert exact unit/evidence, recipe, binding, catalog, capability, required scope field and logical source version reference; no scope or authorization token is resolved automatically. Unknown remains unknown until the harness collects and qualifies evidence. No real source is called.

## Output and trace

The response includes planner/schema version, as-of, canonical input SHA-256, exact policy snapshot, decisions/reasons, observation and case identity, candidate revisions/pack versions, required evidence states/reasons, unbound/bound unknown IDs, declared alternatives, symbolic evidence requests, quotas and authorization/dispatch/state flags (always false). The digest identifies the supplied snapshot; replay also requires the exact corpus/binding/catalog artifacts (Git revision or pinned bundle) and input; not proof of independent lineage or operational identity.

The example intentionally includes thirteen cases and a three-assertion quota: one candidate case receives proposals across two hypotheses; exact duplicate, protected/unknown policy, deadline/attempt, not-before and budget cases receive no requests; supported/refuted/incompatible cases are routed to review. The historically unbound case now has exact logical routes as of v0.27 but is deferred by the unchanged quota. A deliberately partial-catalog unit test still verifies unbound review; a separate test demonstrates cross-pack routes with different exact catalog pins. No task has been scheduled.

For live integration, first bind the logical sources to approved data capabilities, qualify observation scopes and evidence lineage, calibrate queue and criticality policy on held-out traces, add execution-time authorization, idempotency, leases, recovery, concurrency/cost budgets and reviewer feedback. Log actual hashes, tool traces and outcomes in the harness under its private retention policy. Never add raw/private traces to the public repository or automatically promote knowledge from a closure label.

## Run

```sh
aiku investigation-plan --input examples/investigation/queue-snapshot.json --packs-root knowledge/packs --bindings-root examples/evidence-bindings --catalog-root examples/capabilities
```

The public [benchmark](evaluation-benchmark.md) adds three investigation decision scenarios with synthetic example review labels. The actual paired LLM experiment and field evaluation remain external.
