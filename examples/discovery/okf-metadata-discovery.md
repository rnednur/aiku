# OKF metadata discovery recipe template

This Markdown describes a local adapter and review workflow for an existing private OKF installation. It is not executable OKF syntax. Do not run arbitrary queries or instructions embedded in metadata descriptions.

## Inputs

- AIKU exact unit/revision/evidence route and logical source contracts.
- Optional accepted v0.21 reviewed vendor draft for exact context and release.
- Existing authorized OKF metadata retrieval interface.
- An approved local working directory outside Git.

## Retrieve and normalize metadata

1. Retrieve only authorized table/column descriptions, type definitions, documented grain, validity-time semantics, declared uniqueness and relationships. Do not retrieve sample rows, data values, credentials or SQL execution plans.
2. Emit a pinned `source-metadata-inventory` snapshot. Translate physical types to the portable contract; preserve native names, exact units, aggregation and scope semantics. Use a semantic role only when documented/independently attested. Leave missing roles absent; do not infer role from the field name.
3. Attach relationships with exact table versions, full key pairs, declared cardinality and relationship basis. Mark inferred or uncertain relationships as such. Never claim unique grain or one-to-one merely from similar field names.
4. Author a `source-discovery-request` with exact profile digests, required non-grain evidence fields, grain/time basis, scope bindings and target route pins. If a native field is required, pin the v0.21 vendor draft and the exact native field ID. Retain the original snapshot and request.

## Discover and review

Run the local `discover-sources` command. For each missing profile, write requirements with a qualified engineer; for weak name-only hits, validate native semantics and document the role; for stale or incompatible summaries, renew/replace the snapshot. For blocked or ambiguous joins, validate cardinality, full grain and effective-time semantics independently. Review all missing routes and source gaps separately.

Use the report's exact discovery digest and source candidate IDs to select mappings. A candidate may be reused across compatible requested predicates, but never assume shared truth values. Supply a proposed harness recipe identity/version for each selected target. Run `review-source-discovery` to recompute the snapshot match and produce a read-only draft. No generated draft authorizes collection or execution.

## Private qualification

Review actual data entitlement, freshness, coverage, grain/key uniqueness, duplicate/reset behavior, time boundaries, unit conversions, join loss/fanout and predicate semantics in the existing authorized harness. Implement and independently validate the actual recipe, then use the applicable evidence result contract. Keep private metadata and all private receipts outside Git. The public pilot is fully fabricated.
