# AIKU contributor guidance

AIKU is a vendor-neutral draft specification and read-only reference implementation for autonomous network knowledge packs.

- Keep machine-readable engineering knowledge separate from operator policy, execution and agent prompts.
- Preserve stable IDs, explicit versioning, provenance, compatibility and unit-aware evidence semantics. Never interpret unknown evidence as false.
- Keep examples synthetic unless publication of real vendor/operator data is expressly authorized. Do not include credentials or executable network-change commands.
- Treat all intervention output as review-only; this prototype has no execution path.
- Changes to contracts require schema, documentation, fixtures and tests to stay aligned.
- Run `python -m unittest discover -s tests -v` and `aiku validate examples/packs/demo-ran` before proposing a change.

## Vendor-specific mapping and data integration

For any task involving vendor documentation, physical source metadata, operator SQL,
data connectors, real evidence, or OKF integration, first read
[the coding-agent runbook](docs/agent-vendor-data-integration.md) and use its
[private work-item template](docs/templates/agent-mapping-work-item.md).

- Resolve exact existing predicate, route, source, capability and calculator pins;
  keep native semantics and physical mappings in separate private overlays.
- Use approved document intake and metadata-only discovery first. Do not invent
  counter meanings, table fields, joins, feature/release applicability or review
  receipts. Obtain independent SME/data-owner review.
- Keep all actual vendor/operator metadata, queries, extracts and trace artifacts
  out of public Git and shared logs. Never label real data synthetic. Only generic
  code and fabricated test fixtures may be contributed upstream.
- Reuse the existing private OKF harness, connectors, versioned recipes and
  capabilities where possible; implement typed normalization and qualification
  with independent authorization before any real data query. No network writes.
- Track vendor mapping, metadata match, adapter tests and field validation
  separately. Metadata alone does not grant access or prove evidence; unknown
  remains unknown. Do not claim production readiness from synthetic coverage.
