# AIKU knowledge pack specification — draft 0.1

The optional [catalog overlay (draft 0.2)](ontology.md) adds canonical identities and typed relationships without modifying this pack contract. The separate [public research profile (draft 0.3)](public-research-packs.md) captures unvalidated public-standard-anchored hypotheses.

## Scope and normative terms

The key interoperability artifact is the pack: a release-compatible, versioned collection of identifiable knowledge units. A knowledge unit captures a testable hypothesis and its engineering implications; it is not a claim of certainty or authorization to act. MUST and MUST NOT indicate constraints of this draft, not an approved external standard.

## Layout

```
pack.yaml
units/
  <unit-id>.yaml
```

The manifest MUST declare schema version, immutable pack identity, semantic version, publisher, provenance, license/access classification, compatibility selectors and a list of relative YAML files. Each listed file MUST be inside the pack root; paths MUST NOT escape it. Unit IDs MUST be unique within the pack. Consumers should reject unknown schema versions, duplicate IDs, ambiguous paths or malformed files. Pack versions should be immutable after publication; this reference implementation does not yet implement a registry or cryptographic signing.

## Knowledge unit

- **Identity / lifecycle:** stable ID, revision, status and title. A pack version identifies an exact collection of revisions. Draft and deprecated units cannot be recommended.
- **Applicability:** vendor and product identifiers are exact strings; software releases use PEP 440 specifier syntax for this prototype, e.g. `>=1.2,<2.0`. Optional technology and hardware constraints must match known context. Unknown applicability is not a match. Both manifest and unit constraints must match. Real vendors need canonical identifier mappings and release adapters.
- **Fingerprint:** weighted directional KPI predicates over normalized metric names; the values and units are declared in the observation contract. Matching weight over total weight gives a retrieval score between 0 and 1. Unknown values contribute zero; reported coverage communicates the amount of available evidence. A score ranks candidates and is NOT a probability or proof of causality.
- **Competing hypotheses:** references to distinct units in the same pack; these can explain the same symptoms. The reference implementation emits these IDs but does not infer causality.
- **Discriminating evidence:** conditions with expected normalized units and testable predicates, including required and optional evidence. Evidence records MUST identify a source, observation time and freshness bound. Missing, mismatched, stale or unverifiable data is unknown. Only required evidence influences eligibility in v0.1.
- **Parameters:** abstract parameter identifiers and typed dependency relationships; use vendor adapters for real configuration identifiers. No write commands or concrete values are included.
- **Interventions:** declarative IDs, target intent, prerequisites, predicted effects (explicit direction and uncertainty), contraindications, guardrails, and rollback/validation plans. Each intervention MUST have reversible planning information; contraindications that are true OR unknown block eligibility. Prerequisites and guardrails must all be true.
- **Provenance:** each unit declares source references, evidence class and confidence on a 0–1 scale. Synthetic/unsupported knowledge MUST NOT be treated as production-ready; even review eligibility is not authorization. Confidence is a publisher assertion, not a calibrated probability.

## Evidence semantics

`true`, `false`, and `unknown` are distinct. All timestamps are timezone-aware ISO 8601; observations in the future are unknown relative to the explicit assessment `as_of` time. Predicate metric values must be finite numbers with exact unit matching. `eq`, `ne`, `gt`, `gte`, `lt`, and `lte` are supported. Missing evidence is never silently converted to false. Failed or unknown required evidence blocks eligibility. The reference implementation requires the observation's source reference, but cannot independently verify the underlying source or attest its integrity.

## Decision boundary

The output is a review packet, not an action. It describes the exact pack/unit revision, matched evidence, blocked reasons and candidate intervention. An operator-side decision process MUST separately enforce policy, privileges, approved configuration mappings, impact/risk controls, blast radius, rollback readiness, and post-change validation. In the prototype, synthetic units may be eligible only for **synthetic review**; live mode is intentionally not implemented.

## Compatibility and extensions

The draft uses strict JSON Schema 2020-12 schemas and rejects unknown keys. Additions need an explicit version and migration path. Production requirements include vendor-specific release schemes, cryptographic integrity, trust and entitlement checks, dependency manifests, pack registries, stable ontology and units, validation across representative contexts, and an interoperable discovery API. The schema files define the precise machine-readable contract for this version.
