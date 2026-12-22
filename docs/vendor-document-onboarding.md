# Vendor-document onboarding (v0.21)

AIKU can now prepare **review-only, release-specific vendor knowledge** from local authorized documents. The implementation is offline: no PDF parser, OCR, LLM, web access, data connector, installer, or network command. It does not verify a reviewer identity or document entitlement. Real documents and their extracted artifacts belong inside your approved private environment, not in this public repository. All published fixtures are fabricated.

## Separation of responsibilities

| Stage | Output | Owner |
|---|---|---|
| Authorized manual and dictionary intake | Exact document/version pins, content SHA-256, equipment context | Private operator/vendor document owner |
| Candidate extraction | Field definitions, scopes, meanings, counter and parameter details, dependencies, exact excerpt anchors | AIKU deterministic dictionary importer or external OKF extraction recipe |
| Semantic review | Accepted/rejected/needs-information candidate receipts and reasons | Qualified engineer |
| Logical-source mapping | Exact source pins, selected candidate IDs and reviewed nonexecutable normalization notes | Engineering/data owner |
| Evidence routing | Exact unit/revision/evidence, capability/catalog/recipe/source pins | AIKU corpus and binding catalog |
| Private draft or synthetic export | Versioned draft with blockers, provenance and coverage | AIKU |
| Operational qualification | Approved source access, actual transformations, tests, live trace and policies | External private harness (not implemented here) |

A validated citation proves only that the local text and byte/line pins match the claim's anchor. It does not verify that a claim logically follows from the excerpt, that a mapping is correct, or that a native default is recommended. A reviewer must do that independently. The generated draft does not constitute approval to execute anything.

## Input formats and schemas

The input accepts two local UTF-8 document formats.

1. `dictionary_jsonl`: a normalized field dictionary, one JSON object per line, following [vendor-native-record.schema.json](../src/aiku/schemas/vendor-native-record.schema.json). This format may be prepared from authorized vendor spreadsheets/tables by an upstream adapter; AIKU does not automatically parse arbitrary spreadsheets or PDF manuals. Duplicate JSON keys, non-finite numbers, malformed records and invalid value domains are rejected. Each extracted row is precisely anchored.
2. `manual_text`: authorized local text extracted from a document by your existing tooling. An external extraction recipe proposes structured claims and supplies the exact inclusive 1-based line range and literal multiline quote. AIKU verifies it against the pinned bytes and validates the proposed record, not its meaning. No model is called and no embedded document instruction is executed. Text conversion changes the digest and possibly line numbers: retain an authorized original and document the upstream conversion.

The [intake manifest](../src/aiku/schemas/vendor-intake.schema.json) pins exact document ID/version, UTF-8 file path relative to a document root, content SHA-256, format and equipment context (vendor, product, technology, software and optional hardware). Each record also declares its exact software release. A record whose document context or declared release does not match the target is inapplicable and cannot be accepted. Release strings are compared literally for document onboarding; the existing AIKU unit/corpus applicability rules also apply at the mapping stage (unrecognized version formats may not qualify). No release-range inference, wildcard or nearest-version fallback is made.

Native records cover:
- **Counters and aggregates:** unit, native meaning, object scope, aggregation semantics, reset behavior and denominator (explicitly use `none` where applicable).
- **Parameters:** value type, optional documented min/max/default and explicit allowed values for enums. Types and bounds are checked. These are definitions, not tuning recommendations.
- **Features:** lifecycle and explicit dependencies. `requires` and `excludes` relate definitions, not actual activation state. Only an available/conditional feature's definition may be ready.
- **States and records:** unit, meaning, scope and dependencies.

All records specify if their dependency set is known. An unknown dependency set must not assert specific edges; it blocks readiness. Dependent definitions must themselves be accepted and unblocked. Missing targets and requires cycles remain unresolved. Exclusion does not assert that two features are currently mutually enabled; it merely documents the declared exclusion relation.

The [intake report](../src/aiku/schemas/vendor-intake-report.schema.json) includes canonical candidate IDs, semantic digests, document hash, line range, excerpt hash and extraction method, exact applicability and detected conflicting native IDs. It omits absolute source paths and full quoted excerpts; definitions themselves can still be sensitive. Candidate and report digests are deterministic correlation keys, not signatures or authority.

## Review and mapping

Use [vendor-intake-review.schema.json](../src/aiku/schemas/vendor-intake-review.schema.json). Each review pins the recomputed intake digest. For each candidate ID, a reviewer supplies a decision (`accept`, `reject`, `needs_info`) and reason. Unreviewed candidates remain needs-information. Multiple materially distinct definitions of the same native ID at the exact target release are blocked unless alternatives are explicitly rejected. Identical definitions with independent provenance are not treated as conflicting. The review must choose a specific definition per native field per source mapping. The implementation does not automatically prefer newer documents, rank reviewers, resolve contradicting definitions, or attest semantic truth.

