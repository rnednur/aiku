# Vendor overlays and evidence results (v0.20)

**Scope:** an offline, synthetic integration contract. AIKU continues to own general knowledge, compatibility, predicates and evidence requirements. An external harness such as OKF owns bundle management, recipe execution, authentication, connector access, policy, trace persistence and review. The reference implementation does not invoke OKF, a model, a database, a network element or a connector. No actual vendor mapping is supplied or verified.

## Separation of concerns

| Layer | Responsibility |
|---|---|
| AIKU pack | Stable hypothesis IDs, mechanism, applicability, required predicates, competing hypotheses and review gates |
| Logical catalog and evidence binding | Exact recipe/capability revision, output unit, typed scope and logical source-contract revisions |
| Vendor overlay | Exact vendor/product/software/technology (optional hardware); source-native field semantics, document revision/locator and logical-to-harness recipe mapping |
| OKF/private harness | Approved source resolution, reads, joins, transformations, independent qualification of each predicate, execution trace and governance |
| Evidence-result contract | Correlate independently qualified assertions to the originally requested predicate, route, context, scope and lineage |
| AIKU replay | Evaluate fresh normalized flags against that unit's pinned predicates; no intervention or execution authority |

The shipped schemas are **synthetic only**. They intentionally require artificial vendor/product/field/trace identifiers and exact software versions (three integer components); each overlay is one exact context, not a wildcard or a release range. An operator-owned private production profile would need its own approved schema, compatibility and trust policy, document licensing, data governance and validation. Do not put vendor documents, internal data dictionaries, customer identifiers or private mappings in the public repository.

## Contracts

The JSON schemas are distributed with the Python package:

- [vendor-overlay.schema.json](../src/aiku/schemas/vendor-overlay.schema.json): versioned overlay identity, exact equipment context, synthetic document pins and section locators, source-native fields (counter, parameter, state, record, aggregate), units, semantic definition and nonexecutable normalization notes. Each evidence mapping repeats the complete existing pinned route and points to a versioned harness recipe identifier. The validator compares it to the corpus, not just a schema. Every logical source must have one mapping at the exact revision. No missing/unused sources or document pins, duplicate keys, stale unit revisions or incompatible contexts.
- [integration-request.schema.json](../src/aiku/schemas/integration-request.schema.json): observation identity, as-of timestamp, pinned overlay, exact equipment context, requested unit/revision/evidence and capability scope. Supported scope types mirror the catalog; synthetic opaque tokens must begin with `synthetic-`; directions are exactly `DL`, `UL`, `bidirectional`, or `not_applicable`. Actual window and baseline start/end must be ordered and end by as-of; target intervals may be future. One exact scope per unit in a request; use separate requests for other episodes or incompatible scope contracts.
- [evidence-results.schema.json](../src/aiku/schemas/evidence-results.schema.json): plan digest and independent per-request results. A result has a request digest, exact metric/unit, observed timestamp, synthetic run token and source-contract/trace pins. `supported` and `refuted` require the full exact source set; `unknown` requires a reason and may have partial or no lineage. Missing results are allowed. Duplicate and unrequested responses, unexpected sources and mismatched identities are errors.

The compiled handoff contains the full validated route, actual predicate condition/description and source mapping, per-request SHA-256 digest, overlay digest, and plan digest. Hashes are deterministic correlation keys over sorted-key canonical JSON produced by this implementation, not signatures, authentication or evidence that a connector actually ran. Replay independently recomputes the plan from the original pinned artifacts and original request. A different overlay content, scope, route, as-of or request invalidates prior receipts. Preserve the original artifacts for reproducible replay.

## Collection grouping and replay

A group is a *candidate* reusable read-only collection. Exact overlay content, observation identity, context, as-of, unit/revision, catalog/capability/recipe pins, harness recipe identity, exact logical sources and typed scope must match. Multiple outputs for one composite capability can share collection, not their truth values. Different capability IDs are separate even when they read the same source or use the same recipe name. No cross-unit reuse in this version: generic metrics shared across hypotheses must never silently carry evidence across unit boundaries. Grouping neither dispatches nor guarantees a connector call count, and does not establish access.

Replay only supports affirmative `flag == 1` predicates. A qualified supported result becomes 1; a qualified refuted result becomes 0. A missing or explicit unknown result is unknown. A qualified result predating the relevant window end, arriving from the future, or exceeding the predicate's existing max age is also unknown. Source lineage is structurally validated, not independently authenticated. A caller cannot substitute raw counters for flags. Run tokens do not prove independence of evidence or correctness of normalization; those are harness responsibilities. A replay report evaluates each evidence predicate individually, including unrequested predicates as unknown. It is deliberately not a complete `assess` observation, ranking, root-cause confirmation, policy decision or intervention gate. Even if every required predicate is supported, the unit remains draft and execution is unauthorized.

## Local pilot

All names and values in [examples/integration](../examples/integration) are invented. The Markdown [harness recipe](../examples/integration/okf-pilot.md) is a portable example of a recipe's input/output contract, not executable OKF syntax or an installed OKF bundle.

From the repository root, after installing the package:

```sh
aiku validate-overlay --overlay examples/integration/vendor-overlay.json \
  --packs-root knowledge/packs --bindings-root examples/evidence-bindings \
  --catalog-root examples/capabilities

aiku compile-evidence --overlay examples/integration/vendor-overlay.json \
  --request examples/integration/request.json \
  --packs-root knowledge/packs --bindings-root examples/evidence-bindings \
  --catalog-root examples/capabilities

aiku replay-evidence --overlay examples/integration/vendor-overlay.json \
  --request examples/integration/request.json --results examples/integration/results.json \
  --packs-root knowledge/packs --bindings-root examples/evidence-bindings \
  --catalog-root examples/capabilities
```

The fixture models ten logical source mappings, six predicate requests, and three collection groups (two separate SCG capabilities and one four-output energy capability). It produces:

| AIKU | Symptom | e1 | e2 | e3 |
|---|---|---|---|---|
| SCG active, little useful data despite demand | unknown (not requested) | unknown (not requested) | true | unknown (incomplete attribution) |
| Elevated qualified energy per delivered GB | true | true | false | unknown (missing response) |

Neither is fully supported. This is a contract/replay exercise, not a successful diagnosis or a live data sample. The v0.19 corpus and logical coverage totals are unchanged (914 draft units, 16 packs, 40 units with 124 pinned predicates, 22 fully bound units). These six synthetic mappings are not operational coverage.

## Private adoption sequence

1. Pick one high-value hypothesis and its exact existing unit/revision and required predicates.
2. Obtain permission to use the relevant vendor manuals, counter/parameter dictionaries, software/feature specifications and operator data definitions *inside the approved environment*. Pin source revisions, sections, scope and applicability. If a definition or release is missing, mapping remains unresolved.
3. Map each logical source to approved private fields and recipe capability contracts. Document units, denominators, reset behavior, time boundaries, join keys, filtering, confounders and independent qualification. Validate native-to-logical semantics with a domain reviewer.
4. Build or adapt the private OKF recipe; make its version, independent output semantics and trace references explicit. Keep data access and policy in the harness.
5. Verify on authorized positive, refuted, missing, stale, wrong-release, wrong-scope and conflicting evidence cases. Do not import results or private artifacts into the public repo. Track draft knowledge coverage, source mapping coverage and actual qualified execution readiness separately.
