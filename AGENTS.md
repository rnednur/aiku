# AIKU contributor guidance

AIKU is a vendor-neutral draft specification and read-only reference implementation for autonomous network knowledge packs.

- Keep machine-readable engineering knowledge separate from operator policy, execution and agent prompts.
- Preserve stable IDs, explicit versioning, provenance, compatibility and unit-aware evidence semantics. Never interpret unknown evidence as false.
- Keep examples synthetic unless publication of real vendor/operator data is expressly authorized. Do not include credentials or executable network-change commands.
- Treat all intervention output as review-only; this prototype has no execution path.
- Changes to contracts require schema, documentation, fixtures and tests to stay aligned.
- Run `python -m unittest discover -s tests -v` and `aiku validate examples/packs/demo-ran` before proposing a change.
