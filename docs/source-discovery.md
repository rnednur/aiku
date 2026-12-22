# Metadata-only data-source discovery (v0.22)

AIKU now connects exact-pinned engineering evidence requirements to **candidate physical data sources** using an exported inventory of table/column metadata. The inventory may be supplied by the operator's existing OKF table-metadata tooling. This module does not contact a database, generate SQL, read rows, call a model, access credentials, or run a recipe. All fixtures in this repository are invented.

## Architecture

| Layer | Responsibility |
|---|---|
| AIKU corpus | Hypothesis, predicate, exact pinned binding and capability |
| Logical source profile | Engineer-authored required fields, semantic roles, units, aggregation, grain, time basis, scope bindings |
| v0.21 vendor draft (optional) | Reviewed, release-specific native definitions and provenance |
| OKF inventory adapter (external) | Authorized metadata snapshot including columns, declared uniqueness and documented relationships |
| AIKU discovery | Structural field matches, candidate table or two-table source, declared join alignment, blockers and selected-target gap priority |
| Engineer/data owner | Select and independently verify candidate mappings; propose harness recipe identity |
| External private harness | Qualify actual data access, joins, coverage, transforms and predicate semantics; execute approved read-only recipe if authorized |

The output is **draft metadata**, not a real source binding, a SQL plan, a runnable OKF bundle, or proof that a predicate is supported. Logical source contracts in earlier catalogs contain descriptions, not typed column requirements. Therefore v0.22 requires an explicitly authored source requirement profile rather than guessing its meaning from free text. It cannot automatically invent missing routes or source profiles.

## Contracts

- [source-metadata-inventory.schema.json](../src/aiku/schemas/source-metadata-inventory.schema.json): snapshot ID/version, exact vendor/product/technology/software and optional hardware context, capture time; tables with ID/version, native name, observed time, state, grain columns and declared uniqueness, time basis, atomic typed columns with unit, aggregation, nullability, description, optional exact semantic role and native field ID; declared relationships with exact table revision, key pairs and cardinality. Table schema types are portable `string`, `integer`, `number`, `boolean`, `timestamp` and `record`; the adapter owns translation from the actual engine's type system (including precision and timezone). Opaque tokens are strings. Units and aggregation are exact strings/enums; no implicit conversion, widening or counter normalization. No actual values, connection details, row samples, SQL or credentials.
- [source-discovery-request.schema.json](../src/aiku/schemas/source-discovery-request.schema.json): digest of original inventory, exact context, as-of and maximum metadata age, optional v0.21 draft digest, unique selected exact unit/revision/evidence targets with entire existing route (or explicit null for unbound predicates), profiles of each logical source required by those targets. Profiles pin source ID/version and digest of its catalog definition; declare exact grain roles, time basis, data field roles (at least one non-grain evidence field), units/types/aggregation, nullable allowance, naming leads and scope role bindings. Optional native field requirement must resolve to a corresponding accepted, ready v0.21 source definition. Reusing a source profile across targets with different scope requirements may yield unresolved targets.
- [source-discovery-report.schema.json](../src/aiku/schemas/source-discovery-report.schema.json): typed per-field leads and blockers; missing structurally compatible roles; source candidates with exact physical table pins, column-to-role mapping, native candidate receipts when required, contract/profile digests and join key pairs; selected-target readiness; rejected joins; corpus counts and prioritized source gaps; inventory/request/discovery digest.
- [source-discovery-review.schema.json](../src/aiku/schemas/source-discovery-review.schema.json): recomputed discovery digest; explicit candidate IDs per source, reviewer and reason; selected target and proposed versioned harness recipe, reviewer and reason. A unique structural candidate is **not** automatically selected for review. A reviewer can choose one of multiple legitimate candidates but cannot waive a failed structural check.
- [source-binding-draft.schema.json](../src/aiku/schemas/source-binding-draft.schema.json): selected reusable source candidates with review receipts, exact pinned targets, declared alignment joins and key pairs, proposed harness recipe identity, inventory/request/discovery/review/draft digests, no runtime authority. Keep the original input snapshot, request, optional vendor draft and discovery report alongside the output.

Digests are deterministic sorted-key JSON correlation keys, not signatures, independent evidence, permission checks, or proof that table version identifiers are genuine. Actual freshness and uniqueness of rows need independent qualification.

## Matching and joins

1. Check snapshot and request context and digest, table applicability, metadata timestamps (not later than capture/as-of, within maximum age), active state, exact declared nonnullable grain and time basis. Reject dangling table/column/revision references or duplicate identifiers.
2. Require an explicit matching semantic role (role declarations are **unverified external attestations**), exact normalized type, unit and aggregation, permitted nullability, and matching native ID plus accepted vendor definition if requested. Counter/aggregate aggregation and parameter type must agree with the reviewed native definition. A normalized column-name alias or native ID without semantic role is a *lead*, not a match. Missing/ambiguous roles stay unresolved. The algorithm does not use embeddings, synonyms, fuzzy confidence, inferred join keys or free-text classification.
3. Prefer a complete single-table structural match. A two-table candidate may be formed only when neither already qualifies alone, both contribute unique evidence roles and the supplied relationship is a declared one-to-one join on **all** nonnullable unique grain keys with exact type/unit/aggregation/semantic-role agreement, same grain, same time basis and exact equipment context. Key fields map to the declared matching pairs; ambiguous non-key fields are not arbitrarily selected. Name-inferred, partial-key, cross-grain, many-to-many, and other cardinalities don't qualify. Declared uniqueness is not checked against rows. This conservative initial version does not handle many-to-one dimensions, arbitrary multi-hop within-source joins, effective-time range joins, aggregation across grains, or coarsening/resampling.
4. For a target, every required source must have a structurally complete candidate and map every pinned capability scope field to the same declared grain role and compatible type. Timestamp start and end roles must preserve boundary semantics. Each source must share exact grain and time basis. All participating tables must be connected by supplied qualifying declared joins (or be the same table). The report presents a deterministic spanning set of declared joins with key pairs, not an executable plan. Candidate-specific joins remain explicitly pinned. When multiple source candidates exist, discovery marks the target ambiguous until a reviewer explicitly selects candidates and the alignment checks are repeated.
5. No output is authorized for collection or execution. Even a fully reviewed draft still needs real data validation: source rights, retention, effective semantics/release, coverage and freshness, key uniqueness, duplicate handling, join loss, temporal alignment, numerator/denominator, units, and independent predicate qualification.

