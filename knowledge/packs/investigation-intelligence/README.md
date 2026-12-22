# Autonomous investigation intelligence (v0.19)

36 draft LTE/NR cross-domain knowledge units across six groups, 112 normalized evidence/control flags, 10 public mechanism and methodological references. The pack captures investigation decision gaps, not deployed workflow rules, an operational scheduler, root-cause classifiers or an autonomous controller.

| Group | Distinct questions |
|---|---|
| Trigger quality and initiation (6) | Silent service, data gaps, transient events, recurrence, anticipatory forecast, threshold drift |
| Incident identity and correlation (6) | Exact duplicate work, scope expansion, shared dependencies, ambiguous topology, coexisting mechanisms, reopening |
| Priority and scheduling (6) | Unknown priority, protected scope, deadline, starvation, bounded request quota, cooldown |
| Evidence selection (6) | Discriminating evidence, route gaps, stale observations, source conflicts, qualified refutation, shared lineage |
| Stop, continue or escalate (6) | Premature stop, listed candidates refuted, recovery, escalation, evidence maturation, incompatible scope |
| Feedback and learning (6) | Label quality, selection bias, outcome attribution, version drift, trace gaps, knowledge promotion |

Public context: [ETSI GS ZSM 009-1 v1.1.1](https://www.etsi.org/deliver/etsi_gs/ZSM/001_099/00901/01.01.01_60/gs_zsm00901v010101p.pdf) covers closed-loop enablers; [RFC 8632](https://www.rfc-editor.org/rfc/rfc8632.html) covers alarm management and related/candidate-cause metadata; [RFC 9315](https://www.rfc-editor.org/rfc/rfc9315.html) distinguishes intent fulfillment and assurance; [ITU-T Y.3172](https://www.itu.int/itu-t/recommendations/rec.aspx?rec=13894) provides ML architecture context. PM and methodological references in the manifest supply supporting context. The schema provenance class includes informational and methodological sources; no conformance, standard-prescribed scheduling heuristic or diagnostic accuracy is asserted.

Ten knowledge units have every required predicate pinned to independent synthetic evidence requests in catalog 0.8.0. Primitives cover case/episode metadata, effective scope, qualified aggregate impact, external policy, queue and budget, evidence quality, candidate contracts, reviewed outcomes and sanitized traces. These are logical contracts for an operator-owned OKF-style harness—not query strings or tool permissions.

```sh
aiku validate knowledge/packs/investigation-intelligence
aiku search knowledge/packs/investigation-intelligence --observation knowledge/packs/investigation-intelligence/example-observation.yaml
aiku evidence-plan knowledge/packs/investigation-intelligence --unit invest.int.stop-premature --observation examples/evidence-bindings/investigation-stop-premature-unresolved.yaml --bindings examples/evidence-bindings/investigation-stop-premature-catalog.yaml --capabilities examples/capabilities/telecom-v0.8.yaml
aiku investigation-plan --input examples/investigation/queue-snapshot.json --packs-root knowledge/packs --bindings-root examples/evidence-bindings --catalog-root examples/capabilities
```

See [investigation planning contract](../../../docs/investigation-planning.md) for the offline reference planner. It evaluates required evidence for caller-supplied candidates across all packs, not just this workflow pack. The workflow pack can itself help identify investigation-quality gaps. Keep fault mechanisms and workflow-policy concerns distinct.

Every fixture is synthetic known-flag input. No private data, vendor implementation assumptions, real scheduling access, model inference, query execution or automatic learning is included.