A mapping names the exact logical source ID/version, accepted candidate IDs, reviewer and mapping/normalization notes. A target names the exact AIKU unit revision and evidence ID plus the complete pinned catalog/capability/binding/recipe/source route and a proposed versioned harness recipe. The validator checks equality with the existing exact pinned evidence route (including capability and recipe versions), so changed bindings invalidate review, that the unit is applicable and not deprecated, and that every required source contract has an accepted source mapping. It deliberately refuses to invent a missing evidence binding. A human review of native semantics vs logical source requirements is required: correspondence is an attestation, not an automatic semantic proof.

The [draft overlay report](../src/aiku/schemas/vendor-draft-overlay.schema.json) preserves independent candidate reviews, unresolved conflicts/dependencies, per-source blockers, exact routes and per-target mapping readiness. Review is recomputed from the original local documents plus pinned decisions; stale content cannot silently carry forward. `ready_for_draft` means syntactically and structurally ready for a human-reviewed draft only. It is not data access, field validation, or operational readiness.

### Private mode

Set `mode: private_review` in both manifest and review when working with real authorized documents. Run locally in the approved environment and keep manifest, documents, review and generated outputs **outside any Git working tree**. Document paths cannot escape the declared root; symlink escapes are rejected. All CLI outputs are exclusive-create local files (mode 0600 on POSIX); they do not overwrite existing inputs or outputs. Stdout is a count-only summary; CLI errors omit input values. Do not redirect or publish private artifacts to shared logs, cloud uploads or a public repository. File permissions and path checks are defense in depth, not a sandbox, DLP system or guarantee that an arbitrary caller cannot copy information. The Python API is intended for trusted local integration and can raise detailed errors; do not expose those errors to shared logs.

The private draft never yields a v0.20 runtime overlay. Its richer metadata is intended for your internal OKF review workflow. A separately approved private runtime profile, actual connectors, software/feature applicability checks, execution rights, independent evidence validation and trace authenticity remain to be implemented by the operator. Do not relabel private artifacts as synthetic.

### Synthetic mode

Only use invented fixtures. When every selected target and source is ready and the v0.20 single-document-per-source and field-kind restrictions are satisfied, the draft includes a validated `synthetic_overlay`. Optionally write it as a separate new file. This projection retains exact route and document pins and excerpt locator hashes, but v0.20 does not represent all richer parameter/dependency metadata. Preserve the full review draft and intake receipt. A feature definition may be an accepted prerequisite without being directly mappable as a v0.20 native field. A source mapping crossing document pins needs a richer private contract and does not automatically export.

## Reproduce the pilot

From the repository root, after installing the package, use a fresh local scratch directory for each run (never commit generated private artifacts).

```sh
work=$(mktemp -d)
aiku vendor-intake --manifest examples/onboarding/manifest.json \
  --documents-root examples/onboarding/documents --output "$work/intake.json"

aiku review-vendor-intake --manifest examples/onboarding/manifest.json \
  --documents-root examples/onboarding/documents --review examples/onboarding/review.json \
  --packs-root knowledge/packs --bindings-root examples/evidence-bindings \
  --catalog-root examples/capabilities --output "$work/draft.json" \
  --synthetic-overlay-output "$work/overlay.json"

aiku validate-overlay --overlay "$work/overlay.json" \
  --packs-root knowledge/packs --bindings-root examples/evidence-bindings \
  --catalog-root examples/capabilities
```

For the example: eight candidate definitions (seven dictionary rows, one external text proposal), one conflicting counter definition, one inapplicable release, and one accepted-but-blocked unresolved feature. Five definitions are ready for draft, four logical source mappings are ready, two existing SCG evidence routes are ready for draft. The generated synthetic overlay matches the [expected overlay](../examples/onboarding/expected-synthetic-overlay.json). No new knowledge units or evidence routes are added to the public corpus; the SCG symptom and initial observation are still unbound. The existing 914 draft AIKUs, 16 packs, 124 pinned evidence routes and 22 fully bound units do not change.

## Suggested first real pilot

Start with one vendor, one exact software/equipment release and one RAN use case. Export a small counter dictionary and parameter/feature definitions using authorized local tools. Map the two SCG predicates (or another bound unit) to the appropriate native source contracts; independently review definitions, release, denominator, reset behavior, effective object relationships, time window, source quality and feature prerequisites. Track separately: knowledge coverage, accepted native definitions, draft mapping coverage, actually available approved source coverage, and independently qualified operational evidence. Then run the private harness with authorized fixtures and review results before wider rollout.