## Coverage and prioritization

Corpus route coverage is not physical mapping coverage. The report calculates total nondeprecated draft/reviewed units, required predicates, required predicates already carrying exact pinned logical routes, and fully logically bound units. It also reports selected targets ready for metadata review, missing routes, missing source profiles, structurally missing or ambiguous data candidates, scope mismatches and unresolved alignment. **Only selected targets are searched**; inventory results cannot be generalized to the other corpus units.

Source gaps are sorted before unique candidates, then by number of selected affected predicates, then stable source pin. This prioritizes shared source blockers but is not a customer/business-impact score, a network-risk estimate, or proof of source availability. A missing logical route is a separate knowledge/capability backlog item rather than a missing table. A missing profile is not evidence that the database lacks a table. If a source has two qualified columns for one required role and no unique mapping, the source cannot be declared structurally complete; refine the metadata/profile to disambiguate.

## Privacy

Use `mode: private_review` in the inventory, request, optional vendor draft and review when working with real authorized metadata. Keep these inputs and generated artifacts **outside Git working trees**. The CLI writes exclusive-create files (0600 on POSIX) and prints count-only summaries; errors withhold input values. The program does not publish or export a runtime binding. Metadata can itself reveal proprietary table names or semantics. Keep all real artifacts in an authorized environment; these path/permission safeguards are not a sandbox or DLP system. The Python API is for trusted local use and may raise detailed errors. Never relabel real metadata as synthetic.

## Reproduce synthetic end-to-end pilot

Run from the repository root with the installed package. Use a fresh local scratch directory each time. The pilot requires the existing v0.21 synthetic onboarding draft, recreated from the original fixture. The following commands only read local metadata files and produce new local artifacts.

```sh
work=$(mktemp -d)
aiku review-vendor-intake --manifest examples/onboarding/manifest.json \
  --documents-root examples/onboarding/documents --review examples/onboarding/review.json \
  --packs-root knowledge/packs --bindings-root examples/evidence-bindings \
  --catalog-root examples/capabilities --output "$work/vendor.json"

aiku discover-sources --inventory examples/discovery/inventory.json \
  --request examples/discovery/request.json --vendor-draft "$work/vendor.json" \
  --packs-root knowledge/packs --bindings-root examples/evidence-bindings \
  --catalog-root examples/capabilities --output "$work/discovery.json"

aiku review-source-discovery --inventory examples/discovery/inventory.json \
  --request examples/discovery/request.json --vendor-draft "$work/vendor.json" \
  --review examples/discovery/review.json --packs-root knowledge/packs \
  --bindings-root examples/evidence-bindings --catalog-root examples/capabilities \
  --output "$work/binding-draft.json"
```

The [invented inventory](../examples/discovery/inventory.json) includes eight tables, seven declared or inferred relationships, four engineer-authored SCG source profiles (with native definitions anchored to v0.21), incorrect-unit, stale and name-only alternatives, and a split delivery source joined on exact grain. Four unique, reusable source candidates support the two existing SCG routes for metadata review. Other targets remain unresolved. In v0.22 the two SCG symptom/e1 predicates lacked logical routes; v0.25 adds exact pins for them but this deliberately incomplete request omits their normalized comparison source profiles, so both now have missing-source-candidate status. The energy target continues to lack six requirement profiles. In v0.26 the IMS caller-cancel symptom gains a logical route, but its required source profiles remain omitted. In v0.27 the temporal aggregation-window symptom also gains a logical route, but still lacks source candidates. Deliberately partial-catalog tests retain missing-logical-route behavior. Three relationship candidates are rejected. Two original SCG targets are explicitly reviewed for draft only. The [expected summary](../examples/discovery/expected-summary.json) records the deterministic counts/statuses. Corpus-wide logical coverage progressed from 124 pinned predicates and 22 fully bound units at v0.22 to 715/166 at v0.23, 1,619/392 at v0.24 and 2,307/566 at v0.25 and 3,259/808 at v0.26 and 3,671/914 at v0.27 across the unchanged 914 units and 3,671 required predicates. The original SCG reviewed targets, native vendor fixture and fabricated inventory remain unchanged. See [v0.27 complete logical coverage](ran-evidence-v027.md).

## Next steps in a private OKF installation

Start with one vendor/release and a small scope-compatible evidence family. Retrieve authorized metadata using the existing OKF tooling, translate it into the normalized snapshot, and preserve export provenance privately. Have engineering and data owners author source profiles from exact logical contracts and reviewed native definitions, and supply documented grain/key/time information rather than guessing from names. Run discovery; rework missing profiles, weak tags, stale metadata, unknown keys and mismatched scope separately. Select draft mappings; only then design the private recipe with explicit read access, source-quality and evidence-result validation. Pilot on independently reviewed positive, refuted, unknown, stale and conflicting examples before increasing coverage. The sample [OKF metadata recipe](../examples/discovery/okf-metadata-discovery.md) is an interface template rather than runnable OKF syntax.
