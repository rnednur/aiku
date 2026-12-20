# AIKU knowledge taxonomy and ontology — draft 0.2

## Design principle

Encode **decision-relevant knowledge that an agent cannot reliably infer or verify** from general training. AIKU is not intended to reproduce general RAN textbooks. The LLM supplies fundamental engineering reasoning; AIKU supplies precise identifiers, applicability, validated equipment behavior, evidence and intervention constraints. OKF supplies observations, tooling, operator policy and traceable reasoning. The catalog is portable and read-only; it neither controls equipment nor authorizes configuration changes.

This draft defines a machine-readable vocabulary and a canonical registry overlay, not a complete industry ontology. No real vendor data is published. The JSON vocabulary is [ontology.v0.2.json](../src/aiku/schemas/ontology.v0.2.json).

## Taxonomy

| Type | Knowledge to encode | Representation in the draft |
|---|---|---|
| Parameter intelligence | Stable concept identity, scope and value contract; exact vendor mapping; dependencies | Catalog parameter registry, `requires`, `conflicts_with`, `constrains` |
| Diagnostic intelligence | Competing hypotheses, weighted fingerprints and tests needed to discriminate | v0.1 units, `fingerprint_uses`, `competes_with`, `tested_by`, `measures` |
| Behavioral intelligence | Contextual equipment dependencies and hypothesized or evidenced effects | Typed relationships, asserted evidence class and applicability |
| Intervention intelligence | Intent, target parameter and prerequisites | v0.1 interventions, `motivates`, `targets` |
| Impact intelligence | Predicted direction, uncertainty, affected metric | `influences`, `predicts_effect_on`; no calibrated magnitude model yet |
| Safety intelligence | Contraindications, guardrails, rollback and execution boundary | v0.1 intervention gates and rollback; `gated_by_metric` |
| Validation intelligence | How to evaluate an outcome and provenance for the claim | v0.1 validation plans and provenance; no observed outcome store yet |

This taxonomy is a classification, not a requirement to create seven independent schemas. Over-separated artifacts make it difficult to preserve the context of an intervention. Existing v0.1 units therefore retain their grouped evidence, intervention and validation semantics.

## Canonical parameter registry

A canonical ID identifies equipment behavior or configuration semantics independently of a vendor name. A registry record has a stable ID, domain, configuration scope, value contract and provenance. Do not equate parameters merely because their names are similar. `scope` distinguishes node, cell, sector, carrier, neighbor relation, beam, network or service; domain-specific scopes remain an area for extension.

The value contract is boolean, an enum with explicit allowed values, or a number/integer with unit and bounded range. Those bounds are representational, not safe operating limits. Cross-parameter restrictions and operator safety policies are separate. Every pack-local parameter referenced by the v0.1 unit must bind to exactly one canonical ID in the catalog. This avoids changing the original knowledge unit and supports reuse across releases.

### Vendor mapping

Each mapping declares vendor/product/software compatibility, optional technology/hardware, managed-object identity, native parameter identifier, native value contract, source and confidence. Selectors currently use the v0.1 PEP 440 version semantics; actual equipment software release parsing will need adapters.

- `exact_identity`: canonical and native value contracts must be identical; the publisher asserts equivalent meaning. The tool verifies contract structure, not actual vendor behavior.
- `reference_only`: publisher supplies a contextual native reference, but equivalence or conversion is not established. No conversion is performed.
- If zero or multiple mappings match, resolution fails closed, returning `unmapped` or `ambiguous`. A native endpoint linked to different canonical meanings in the same context returns `ambiguous_native_identity`. No fuzzy matching or implicit precedence.

The demo uses fictitious names. Real mappings require authorized, release-specific vendor documentation and engineering validation. Scope semantics, identity and mapping evidence must be reviewed, not assumed from names.

## Canonical metric registry

Metrics define IDs, units, scope, kind (measurement, derived, operator evidence) and provenance. The registry validates the exact normalized unit used by every fingerprint, evidence and gate predicate and ensures predicted effects reference registered metrics. It does not compute KPIs or convert units; data acquisition and normalization remain with operator connectors. For production, metric definitions need aggregation windows, denominator, counter reset semantics, granularity, source bindings and measurement validity.

## Relationship model

```mermaid
flowchart LR
  H[Hypothesis] -->|fingerprint_uses| M[Metric]
  H -->|tested_by| E[Evidence predicate]
  E -->|measures| M
  H -->|competes_with| H2[Competing hypothesis]
  H -->|motivates| I[Intervention intent]
  I -->|targets| P[Canonical parameter]
  P -->|requires / conflicts_with / constrains| P2[Canonical parameter]
  P -.->|influences: qualified claim| M
  I -.->|predicts_effect_on| M
  I -->|gated_by_metric| M2[Gate metric]
```

Every edge is typed, directed, version-scoped and attributable. Endpoints are canonical references (`parameter:<id>`, `metric:<id>`, `hypothesis:<unit-id>`, `evidence:<unit-id>/<evidence-id>`, `intervention:<unit-id>/<intervention-id>`). A declared relationship contains applicability selectors, explicit context, provenance and an assertion kind. Dependencies cannot be labeled directional effect claims. Influence claims distinguish:

- `hypothesized_effect`: plausible equipment behavior to test.
- `observed_association`: correlation/association, not causation.
- `validated_causal_effect`: publisher assertion requiring validated-experiment provenance; source verification is external.

Impact direction is conditional on the described context; it is not the mathematical sign of a derivative. `context_dependent` or `unknown` should be preferred to invented precision. The schema does not yet encode causal intervention operators, structural equations, conditional effect magnitudes or machine-evaluable context predicates beyond equipment compatibility. Free-text context is disclosed, not executed by the traversal engine.

Structural edges are automatically projected from the existing pack to avoid divergent duplicate engineering knowledge. Each includes its originating unit revision and provenance; structural edges are references, not evaluated evidence. Catalog assertions are separately marked. Traversal filters on pack, edge and relevant unit compatibility and excludes deprecated units. It retains the actual edge direction even during bidirectional navigation and returns only declared relationships; there is no causal or transitive inference. It does not evaluate guardrails or decide whether a change is permitted.

## Versioning, safety and limitations

`schema_version: '0.2'` applies only to the new catalog contract. Each catalog has its own ID/version and binds to the exact v0.1 pack ID/version. The original v0.1 pack schema and behavior remain compatible. A catalog version should be immutable; its structural edge IDs are deterministic for that exact pack revision/order, not permanent across versions. The reference prototype only supports one pack per catalog; federation, aliases, conflict resolution, release migration and trustworthy signing are future work.

No operator-specific business priorities, authorizations, customer information or live network commands belong in this portable catalog. These remain with the operator harness. Publisher statements and synthetic relationships are not validated field results. No live-mode assessment or automated execution is supported.

The next step is to pressure-test this model with engineer-reviewed decision scenarios; do not mass-generate generic RAN descriptions. See [knowledge coverage plan](knowledge-coverage.md).
