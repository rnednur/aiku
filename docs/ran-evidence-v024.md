# Four-pack RAN evidence expansion (v0.24)

AIKU v0.24 extends the [v0.23 logical evidence layer](ran-evidence-expansion.md) while preserving prior catalog definitions, source profile contents, knowledge pack revisions and stable IDs. The artifacts remain synthetic, declarative and review-only. No vendor manuals, internal tables, raw records, live probes, queries, policies or execution are included.

## Scope and coverage

| Pack | Version | Units | Required predicates | Pinned |
|---|---|---:|---:|---:|
| NR mobility | 0.6.0 | 60 | 240 | 240 |
| NR capacity | 0.7.0 | 48 | 192 | 192 |
| NR reliability | 0.8.0 | 62 | 248 | 248 |
| NR HARQ reliability | 0.9.0 | 56 | 224 | 224 |
| Total | | 226 | 904 | 904 |

Across the unchanged corpus of 914 units and 3,671 required predicates, 1,619 have a pinned logical route (44.1%, up from 19.5% in v0.23), 410 units have one or more pinned predicates, and 392 units have every required predicate pinned. The remaining 2,052 predicates have no pinned route. See [current per-pack coverage](../examples/coverage/logical-v0.24.json).

A pinned route is an exact reference to an assertion's metric, capability, recipe family, source and comparison scope. It is not a verified physical mapping, available data, an implementation of a calculation, proof of causation or production readiness.

## Authoring and reuse

The [explicit assignment plan](../examples/ran-binding-authoring/plan-v024.yaml) records every required predicate's own qualified source group. The compiler reuses all 31 previously introduced normalized comparison sources, preserving their exact contracts and profiles. It adds [14 specialized families](../examples/ran-binding-authoring/sources-v024.yaml):

| Family | Logical evidence requirement |
|---|---|
| mevent | Effective measurement object/event, filtered quantities, threshold/filter/TTT context and eligible event history |
| proc | Correlated procedure stages, endpoint transactions and cause classes |
| rrc | RRC state, qualified timers, procedure outcomes, system information and access restrictions |
| rach | Actual mode-specific random-access opportunities and stage outcomes |
| admission | Applicable resource/context request and explicit admission disposition |
| budget | Usable resource, opportunity, non-overlap resource accounting and capacity margin |
| core | Permitted core procedure, session, QoS and eligibility metadata |
| paging | Idle vs inactive paging scope, ownership and actual response |
| alarms | Authoritative alarm state, distinct episodes, collection coverage |
| dep | Verified effective infrastructure dependencies and scoped independent impairment |
| hproc | MAC block/attempt identity, NDI/RV, reset, repeat vs retransmission and receipt/recovery lineage |
| hfb | Feedback obligation, assignment-to-bit mapping, feedback transmission/reception and ambiguity |
| rlm | Radio-link monitoring indications, failure triggers and actual recovery |
| drx | Applicable monitoring and active-time state with eligible occasions |

The [v0.10.0 capability catalog](../examples/capabilities/telecom-v0.10.yaml) adds 14 primitive read contracts and 488 grouped composite contracts with 682 distinct new output definitions: 119 sources and 904 capabilities in total across all prior and new contracts. Four new shared, draft [recipe identities](../examples/recipes/ran-comparison-v024.md) do not imply execution or cross-predicate assertion reuse. Each exact output still has its own condition and applicability.

The [source-profile library v0.2.0](../examples/source-profiles/ran-v0.24.yaml) extends v0.23's 31 profiles to 45, preserving profile rows and source digests. Profiles describe normalized comparison views with typed record-group envelopes and the existing 11-key exact comparison grain (including current and baseline windows). They are not a physical raw schema or complete field-level derivation rule. Repeated event or packet records must first be qualified and aggregated at the right scope, preserving counts, correlation, time ordering, lineage and missingness; a projected view is not proof of correct joining or semantic comparability. Private implementations must validate precise field semantics and actual data across each applicable procedure and direction. Record groups contain only approved non-identifying evidence or aggregate tokens and never secret values.

## Examples of independent evidence requirements

- Target RACH failure requires synchronization and mode-specific random-access stages. A missing response cannot by itself establish collision or weak UL.
- Admission pressure requires explicit eligible requests and rejection plus resource disposition. PRB utilization alone does not establish denial.
- Silent degradation requires independently qualified service outcomes **and** alarm collection/state scope; an absent alarm is not proof of healthy or unhealthy state.
- DL feedback loss requires block-decode evidence and actual feedback mapping/receive outcomes; absent feedback does not prove a decode failure.
- UL no-transmission requires actual eligible grants and block transmission/detection lineage; receiver uncertainty must not be counted as CRC failure.
- RLF/T310 requires applicable monitoring, timer and RRC recovery stages; a generic poor-throughput symptom is not evidence of a failure trigger.

## Reproduction and validation

After installing the package:

```sh
python scripts/build_ran_evidence_v023.py --check
python scripts/build_ran_evidence_v024.py --check
aiku validate-capabilities --catalog examples/capabilities/telecom-v0.10.yaml
aiku evidence-coverage --packs-root knowledge/packs --bindings-root examples/evidence-bindings --catalog-root examples/capabilities
python -m unittest discover -s tests -v
```

The generator deliberately refuses mismatched revisions, source/primitive/profile pins, unknown groups and reused composite IDs. The tests verify every predicate's pin and independent semantics, preserved prior definitions, required source groups and metadata-only discovery using fabricated normalized inventories. Removing an exact comparison key from declared joins leaves the route unresolved. These structural tests are not operational validation.

The next logical coverage candidates are multiconnectivity, QoS/latency and transport/core. Private vendor documentation and approved data metadata are not needed to continue authoring logical contracts, but are required to validate actual data mappings and computations.
